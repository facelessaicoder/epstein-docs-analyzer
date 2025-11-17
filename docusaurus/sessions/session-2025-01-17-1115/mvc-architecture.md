# MVC Architecture Analysis - Build Minimal API with Mock Endpoints

## Overview

This session focuses entirely on the **Controller** layer (API endpoints) with minimal **Model** involvement (data structures). The **View** layer (frontend) remains unchanged and will consume the new API.

---

## Model Layer Changes

### New Data Structures

**File:** `services/api/models.py`

#### Request Models

```python
from pydantic import BaseModel, Field
from typing import Optional

class SearchRequest(BaseModel):
    """Request model for search endpoints"""
    query: str = Field(..., description="Search query string")
    limit: Optional[int] = Field(20, description="Maximum results to return")

class QARequest(BaseModel):
    """Request model for Q&A endpoint"""
    question: str = Field(..., description="Question to ask about documents")
    context_limit: Optional[int] = Field(10, description="Number of context chunks")
```

#### Response Models

```python
from typing import List, Optional

class SearchResult(BaseModel):
    """Single search result"""
    file_name: str
    file_type: str
    file_path: str
    content_snippet: str
    relevance_score: float

class QASource(BaseModel):
    """Source document for Q&A answer"""
    file_name: str
    relevance: float

class QAResponse(BaseModel):
    """Response from Q&A endpoint"""
    answer: str
    sources: List[QASource]
    execution_time_ms: float

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str

class StatsResponse(BaseModel):
    """System statistics response"""
    total_files: int
    total_chunks: int
    total_embeddings: int
    files_by_type: dict
    processing_status: dict
```

**Rationale:**
- Pydantic provides automatic validation
- Type hints improve code clarity
- FastAPI auto-generates OpenAPI schemas
- Easy to extend when adding real database models

---

### Mock Data Structure

**File:** `services/api/mock_data.py`

```python
MOCK_SEARCH_RESULTS = [
    {
        "file_name": "flight_logs_2014.pdf",
        "file_type": "pdf",
        "file_path": "/data/input/documents/flight_logs_2014.pdf",
        "content_snippet": "Flight log entry: January 15, 2014, Departure from Teterboro Airport...",
        "relevance_score": 0.92
    },
    {
        "file_name": "calendar_2015.xlsx",
        "file_type": "xlsx",
        "file_path": "/data/input/spreadsheets/calendar_2015.xlsx",
        "content_snippet": "Meeting scheduled for February 3, 2015 at Palm Beach estate...",
        "relevance_score": 0.87
    },
    # ... 10-15 more results
]

MOCK_QA_RESPONSES = {
    "default": {
        "answer": "Based on the documents, I found several relevant mentions. The flight logs from 2014 indicate multiple trips to the Caribbean islands. The calendar entries show meetings scheduled in Palm Beach and New York locations throughout 2015.",
        "sources": [
            {"file_name": "flight_logs_2014.pdf", "relevance": 0.92},
            {"file_name": "calendar_2015.xlsx", "relevance": 0.87}
        ],
        "execution_time_ms": 1250.0
    },
    # ... keyword-based responses for different question types
}

MOCK_STATS = {
    "total_files": 1523,
    "total_chunks": 45234,
    "total_embeddings": 45234,
    "files_by_type": {
        "pdf": 234,
        "xlsx": 89,
        "jpg": 456,
        "dat": 123,
        "opt": 67,
        "mov": 45,
        "txt": 509
    },
    "processing_status": {
        "pending": 0,
        "processing": 0,
        "completed": 1523,
        "failed": 0
    }
}
```

**Data Design Decisions:**
- Realistic file names and types
- Variety in file types (pdf, xlsx, jpg, etc.)
- Relevance scores in realistic range (0.7-0.95)
- Content snippets that sound plausible
- Q&A answers reference the mock search results

---

## View Layer Changes

**No changes to View layer in this session.**

The frontend (`docusaurus/src/pages/search.tsx` and `qa.tsx`) is already implemented and ready to consume the API. This session only provides the backend they expect.

**Existing Frontend Expectations:**
- `POST /search/semantic` returns array of `SearchResult`
- `POST /qa` returns `QAResponse`
- CORS headers allow `localhost:3000`
- JSON responses

---

## Controller Layer Changes

