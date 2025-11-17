"""
File Ingestion Service
Scans directories, indexes files, and queues them for processing
"""
import os
import asyncio
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
import asyncpg
import redis.asyncio as redis
import magic
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
DOCUMENTS_PATH = os.getenv("DOCUMENTS_PATH", "/data/input")

# File type mappings
FILE_TYPE_MAP = {
    # Images
    ".jpg": "image",
    ".jpeg": "image",
    ".png": "image",
    ".gif": "image",
    ".bmp": "image",
    ".tiff": "image",
    ".tif": "image",
    # Documents
    ".pdf": "document",
    ".doc": "document",
    ".docx": "document",
    ".txt": "text",
    ".rtf": "document",
    # Spreadsheets
    ".xls": "excel",
    ".xlsx": "excel",
    ".xlsm": "excel",
    ".csv": "csv",
    # Video
    ".mov": "video",
    ".mp4": "video",
    ".avi": "video",
    ".mkv": "video",
    ".wmv": "video",
    # Data files
    ".dat": "data",
    ".opt": "data",
    ".bin": "data",
    ".json": "json",
    ".xml": "xml",
}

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


class FileIngestionService:
    def __init__(self):
        self.db_pool: Optional[asyncpg.Pool] = None
        self.redis_client: Optional[redis.Redis] = None
        self.magic = magic.Magic(mime=True)

    async def initialize(self):
        """Initialize database and Redis connections"""
        print("Initializing File Ingestion Service...")
        self.db_pool = await asyncpg.create_pool(DATABASE_URL, min_size=2, max_size=10)
        self.redis_client = await redis.from_url(REDIS_URL, decode_responses=True)
        print("✓ Database and Redis connected")

    async def close(self):
        """Close connections"""
        if self.db_pool:
            await self.db_pool.close()
        if self.redis_client:
            await self.redis_client.close()

    def compute_file_hash(self, file_path: str) -> str:
        """Compute SHA256 hash of file"""
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()

    def get_file_type(self, file_path: str) -> str:
        """Determine file type from extension"""
        ext = Path(file_path).suffix.lower()
        return FILE_TYPE_MAP.get(ext, "unknown")

    def get_mime_type(self, file_path: str) -> str:
        """Get MIME type using python-magic"""
        try:
            return self.magic.from_file(file_path)
        except Exception as e:
            print(f"Error getting MIME type for {file_path}: {e}")
            return "application/octet-stream"

    async def file_exists_in_db(self, file_path: str, file_hash: str) -> bool:
        """Check if file already exists in database"""
        async with self.db_pool.acquire() as conn:
            result = await conn.fetchval(
                "SELECT id FROM files WHERE file_path = $1 OR hash_sha256 = $2",
                file_path, file_hash
            )
            return result is not None

    async def index_file(self, file_path: str) -> Optional[str]:
        """Index a single file in the database"""
        try:
            # Get file stats
            stat = os.stat(file_path)
            file_size = stat.st_size
            modified_at = datetime.fromtimestamp(stat.st_mtime)
            created_at = datetime.fromtimestamp(stat.st_ctime)

            # Compute hash
            file_hash = self.compute_file_hash(file_path)

            # Check if already indexed
            if await self.file_exists_in_db(file_path, file_hash):
                print(f"⊘ Already indexed: {file_path}")
                return None

            # Get file type and MIME type
            file_type = self.get_file_type(file_path)
            mime_type = self.get_mime_type(file_path)
            file_name = os.path.basename(file_path)

            # Insert into database
            async with self.db_pool.acquire() as conn:
                file_id = await conn.fetchval(
                    """
                    INSERT INTO files (
                        file_path, file_name, file_type, file_size,
                        mime_type, hash_sha256, modified_at, created_at,
                        status, metadata
                    )
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                    RETURNING id
                    """,
                    file_path, file_name, file_type, file_size,
                    mime_type, file_hash, modified_at, created_at,
                    "discovered", json.dumps({})
                )

                # Create processing stages
                stages = PROCESSING_STAGES.get(file_type, ["unknown"])
                for stage_name in stages:
                    await conn.execute(
                        """
                        INSERT INTO processing_stages (file_id, stage_name, status)
                        VALUES ($1, $2, 'pending')
                        """,
                        file_id, stage_name
                    )

                # Queue first stage for processing
                await self.queue_for_processing(str(file_id), file_type, file_path, stages[0])

                print(f"✓ Indexed: {file_name} ({file_type}, {file_size:,} bytes)")
                return str(file_id)

        except Exception as e:
            print(f"✗ Error indexing {file_path}: {e}")
            return None

    async def queue_for_processing(self, file_id: str, file_type: str, file_path: str, stage: str):
        """Add file to Redis queue for processing"""
        queue_name = f"queue:{stage}"
        task_data = json.dumps({
            "file_id": file_id,
            "file_type": file_type,
            "file_path": file_path,
            "stage": stage,
            "queued_at": datetime.now().isoformat()
        })
        await self.redis_client.rpush(queue_name, task_data)
        print(f"  → Queued for {stage}")

    async def scan_directory(self, root_path: str):
        """Recursively scan directory and index all files"""
        print(f"\nScanning directory: {root_path}")
        total_files = 0
        indexed_files = 0

        for dirpath, dirnames, filenames in os.walk(root_path):
            for filename in filenames:
                file_path = os.path.join(dirpath, filename)
                total_files += 1

                file_id = await self.index_file(file_path)
                if file_id:
                    indexed_files += 1

                # Small delay to avoid overwhelming the system
                if total_files % 100 == 0:
                    print(f"Progress: {total_files} files scanned, {indexed_files} newly indexed")
                    await asyncio.sleep(0.1)

        print(f"\n✓ Scan complete: {indexed_files}/{total_files} new files indexed")

    async def get_stats(self) -> Dict:
        """Get ingestion statistics"""
        async with self.db_pool.acquire() as conn:
            stats = await conn.fetchrow("SELECT * FROM v_statistics")
            return dict(stats) if stats else {}


class FileWatcher(FileSystemEventHandler):
    """Watch for new files and trigger ingestion"""
    def __init__(self, ingestion_service: FileIngestionService):
        self.service = ingestion_service

    def on_created(self, event):
        if not event.is_directory:
            print(f"\n📁 New file detected: {event.src_path}")
            asyncio.create_task(self.service.index_file(event.src_path))


async def main():
    """Main service loop"""
    service = FileIngestionService()
    await service.initialize()

    try:
        # Initial scan
        print("=" * 60)
        print("EPSTEIN DOCUMENT ANALYZER - File Ingestion Service")
        print("=" * 60)
        await service.scan_directory(DOCUMENTS_PATH)

        # Print stats
        stats = await service.get_stats()
        print("\n" + "=" * 60)
        print("DATABASE STATISTICS")
        print("=" * 60)
        for key, value in stats.items():
            print(f"{key}: {value}")

        # Start file watcher
        print("\n👀 Watching for new files...")
        event_handler = FileWatcher(service)
        observer = Observer()
        observer.schedule(event_handler, DOCUMENTS_PATH, recursive=True)
        observer.start()

        # Keep running
        while True:
            await asyncio.sleep(60)
            # Periodically log stats
            stats = await service.get_stats()
            print(f"\n[Stats] Files: {stats.get('total_files', 0)}, "
                  f"Completed: {stats.get('completed_files', 0)}, "
                  f"Processing: {stats.get('processing_files', 0)}")

    except KeyboardInterrupt:
        print("\n⚠ Shutting down...")
    finally:
        observer.stop()
        observer.join()
        await service.close()


if __name__ == "__main__":
    asyncio.run(main())
