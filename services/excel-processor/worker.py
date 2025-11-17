"""
Excel Processor Worker
Parses Excel files, extracts data and embedded images
"""
import os
import asyncio
import json
from pathlib import Path
from typing import Optional, Dict, List
import asyncpg
import redis.asyncio as redis
import openpyxl
from openpyxl.drawing.image import Image as XLImage
import xlrd
import pandas as pd
from PIL import Image
import io

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
OUTPUT_PATH = "/data/processed/excel"
IMAGES_PATH = "/data/processed/images"


class ExcelWorker:
    def __init__(self, worker_id: str):
        self.worker_id = worker_id
        self.db_pool: Optional[asyncpg.Pool] = None
        self.redis_client: Optional[redis.Redis] = None
        os.makedirs(OUTPUT_PATH, exist_ok=True)
        os.makedirs(IMAGES_PATH, exist_ok=True)

    async def initialize(self):
        """Initialize connections"""
        print(f"[Worker {self.worker_id}] Initializing Excel Worker...")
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

    async def save_sheet_data(self, file_id: str, sheet_name: str, sheet_index: int,
                             df: pd.DataFrame, has_images: bool) -> str:
        """Save sheet data to database"""
        row_count, col_count = df.shape

        # For small sheets, store as JSON; for large ones, save as CSV
        if row_count * col_count < 10000:
            data_json = df.to_json(orient='records')
            csv_path = None
        else:
            csv_path = f"{OUTPUT_PATH}/{file_id}_{sheet_index}.csv"
            df.to_csv(csv_path, index=False)
            data_json = None

        async with self.db_pool.acquire() as conn:
            sheet_id = await conn.fetchval(
                """
                INSERT INTO excel_sheets (
                    file_id, sheet_name, sheet_index, row_count, col_count,
                    has_images, data, csv_path
                )
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                RETURNING id
                """,
                file_id, sheet_name, sheet_index, row_count, col_count,
                has_images, data_json, csv_path
            )

            # Also save as extracted content for searching
            text_content = df.to_string()
            await conn.execute(
                """
                INSERT INTO extracted_content (file_id, content_type, content, content_data)
                VALUES ($1, $2, $3, $4)
                """,
                file_id, "excel_data", text_content[:50000],  # Limit text size
                json.dumps({"sheet_name": sheet_name, "sheet_index": sheet_index})
            )

        return str(sheet_id)

    async def save_image(self, file_id: str, image: Image.Image, image_index: int,
                        source_sheet: str) -> str:
        """Save extracted image"""
        image_filename = f"{file_id}_img_{image_index}.png"
        image_path = os.path.join(IMAGES_PATH, image_filename)

        # Save image
        image.save(image_path, "PNG")
        width, height = image.size

        # Save to database
        async with self.db_pool.acquire() as conn:
            image_id = await conn.fetchval(
                """
                INSERT INTO images (
                    file_id, image_path, image_type, width, height,
                    metadata
                )
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id
                """,
                file_id, image_path, "embedded", width, height,
                json.dumps({"source_sheet": source_sheet, "index": image_index})
            )

        # Queue for OCR
        await self.redis_client.rpush("queue:ocr", json.dumps({
            "file_id": file_id,
            "file_type": "image",
            "file_path": image_path,
            "stage": "ocr"
        }))

        return str(image_id)

    async def process_xlsx(self, file_id: str, file_path: str) -> Dict:
        """Process .xlsx file"""
        print(f"[{self.worker_id}] Processing XLSX: {file_path}")

        try:
            workbook = openpyxl.load_workbook(file_path, data_only=True)
            sheet_count = len(workbook.sheetnames)
            total_images = 0

            for sheet_index, sheet_name in enumerate(workbook.sheetnames):
                sheet = workbook[sheet_name]

                # Extract data to pandas DataFrame
                data = sheet.values
                cols = next(data)
                df = pd.DataFrame(data, columns=cols)

                # Check for images
                has_images = len(sheet._images) > 0
                if has_images:
                    for img_index, img in enumerate(sheet._images):
                        # Extract image
                        image_stream = io.BytesIO(img._data())
                        pil_image = Image.open(image_stream)
                        await self.save_image(file_id, pil_image, total_images, sheet_name)
                        total_images += 1

                # Save sheet data
                await self.save_sheet_data(file_id, sheet_name, sheet_index, df, has_images)

            return {
                "success": True,
                "sheet_count": sheet_count,
                "images_extracted": total_images
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def process_xls(self, file_id: str, file_path: str) -> Dict:
        """Process legacy .xls file"""
        print(f"[{self.worker_id}] Processing XLS: {file_path}")

        try:
            # Use xlrd for old .xls format
            workbook = xlrd.open_workbook(file_path, formatting_info=False)
            sheet_count = workbook.nsheets

            for sheet_index in range(sheet_count):
                sheet = workbook.sheet_by_index(sheet_index)
                sheet_name = sheet.name

                # Convert to pandas DataFrame
                data = []
                for row_idx in range(sheet.nrows):
                    data.append([sheet.cell_value(row_idx, col_idx)
                                for col_idx in range(sheet.ncols)])

                df = pd.DataFrame(data[1:], columns=data[0] if data else None)

                # Save sheet data (old format typically doesn't have embedded images)
                await self.save_sheet_data(file_id, sheet_name, sheet_index, df, False)

            return {
                "success": True,
                "sheet_count": sheet_count,
                "images_extracted": 0
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def process_csv(self, file_id: str, file_path: str) -> Dict:
        """Process CSV file"""
        print(f"[{self.worker_id}] Processing CSV: {file_path}")

        try:
            df = pd.read_csv(file_path)
            await self.save_sheet_data(file_id, "Sheet1", 0, df, False)

            return {
                "success": True,
                "sheet_count": 1,
                "row_count": len(df),
                "col_count": len(df.columns)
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
        """Process a single Excel task"""
        file_id = task_data["file_id"]
        file_type = task_data["file_type"]
        file_path = task_data["file_path"]
        stage = task_data.get("stage", "excel_parse")

        try:
            await self.update_stage_status(file_id, stage, "in_progress")

            # Route to appropriate processor
            if file_path.endswith(".xlsx") or file_path.endswith(".xlsm"):
                result = await self.process_xlsx(file_id, file_path)
            elif file_path.endswith(".xls"):
                result = await self.process_xls(file_id, file_path)
            elif file_path.endswith(".csv"):
                result = await self.process_csv(file_id, file_path)
            else:
                result = {"success": False, "error": "Unsupported format"}

            if result.get("success"):
                await self.update_stage_status(file_id, stage, "completed", output=result)
                await self.queue_next_stage(file_id, file_type, file_path)
                print(f"[{self.worker_id}] ✓ Completed Excel processing")
            else:
                error_msg = result.get("error", "Unknown error")
                await self.update_stage_status(file_id, stage, "failed", error=error_msg)
                print(f"[{self.worker_id}] ✗ Failed: {error_msg}")

        except Exception as e:
            print(f"[{self.worker_id}] ✗ Error: {e}")
            await self.update_stage_status(file_id, stage, "failed", error=str(e))

    async def run(self):
        """Main worker loop"""
        print(f"[{self.worker_id}] 👀 Listening for Excel tasks...")

        while True:
            try:
                result = await self.redis_client.blpop(["queue:excel_parse", "queue:csv_parse"], timeout=5)

                if result:
                    _, task_json = result
                    task_data = json.loads(task_json)
                    await self.process_task(task_data)

            except Exception as e:
                print(f"[{self.worker_id}] Error in main loop: {e}")
                await asyncio.sleep(1)


async def main():
    """Start Excel worker"""
    worker_id = os.getenv("HOSTNAME", "excel-worker")
    worker = ExcelWorker(worker_id)

    try:
        await worker.initialize()
        await worker.run()
    except KeyboardInterrupt:
        print(f"\n[{worker_id}] Shutting down...")
    finally:
        await worker.close()


if __name__ == "__main__":
    asyncio.run(main())