### FastAPI Application Structure

**File:** `services/api/main.py`

```python
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import List
import random
from models import (
    SearchRequest, SearchResult,
    QARequest, QAResponse,
    HealthResponse, StatsResponse
)
from mock_data import MOCK_SEARCH_RESULTS, MOCK_QA_RESPONSES, MOCK_STATS

app = FastAPI(
    title="Epstein Document Analyzer API",
    description="AI-powered document search and Q&A system",
    version="0.1.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Epstein Document Analyzer API",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get system statistics"""
    return MOCK_STATS

@app.post("/search/semantic", response_model=List[SearchResult])
async def semantic_search(request: SearchRequest):
    """
    Semantic search using vector embeddings (MOCK)

    Returns mock results that simulate AI-powered semantic search.
    """
    # Return subset based on limit
    results = MOCK_SEARCH_RESULTS[:request.limit]

    # Shuffle for variety
    shuffled = random.sample(results, len(results))

    return shuffled

@app.post("/search/keyword", response_model=List[SearchResult])
async def keyword_search(request: SearchRequest):
    """
    Keyword-based full-text search (MOCK)

    Returns mock results that simulate keyword matching.
    """
    # For mock, same as semantic but different order
    results = MOCK_SEARCH_RESULTS[:request.limit]
    reversed_results = list(reversed(results))

    return reversed_results

@app.post("/qa", response_model=QAResponse)
async def question_answer(request: QARequest):
    """
    Ask questions about documents using RAG (MOCK)

    Returns mock answers that simulate LLM-powered Q&A.
    """
    # Simple keyword matching for different mock responses
    question_lower = request.question.lower()

    # Pick response based on question keywords
    if "flight" in question_lower or "travel" in question_lower:
        response_key = "flights"
    elif "meeting" in question_lower or "calendar" in question_lower:
        response_key = "meetings"
    elif "location" in question_lower or "where" in question_lower:
        response_key = "locations"
    else:
        response_key = "default"

    # Get mock response or use default
    response = MOCK_QA_RESPONSES.get(response_key, MOCK_QA_RESPONSES["default"])

    return response
```

**Controller Design Decisions:**
- FastAPI for automatic OpenAPI docs
- Pydantic models for validation
- CORS middleware for frontend access
- Simple random/reverse logic for variety in mock responses
- Keyword matching in Q&A for semi-realistic responses
- All responses match frontend expectations

---

### API Routing Structure

```
GET  /                     → Root/welcome message
GET  /health               → Health check
GET  /stats                → System statistics
POST /search/semantic      → Semantic search (mock)
POST /search/keyword       → Keyword search (mock)
POST /qa                   → Question answering (mock)
GET  /docs                 → Auto-generated Swagger UI
GET  /redoc                → Auto-generated ReDoc UI
```

---

### CORS Configuration

```python
allow_origins=[
    "http://localhost:3000",  # Docusaurus dev server
    "http://localhost:3001",  # Alternative port
]
```

**Why these origins:**
- Frontend runs on :3000 by default
- :3001 as fallback
- Production would add actual domain

---

### Error Handling

```python
from fastapi import HTTPException

# Example error handling (to be added in real implementation)
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
```

**Error Handling Strategy:**
- FastAPI provides automatic validation errors (422)
- Custom exception handler for unexpected errors (500)
- Proper HTTP status codes
- Informative error messages

---

## Data Flow

### Search Request Flow

```
1. User enters query in UI
2. Frontend: POST /search/semantic {"query": "...", "limit": 20}
3. API: Receive request
4. API: Validate with Pydantic (SearchRequest)
5. API: Fetch mock results from MOCK_SEARCH_RESULTS
6. API: Apply limit, shuffle for variety
7. API: Validate response with Pydantic (List[SearchResult])
8. API: Return JSON response
9. Frontend: Display results in cards
```

### Q&A Request Flow

```
1. User asks question in UI
2. Frontend: POST /qa {"question": "...", "context_limit": 10}
3. API: Receive request
4. API: Validate with Pydantic (QARequest)
5. API: Match keywords in question
6. API: Select appropriate mock response
7. API: Validate response with Pydantic (QAResponse)
8. API: Return answer + sources + time
9. Frontend: Display answer and source files
```

---

## Deployment Architecture

