#!/usr/bin/env python3
"""
Re-queue all discovered files for processing
Run this inside the ingestion container
"""
import asyncio
import json
from datetime import datetime
import os
import asyncpg
import redis.asyncio as redis

DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")

# Processing stages required for each file type
PROCESSING_STAGES = {
    "image": ["ocr", "analysis", "embedding"],
    "document": ["text_extract", "analysis", "embedding"],
    "excel": ["excel_parse", "image_extract", "embedding"],
    "video": ["frame_extract", "ocr", "analysis", "embedding"],
    "text": ["text_extract", "embedding"],
    "data": ["data_parse", "embedding"],
    "csv": ["csv_parse", "embedding"],
    "json": ["json_parse", "embedding"],
    "xml": ["xml_parse", "embedding"],
}

async def main():
    print("Connecting to database and Redis...")
    db_pool = await asyncpg.create_pool(DATABASE_URL, min_size=2, max_size=10)
    redis_client = await redis.from_url(REDIS_URL, decode_responses=True)

    try:
        # Get all discovered files
        async with db_pool.acquire() as conn:
            files = await conn.fetch(
                "SELECT id, file_type, file_path FROM files WHERE status = 'discovered'"
            )

        print(f"Found {len(files)} files to re-queue")

        for i, file in enumerate(files):
            file_id = str(file['id'])
            file_type = file['file_type']
            file_path = file['file_path']

            # Get first stage for this file type
            stages = PROCESSING_STAGES.get(file_type, ["unknown"])
            first_stage = stages[0]

            # Queue for processing
            queue_name = f"queue:{first_stage}"
            task_data = json.dumps({
                "file_id": file_id,
                "file_type": file_type,
                "file_path": file_path,
                "stage": first_stage,
                "queued_at": datetime.now().isoformat()
            })
            await redis_client.rpush(queue_name, task_data)

            if (i + 1) % 100 == 0:
                print(f"Progress: {i + 1}/{len(files)} files queued")

        print(f"\n✓ Successfully queued {len(files)} files for processing")

        # Show queue counts
        print("\nQueue counts:")
        for stage in set(s for stages in PROCESSING_STAGES.values() for s in stages):
            queue_name = f"queue:{stage}"
            count = await redis_client.llen(queue_name)
            if count > 0:
                print(f"  {queue_name}: {count} tasks")

    finally:
        await db_pool.close()
        await redis_client.close()

if __name__ == "__main__":
    asyncio.run(main())
