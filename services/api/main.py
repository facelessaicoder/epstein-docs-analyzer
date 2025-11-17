"""
FastAPI Backend for Document Analyzer
Provides search, Q&A, and document retrieval endpoints
"""
import os
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime
import asyncpg
import redis.asyncio as redis
import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:32b")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")

# Initialize FastAPI app
app = FastAPI(
    title="Epstein Document Analyzer API",
    description="Search and analyze documents with AI",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global connections
db_pool: Optional[asyncpg.Pool] = None
redis_client: Optional[redis.Redis] = None
http_client: Optional[httpx.AsyncClient] = None


# Pydantic models
class SearchRequest(BaseModel):
    query: str
    limit: int = 20
    file_types: Optional[List[str]] = None


class SemanticSearchRequest(BaseModel):
    query: str
    limit: int = 20
    file_types: Optional[List[str]] = None


class QARequest(BaseModel):
    question: str
    context_limit: int = 10


class FileResponse(BaseModel):
    id: str
    file_name: str
    file_type: str
    file_size: int
    status: str
    discovered_at: datetime
    file_path: str


class SearchResult(BaseModel):
    file_id: str
    file_name: str
    file_type: str
    content_snippet: str
    relevance_score: float
    file_path: str


class StatsResponse(BaseModel):
    total_files: int
    completed_files: int
    processing_files: int
    failed_files: int
    total_size_bytes: int
    unique_file_types: int


# Startup and shutdown events
@app.on_event("startup")
async def startup():
    global db_pool, redis_client, http_client
    print("Starting up API server...")
    db_pool = await asyncpg.create_pool(DATABASE_URL, min_size=5, max_size=20)
    redis_client = await redis.from_url(REDIS_URL, decode_responses=True)
    http_client = httpx.AsyncClient(timeout=300.0)
    print("✓ Database and Redis connected")


@app.on_event("shutdown")
async def shutdown():
    global db_pool, redis_client, http_client
    if db_pool:
        await db_pool.close()
    if redis_client:
        await redis_client.close()
    if http_client:
        await http_client.aclose()


# Helper functions
async def generate_embedding(text: str) -> List[float]:
    """Generate embedding for search query"""
    try:
        response = await http_client.post(
            f"{OLLAMA_URL}/api/embeddings",
            json={"model": EMBEDDING_MODEL, "prompt": text}
        )
        response.raise_for_status()
        data = response.json()
        return data.get("embedding", [])
    except Exception as e:
        print(f"Error generating embedding: {e}")
        return []


async def generate_llm_response(prompt: str, system_prompt: Optional[str] = None) -> str:
    """Generate response from local LLM"""
    try:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = await http_client.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": LLM_MODEL,
                "messages": messages,
                "stream": False
            }
        )
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "")
    except Exception as e:
        print(f"Error generating LLM response: {e}")
        return f"Error: {str(e)}"