```
┌─────────────────────┐
│  Browser (UI)       │
│  localhost:3000     │
└──────────┬──────────┘
           │ HTTP
           ↓
┌─────────────────────┐
│  FastAPI Container  │
│  localhost:8000     │
│  ├─ CORS middleware │
│  ├─ Pydantic models │
│  ├─ Mock data       │
│  └─ Endpoints       │
└─────────────────────┘
```

**Container Configuration:**

```yaml
# docker-compose.yml
api:
  build:
    context: ./services/api
    dockerfile: Dockerfile
  container_name: doc-analyzer-api
  ports:
    - "8000:8000"
  environment:
    - ENVIRONMENT=development
```

**Dockerfile:**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

---

## Testing Strategy

### Manual Testing Endpoints

```bash
# Health check
curl http://localhost:8000/health

# Stats
curl http://localhost:8000/stats

# Semantic search
curl -X POST http://localhost:8000/search/semantic \
  -H "Content-Type: application/json" \
  -d '{"query": "test query", "limit": 5}'

# Keyword search
curl -X POST http://localhost:8000/search/keyword \
  -H "Content-Type: application/json" \
  -d '{"query": "test", "limit": 5}'

# Q&A
curl -X POST http://localhost:8000/qa \
  -H "Content-Type: application/json" \
  -d '{"question": "What flights are mentioned?", "context_limit": 10}'
```

### Frontend Integration Testing

1. Start API: `docker-compose up api`
2. Start frontend: `cd docusaurus && npm start`
3. Navigate to http://localhost:3000/search
4. Enter query, verify results appear
5. Navigate to http://localhost:3000/qa
6. Ask question, verify answer appears
7. Check browser console for errors

---

## Security Considerations

### Current (Development) Security

- **CORS:** Restricted to localhost origins only
- **No Authentication:** Acceptable for local development
- **No Rate Limiting:** Not needed for single-user local deployment
- **No Input Sanitization:** Pydantic provides basic validation

### Future (Production) Security

When deploying to production:
- [ ] Add API key authentication
- [ ] Implement rate limiting
- [ ] Add request size limits
- [ ] Sanitize all inputs
- [ ] Use HTTPS
- [ ] Restrict CORS to actual domain
- [ ] Add logging and monitoring

---

## Performance Characteristics

### Mock Endpoint Performance

- **Response Time:** < 50ms (no database, no LLM)
- **Throughput:** Thousands of requests per second
- **Memory:** < 100MB
- **CPU:** Minimal

### Future Real Implementation

- Semantic search: ~500ms - 2s
- Q&A: ~5-30s (LLM inference)
- Stats: ~100ms (database query)

**Why Mock First:**
- Instant feedback
- No resource constraints
- Easy debugging
- Foundation for real implementation

---

## Migration Path to Real Implementation

### Phase 1 (This Session): Mock Everything
```python
@app.post("/search/semantic")
async def semantic_search(request: SearchRequest):
    return MOCK_SEARCH_RESULTS[:request.limit]
```

### Phase 2: Add Database
```python
@app.post("/search/semantic")
async def semantic_search(request: SearchRequest):
    # Real database query
    results = await db.semantic_search(
        query=request.query,
        limit=request.limit
    )
    return results
```

### Phase 3: Add LLM
```python
@app.post("/qa")
async def question_answer(request: QARequest):
    # Retrieve relevant chunks
    chunks = await db.semantic_search(request.question, limit=request.context_limit)

    # Generate answer with LLM
    answer = await llm.generate(question=request.question, context=chunks)

    return QAResponse(
        answer=answer.text,
        sources=answer.sources,
        execution_time_ms=answer.time
    )
```

**Easy Migration:**
- Same endpoints, same models
- Just replace mock data with real logic
- Frontend needs zero changes
- Incremental improvement

---

## Rollback Strategy

If this session needs to be rolled back:

1. **Stop API container:**
   ```bash
   docker-compose down api
   ```

2. **Remove API code:**
   ```bash
   rm -rf services/api
   ```

3. **Remove from docker-compose.yml:**
   ```yaml
   # Comment out or remove api service
   ```

**No impact on:**
- Frontend (still works without backend)
- Database (not touched)
- Other services (not created yet)

Clean rollback with zero dependencies!
