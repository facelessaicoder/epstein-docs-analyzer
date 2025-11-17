"""
OCR Worker Service
Performs OCR on images and scanned documents using Tesseract
"""
import os
import asyncio
import json
from pathlib import Path
from typing import Optional, Dict
import asyncpg
import redis.asyncio as redis
import pytesseract
from PIL import Image
from pdf2image import convert_from_path

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
OCR_LANGUAGES = os.getenv("OCR_LANGUAGES", "eng")
OCR_DPI = int(os.getenv("OCR_DPI", "300"))
OUTPUT_PATH = "/data/processed/ocr"


class OCRWorker:
    def __init__(self, worker_id: str):
        self.worker_id = worker_id
        self.db_pool: Optional[asyncpg.Pool] = None
        self.redis_client: Optional[redis.Redis] = None
        os.makedirs(OUTPUT_PATH, exist_ok=True)

    async def initialize(self):
        """Initialize connections"""
        print(f"[Worker {self.worker_id}] Initializing OCR Worker...")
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

    async def save_extracted_text(self, file_id: str, content: str, content_type: str = "ocr_text",
                                  page_number: Optional[int] = None):
        """Save extracted text to database"""
        async with self.db_pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO extracted_content (file_id, content_type, content, page_number)
                VALUES ($1, $2, $3, $4)
                """,
                file_id, content_type, content, page_number
            )

    def perform_ocr_on_image(self, image_path: str) -> str:
        """Perform OCR on a single image"""
        try:
            image = Image.open(image_path)
            # Convert to RGB if necessary
            if image.mode != "RGB":
                image = image.convert("RGB")

            # Perform OCR
            text = pytesseract.image_to_string(
                image,
                lang=OCR_LANGUAGES,
                config=f"--dpi {OCR_DPI} --psm 3"
            )
            return text.strip()
        except Exception as e:
            print(f"OCR error on {image_path}: {e}")
            return ""

    async def process_image(self, file_id: str, file_path: str) -> Dict:
        """Process a single image file"""
        print(f"[{self.worker_id}] OCR on image: {file_path}")

        text = self.perform_ocr_on_image(file_path)

        if text:
            await self.save_extracted_text(file_id, text, "ocr_text")
            word_count = len(text.split())
            return {"success": True, "text_length": len(text), "word_count": word_count}
        else:
            return {"success": False, "message": "No text detected"}

    async def process_pdf(self, file_id: str, file_path: str) -> Dict:
        """Process a PDF file (convert to images and OCR)"""
        print(f"[{self.worker_id}] OCR on PDF: {file_path}")

        try:
            # Convert PDF to images
            images = convert_from_path(file_path, dpi=OCR_DPI)
            total_text = ""

            for page_num, image in enumerate(images, start=1):
                # Save temporary image
                temp_image_path = f"{OUTPUT_PATH}/temp_{file_id}_page_{page_num}.jpg"
                image.save(temp_image_path, "JPEG")

                # Perform OCR
                text = self.perform_ocr_on_image(temp_image_path)

                if text:
                    await self.save_extracted_text(file_id, text, "ocr_text", page_num)
                    total_text += text + "\n\n"

                # Clean up temp file
                os.remove(temp_image_path)

            word_count = len(total_text.split())
            return {
                "success": True,
                "pages": len(images),
                "text_length": len(total_text),
                "word_count": word_count
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def queue_next_stage(self, file_id: str, file_type: str, file_path: str, current_stage: str):
        """Queue the next processing stage"""
        # Define stage progression
        stage_map = {
            "ocr": "analysis",  # After OCR, do analysis
        }

        next_stage = stage_map.get(current_stage)
        if next_stage:
            task_data = json.dumps({
                "file_id": file_id,
                "file_type": file_type,
                "file_path": file_path,
                "stage": next_stage,
                "queued_at": asyncio.get_event_loop().time()
            })
            await self.redis_client.rpush(f"queue:{next_stage}", task_data)
            print(f"  → Queued for {next_stage}")

    async def process_task(self, task_data: Dict):
        """Process a single OCR task"""
        file_id = task_data["file_id"]
        file_type = task_data["file_type"]
        file_path = task_data["file_path"]
        stage = task_data["stage"]

        try:
            # Update status to in_progress
            await self.update_stage_status(file_id, stage, "in_progress")

            # Determine processing method based on file type
            if file_type == "image":
                result = await self.process_image(file_id, file_path)
            elif file_type == "document" and file_path.lower().endswith(".pdf"):
                result = await self.process_pdf(file_id, file_path)
            else:
                result = {"success": False, "message": f"Unsupported file type: {file_type}"}

            # Update status based on result
            if result.get("success"):
                await self.update_stage_status(file_id, stage, "completed", output=result)
                # Queue next stage
                await self.queue_next_stage(file_id, file_type, file_path, stage)
                print(f"[{self.worker_id}] ✓ Completed OCR for {os.path.basename(file_path)}")
            else:
                error_msg = result.get("message", result.get("error", "Unknown error"))
                await self.update_stage_status(file_id, stage, "failed", error=error_msg)
                print(f"[{self.worker_id}] ✗ Failed: {error_msg}")

        except Exception as e:
            print(f"[{self.worker_id}] ✗ Error processing task: {e}")
            await self.update_stage_status(file_id, stage, "failed", error=str(e))

    async def run(self):
        """Main worker loop"""
        print(f"[{self.worker_id}] 👀 Listening for OCR tasks...")

        while True:
            try:
                # Block and wait for tasks (BLPOP with timeout)
                result = await self.redis_client.blpop("queue:ocr", timeout=5)

                if result:
                    _, task_json = result
                    task_data = json.loads(task_json)
                    await self.process_task(task_data)

            except Exception as e:
                print(f"[{self.worker_id}] Error in main loop: {e}")
                await asyncio.sleep(1)


async def main():
    """Start OCR worker"""
    worker_id = os.getenv("HOSTNAME", "ocr-worker")
    worker = OCRWorker(worker_id)

    try:
        await worker.initialize()
        await worker.run()
    except KeyboardInterrupt:
        print(f"\n[{worker_id}] Shutting down...")
    finally:
        await worker.close()


if __name__ == "__main__":
    asyncio.run(main())