# API Endpoints
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get database statistics"""
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM v_statistics")
        if not row:
            raise HTTPException(status_code=404, detail="No statistics available")
        return dict(row)


@app.get("/files", response_model=List[FileResponse])
async def list_files(
    limit: int = Query(50, le=500),
    offset: int = Query(0, ge=0),
    status: Optional[str] = None,
    file_type: Optional[str] = None
):
    """List all files with pagination"""
    query = "SELECT id, file_name, file_type, file_size, status, discovered_at, file_path FROM files WHERE 1=1"
    params = []
    param_count = 0

    if status:
        param_count += 1
        query += f" AND status = ${param_count}"
        params.append(status)

    if file_type:
        param_count += 1
        query += f" AND file_type = ${param_count}"
        params.append(file_type)

    param_count += 1
    query += f" ORDER BY discovered_at DESC LIMIT ${param_count}"
    params.append(limit)

    param_count += 1
    query += f" OFFSET ${param_count}"
    params.append(offset)

    async with db_pool.acquire() as conn:
        rows = await conn.fetch(query, *params)
        return [dict(row) for row in rows]


@app.get("/files/{file_id}")
async def get_file_details(file_id: str):
    """Get detailed information about a file"""
    async with db_pool.acquire() as conn:
        # Get file info
        file_row = await conn.fetchrow(
            "SELECT * FROM files WHERE id = $1", file_id
        )
        if not file_row:
            raise HTTPException(status_code=404, detail="File not found")

        # Get processing stages
        stages = await conn.fetch(
            """
            SELECT stage_name, status, started_at, completed_at, error_message, output_data
            FROM processing_stages
            WHERE file_id = $1
            ORDER BY started_at
            """,
            file_id
        )

        # Get extracted content count
        content_count = await conn.fetchval(
            "SELECT COUNT(*) FROM extracted_content WHERE file_id = $1",
            file_id
        )

        # Get embeddings count
        embeddings_count = await conn.fetchval(
            "SELECT COUNT(*) FROM embeddings WHERE file_id = $1",
            file_id
        )

        return {
            "file": dict(file_row),
            "processing_stages": [dict(s) for s in stages],
            "content_items": content_count,
            "embeddings": embeddings_count
        }


@app.post("/search/keyword", response_model=List[SearchResult])
async def keyword_search(request: SearchRequest):
    """Full-text keyword search across all documents"""
    start_time = datetime.now()

    query = """
        SELECT DISTINCT
            f.id as file_id,
            f.file_name,
            f.file_type,
            f.file_path,
            ec.content,
            ts_rank(to_tsvector('english', ec.content), query) as relevance
        FROM files f
        JOIN extracted_content ec ON f.id = ec.file_id,
        plainto_tsquery('english', $1) query
        WHERE to_tsvector('english', ec.content) @@ query
    """

    params = [request.query]

    if request.file_types:
        query += " AND f.file_type = ANY($2)"
        params.append(request.file_types)

    query += " ORDER BY relevance DESC LIMIT $" + str(len(params) + 1)
    params.append(request.limit)

    async with db_pool.acquire() as conn:
        rows = await conn.fetch(query, *params)

        results = []
        for row in rows:
            # Extract snippet
            content = row['content']
            snippet = content[:300] + "..." if len(content) > 300 else content

            results.append(SearchResult(
                file_id=str(row['file_id']),
                file_name=row['file_name'],
                file_type=row['file_type'],
                content_snippet=snippet,
                relevance_score=float(row['relevance']),
                file_path=row['file_path']
            ))

    # Log search
    execution_time = (datetime.now() - start_time).total_seconds() * 1000
    await log_search(request.query, "keyword", len(results), execution_time)

    return results


@app.post("/search/semantic", response_model=List[SearchResult])
async def semantic_search(request: SemanticSearchRequest):
    """Semantic vector search using embeddings"""
    start_time = datetime.now()

    # Generate query embedding
    query_embedding = await generate_embedding(request.query)
    if not query_embedding:
        raise HTTPException(status_code=500, detail="Failed to generate query embedding")

    # Vector similarity search
    query = """
        SELECT DISTINCT
            f.id as file_id,
            f.file_name,
            f.file_type,
            f.file_path,
            e.chunk_text,
            1 - (e.embedding <=> $1::vector) as similarity
        FROM files f
        JOIN embeddings e ON f.id = e.file_id
        WHERE 1=1
    """

    params = [query_embedding]

    if request.file_types:
        query += " AND f.file_type = ANY($2)"
        params.append(request.file_types)

    query += " ORDER BY e.embedding <=> $1::vector LIMIT $" + str(len(params) + 1)
    params.append(request.limit)

    async with db_pool.acquire() as conn:
        rows = await conn.fetch(query, *params)

        results = []
        for row in rows:
            results.append(SearchResult(
                file_id=str(row['file_id']),
                file_name=row['file_name'],
                file_type=row['file_type'],
                content_snippet=row['chunk_text'][:300],
                relevance_score=float(row['similarity']),
                file_path=row['file_path']
            ))

    execution_time = (datetime.now() - start_time).total_seconds() * 1000
    await log_search(request.query, "semantic", len(results), execution_time)

    return results


@app.post("/qa")
async def question_answer(request: QARequest):
    """Answer questions using RAG (Retrieval-Augmented Generation)"""
    start_time = datetime.now()

    # 1. Generate embedding for question
    query_embedding = await generate_embedding(request.question)
    if not query_embedding:
        raise HTTPException(status_code=500, detail="Failed to generate query embedding")

    # 2. Retrieve relevant context
    async with db_pool.acquire() as conn:
        context_rows = await conn.fetch(
            """
            SELECT
                f.file_name,
                e.chunk_text,
                1 - (e.embedding <=> $1::vector) as similarity
            FROM embeddings e
            JOIN files f ON e.file_id = f.id
            ORDER BY e.embedding <=> $1::vector
            LIMIT $2
            """,
            query_embedding,
            request.context_limit
        )

    # 3. Build context
    context_parts = []
    for idx, row in enumerate(context_rows, 1):
        context_parts.append(f"[Source {idx}: {row['file_name']}]\n{row['chunk_text']}\n")

    context = "\n".join(context_parts)

    # 4. Generate answer with LLM
    system_prompt = """You are an AI assistant analyzing documents from the Epstein files.
Your role is to provide accurate, factual answers based ONLY on the provided context.
If the context doesn't contain enough information to answer the question, say so.
Always cite which source(s) you're referencing in your answer."""

    user_prompt = f"""Based on the following context from the documents, please answer this question:

Question: {request.question}

Context:
{context}

Answer:"""

    answer = await generate_llm_response(user_prompt, system_prompt)

    execution_time = (datetime.now() - start_time).total_seconds() * 1000

    # Log the Q&A
    await log_search(request.question, "llm_qa", len(context_rows), execution_time, answer)

    return {
        "question": request.question,
        "answer": answer,
        "sources": [
            {"file_name": row['file_name'], "relevance": float(row['similarity'])}
            for row in context_rows
        ],
        "execution_time_ms": execution_time
    }


@app.get("/content/{file_id}")
async def get_file_content(file_id: str):
    """Get all extracted content for a file"""
    async with db_pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT content_type, content, page_number, content_data
            FROM extracted_content
            WHERE file_id = $1
            ORDER BY page_number, id
            """,
            file_id
        )
        return [dict(row) for row in rows]


@app.post("/ingest/start")
async def trigger_ingestion():
    """Trigger a new ingestion scan"""
    # This would typically send a signal to the ingestion service
    # For now, just return a message
    return {"status": "Ingestion service runs continuously", "message": "Files are automatically indexed"}


async def log_search(query: str, query_type: str, results_count: int,
                     execution_time_ms: float, response: Optional[str] = None):
    """Log search query to database"""
    try:
        async with db_pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO search_queries (query, query_type, results_count, response, execution_time_ms)
                VALUES ($1, $2, $3, $4, $5)
                """,
                query, query_type, results_count, response, int(execution_time_ms)
            )
    except Exception as e:
        print(f"Error logging search: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
