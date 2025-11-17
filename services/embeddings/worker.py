"""
Embeddings Generator Worker
Generates vector embeddings for semantic search using Ollama
"""
import os
import asyncio
import json
from typing import Optional, Dict, List
import asyncpg
import redis.asyncio as redis
import httpx

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")
CHUNK_SIZE = 512  # Characters per chunk
CHUNK_OVERLAP = 50  # Overlap between chunks


class EmbeddingsWorker:
    def __init__(self, worker_id: str):
        self.worker_id = worker_id
        self.db_pool: Optional[asyncpg.Pool] = None
        self.redis_client: Optional[redis.Redis] = None
        self.http_client: Optional[httpx.AsyncClient] = None

    async def initialize(self):
        """Initialize connections"""
        print(f"[Worker {self.worker_id}] Initializing Embeddings Worker...")
        self.db_pool = await asyncpg.create_pool(DATABASE_URL, min_size=2, max_size=5)
        self.redis_client = await redis.from_url(REDIS_URL, decode_responses=True)
        self.http_client = httpx.AsyncClient(timeout=120.0)

        # Check if embedding model is available
        await self.ensure_model_loaded()
        print(f"[Worker {self.worker_id}] ✓ Ready")

    async def close(self):
        """Close connections"""
        if self.db_pool:
            await self.db_pool.close()
        if self.redis_client:
            await self.redis_client.close()
        if self.http_client:
            await self.http_client.aclose()

    async def ensure_model_loaded(self):
        """Ensure embedding model is pulled and loaded"""
        try:
            # Try to generate a test embedding
            response = await self.http_client.post(
                f"{OLLAMA_URL}/api/embeddings",
                json={"model": EMBEDDING_MODEL, "prompt": "test"}
            )

            if response.status_code == 404:
                print(f"Model {EMBEDDING_MODEL} not found, pulling...")
                # Pull the model
                pull_response = await self.http_client.post(
                    f"{OLLAMA_URL}/api/pull",
                    json={"name": EMBEDDING_MODEL}
                )
                print(f"Model {EMBEDDING_MODEL} pulled successfully")

        except Exception as e:
            print(f"Warning: Could not verify embedding model: {e}")

    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding vector for text using Ollama"""
        try:
            response = await self.http_client.post(
                f"{OLLAMA_URL}/api/embeddings",
                json={"model": EMBEDDING_MODEL, "prompt": text}
            )
            response.raise_for_status()
            data = response.json()
            return data.get("embedding", [])
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return []

    def chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        if not text:
            return []

        chunks = []
        start = 0

        while start < len(text):
            end = start + CHUNK_SIZE
            chunk = text[start:end]

            # Try to break at sentence or word boundary
            if end < len(text):
                # Look for sentence end
                last_period = chunk.rfind('. ')
                last_newline = chunk.rfind('\n')
                break_point = max(last_period, last_newline)

                if break_point > CHUNK_SIZE // 2:
                    chunk = chunk[:break_point + 1]
                    end = start + break_point + 1

            chunks.append(chunk.strip())
            start = end - CHUNK_OVERLAP

        return chunks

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

    async def get_file_content(self, file_id: str) -> List[Dict]:
        """Get all extracted content for a file"""
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT id, content, content_type
                FROM extracted_content
                WHERE file_id = $1 AND content IS NOT NULL AND content != ''
                ORDER BY page_number, id
                """,
                file_id
            )
            return [dict(row) for row in rows]

    async def save_embeddings(self, file_id: str, content_id: str, chunks: List[str]):
        """Generate and save embeddings for text chunks"""
        embeddings_saved = 0

        for chunk_index, chunk_text in enumerate(chunks):
            if not chunk_text or len(chunk_text) < 10:
                continue

            # Generate embedding
            embedding = await self.generate_embedding(chunk_text)

            if embedding:
                # Save to database
                async with self.db_pool.acquire() as conn:
                    await conn.execute(
                        """
                        INSERT INTO embeddings (file_id, content_id, embedding, chunk_text, chunk_index)
                        VALUES ($1, $2, $3, $4, $5)
                        """,
                        file_id, content_id, embedding, chunk_text[:1000], chunk_index
                    )
                embeddings_saved += 1

        return embeddings_saved

    async def process_file(self, file_id: str) -> Dict:
        """Generate embeddings for all content in a file"""
        print(f"[{self.worker_id}] Generating embeddings for file: {file_id}")

        try:
            # Get all extracted content
            content_items = await self.get_file_content(file_id)

            if not content_items:
                return {"success": False, "error": "No content found"}

            total_embeddings = 0

            for item in content_items:
                content_id = item['id']
                content_text = item['content']
                content_type = item['content_type']

                # Skip very short content
                if len(content_text) < 20:
                    continue

                # Chunk the text
                chunks = self.chunk_text(content_text)

                # Generate and save embeddings
                embeddings_count = await self.save_embeddings(file_id, content_id, chunks)
                total_embeddings += embeddings_count

            return {
                "success": True,
                "content_items": len(content_items),
                "total_embeddings": total_embeddings
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    async def process_task(self, task_data: Dict):
        """Process a single embedding task"""
        file_id = task_data["file_id"]
        file_type = task_data["file_type"]
        stage = task_data.get("stage", "embedding")

        try:
            await self.update_stage_status(file_id, stage, "in_progress")

            result = await self.process_file(file_id)

            if result.get("success"):
                await self.update_stage_status(file_id, stage, "completed", output=result)
                print(f"[{self.worker_id}] ✓ Generated {result['total_embeddings']} embeddings")
            else:
                error_msg = result.get("error", "Unknown error")
                await self.update_stage_status(file_id, stage, "failed", error=error_msg)
                print(f"[{self.worker_id}] ✗ Failed: {error_msg}")

        except Exception as e:
            print(f"[{self.worker_id}] ✗ Error: {e}")
            await self.update_stage_status(file_id, stage, "failed", error=str(e))

    async def run(self):
        """Main worker loop"""
        print(f"[{self.worker_id}] 👀 Listening for embedding tasks...")

        while True:
            try:
                result = await self.redis_client.blpop("queue:embedding", timeout=5)

                if result:
                    _, task_json = result
                    task_data = json.loads(task_json)
                    await self.process_task(task_data)

            except Exception as e:
                print(f"[{self.worker_id}] Error in main loop: {e}")
                await asyncio.sleep(1)


async def main():
    """Start embeddings worker"""
    worker_id = os.getenv("HOSTNAME", "embeddings-worker")
    worker = EmbeddingsWorker(worker_id)

    try:
        await worker.initialize()
        await worker.run()
    except KeyboardInterrupt:
        print(f"\n[{worker_id}] Shutting down...")
    finally:
        await worker.close()


if __name__ == "__main__":
    asyncio.run(main())
