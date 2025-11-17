"""
Video Processor Worker
Extracts frames from videos for analysis and OCR
"""
import os
import asyncio
import json
from pathlib import Path
from typing import Optional, Dict
import asyncpg
import redis.asyncio as redis
import cv2
from PIL import Image

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
FRAME_INTERVAL = int(os.getenv("VIDEO_FRAME_INTERVAL", "30"))  # Extract 1 frame every N seconds
OUTPUT_PATH = "/data/processed/video_frames"


class VideoWorker:
    def __init__(self, worker_id: str):
        self.worker_id = worker_id
        self.db_pool: Optional[asyncpg.Pool] = None
        self.redis_client: Optional[redis.Redis] = None
        os.makedirs(OUTPUT_PATH, exist_ok=True)

    async def initialize(self):
        """Initialize connections"""
        print(f"[Worker {self.worker_id}] Initializing Video Worker...")
        self.db_pool = await asyncpg.create_pool(DATABASE_URL, min_size=2, max_size=5)
        self.redis_client = await redis.from_url(REDIS_URL, decode_responses=True)
        print(f"[Worker {self.worker_id}] ✓ Ready")

    async def close(self):
        """Close connections"""
        if self.db_pool:
            await self.db_pool.close()
        if self.redis_client:
            await self.redis_client.close()

    async def update_stage_status(self, file_id: str, stage: str, status: str,
                                  error: Optional[str] = None, output: Optional[Dict] = None):
        """Update processing stage status"""
        async with self.db_pool.acquire() as conn:
            if status == "in_progress":
                await conn.execute(
                    """
                    UPDATE processing_stages
                    SET status = $1, started_at = NOW()
                    WHERE file_id = $2 AND stage_name = $3
                    """,
                    status, file_id, stage
                )
            elif status in ["completed", "failed"]:
                await conn.execute(
                    """
                    UPDATE processing_stages
                    SET status = $1, completed_at = NOW(), error_message = $2, output_data = $3
                    WHERE file_id = $4 AND stage_name = $5
                    """,
                    status, error, json.dumps(output or {}), file_id, stage
                )

    async def save_frame(self, file_id: str, frame_path: str, timestamp: float,
                        frame_number: int, width: int, height: int) -> str:
        """Save frame metadata to database"""
        async with self.db_pool.acquire() as conn:
            frame_id = await conn.fetchval(
                """
                INSERT INTO video_frames (
                    file_id, frame_path, timestamp_seconds, frame_number,
                    width, height
                )
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id
                """,
                file_id, frame_path, timestamp, frame_number, width, height
            )
        return str(frame_id)

    async def process_video(self, file_id: str, file_path: str) -> Dict:
        """Extract frames from video"""
        print(f"[{self.worker_id}] Processing video: {file_path}")

        try:
            # Open video file
            video = cv2.VideoCapture(file_path)

            if not video.isOpened():
                return {"success": False, "error": "Could not open video file"}

            # Get video properties
            fps = video.get(cv2.CAP_PROP_FPS)
            total_frames = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            width = int(video.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(video.get(cv2.CAP_PROP_FRAME_HEIGHT))

            print(f"  Video: {duration:.1f}s, {fps:.1f} fps, {width}x{height}, {total_frames} frames")

            # Calculate frame interval
            frame_interval = int(fps * FRAME_INTERVAL)
            extracted_count = 0

            frame_number = 0
            while True:
                ret, frame = video.read()
                if not ret:
                    break

                # Extract frame at interval
                if frame_number % frame_interval == 0:
                    timestamp = frame_number / fps

                    # Save frame as image
                    frame_filename = f"{file_id}_frame_{extracted_count:04d}.jpg"
                    frame_path = os.path.join(OUTPUT_PATH, frame_filename)

                    # Convert BGR to RGB (OpenCV uses BGR)
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    pil_image = Image.fromarray(frame_rgb)
                    pil_image.save(frame_path, "JPEG", quality=85)

                    # Save to database
                    await self.save_frame(file_id, frame_path, timestamp,
                                        frame_number, width, height)

                    # Queue for OCR
                    await self.redis_client.rpush("queue:ocr", json.dumps({
                        "file_id": file_id,
                        "file_type": "image",
                        "file_path": frame_path,
                        "stage": "ocr"
                    }))

                    extracted_count += 1

                frame_number += 1

            video.release()

            return {
                "success": True,
                "duration_seconds": duration,
                "total_frames": total_frames,
                "frames_extracted": extracted_count,
                "fps": fps,
                "resolution": f"{width}x{height}"
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def queue_next_stage(self, file_id: str, file_type: str, file_path: str):
        """Queue for embeddings generation"""
        task_data = json.dumps({
            "file_id": file_id,
            "file_type": file_type,
            "file_path": file_path,
            "stage": "embedding"
        })
        await self.redis_client.rpush("queue:embedding", task_data)
        print(f"  → Queued for embedding")

    async def process_task(self, task_data: Dict):
        """Process a single video task"""
        file_id = task_data["file_id"]
        file_type = task_data["file_type"]
        file_path = task_data["file_path"]
        stage = task_data.get("stage", "frame_extract")

        try:
            await self.update_stage_status(file_id, stage, "in_progress")

            result = await self.process_video(file_id, file_path)

            if result.get("success"):
                await self.update_stage_status(file_id, stage, "completed", output=result)
                await self.queue_next_stage(file_id, file_type, file_path)
                print(f"[{self.worker_id}] ✓ Extracted {result['frames_extracted']} frames")
            else:
                error_msg = result.get("error", "Unknown error")
                await self.update_stage_status(file_id, stage, "failed", error=error_msg)
                print(f"[{self.worker_id}] ✗ Failed: {error_msg}")

        except Exception as e:
            print(f"[{self.worker_id}] ✗ Error: {e}")
            await self.update_stage_status(file_id, stage, "failed", error=str(e))

    async def run(self):
        """Main worker loop"""
        print(f"[{self.worker_id}] 👀 Listening for video tasks...")

        while True:
            try:
                result = await self.redis_client.blpop("queue:frame_extract", timeout=5)

                if result:
                    _, task_json = result
                    task_data = json.loads(task_json)
                    await self.process_task(task_data)

            except Exception as e:
                print(f"[{self.worker_id}] Error in main loop: {e}")
                await asyncio.sleep(1)


async def main():
    """Start video worker"""
    worker_id = os.getenv("HOSTNAME", "video-worker")
    worker = VideoWorker(worker_id)

    try:
        await worker.initialize()
        await worker.run()
    except KeyboardInterrupt:
        print(f"\n[{worker_id}] Shutting down...")
    finally:
        await worker.close()


if __name__ == "__main__":
    asyncio.run(main())
