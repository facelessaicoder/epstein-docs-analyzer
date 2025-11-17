# Code Snippets - Build Minimal API with Mock Endpoints

Complete code examples for all files to be created in this session.

---

## File: `services/api/main.py`

**Before:** File doesn't exist

**After:**
```python
from fastapi import FastAPI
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

# Initialize FastAPI application
app = FastAPI(
    title="Epstein Document Analyzer API",
    description="AI-powered local document search and Q&A system",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware - allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Docusaurus dev
        "http://localhost:3001",  # Alternative port
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """
    Root endpoint - API information
    """
    return {
        "message": "Epstein Document Analyzer API",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "health": "/health",
            "stats": "/stats",
            "search_semantic": "/search/semantic",
            "search_keyword": "/search/keyword",
            "qa": "/qa"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint

    Returns service status and current timestamp.
    """
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat()
    )

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """
    Get system statistics

    Returns mock statistics about indexed files and processing status.
    In production, this will query the database for real stats.
    """
    return StatsResponse(**MOCK_STATS)

@app.post("/search/semantic", response_model=List[SearchResult])
async def semantic_search(request: SearchRequest):
    """
    Semantic search using vector embeddings (MOCK VERSION)

    Uses AI-powered semantic search to find conceptually similar documents.
    Currently returns mock data. Will be replaced with real pgvector search.

    Args:
        request: SearchRequest with query and limit

    Returns:
        List of SearchResult objects with relevance scores

    Example:
        ```json
        {
            "query": "meetings in 2015",
            "limit": 10
        }
        ```
    """
    # Get results up to limit
    results = MOCK_SEARCH_RESULTS[:request.limit]

    # Shuffle for variety in testing
    shuffled = random.sample(results, min(len(results), request.limit))

    return [SearchResult(**r) for r in shuffled]

@app.post("/search/keyword", response_model=List[SearchResult])
async def keyword_search(request: SearchRequest):
    """
    Keyword-based full-text search (MOCK VERSION)

    Traditional keyword matching search.
    Currently returns mock data. Will be replaced with real full-text search.

    Args:
        request: SearchRequest with query and limit

    Returns:
        List of SearchResult objects sorted by relevance

    Example:
        ```json
        {
            "query": "flight logs",
            "limit": 20
        }
        ```
    """
    # Get results up to limit
    results = MOCK_SEARCH_RESULTS[:request.limit]

    # Return in reverse order (different from semantic for testing)
    reversed_results = list(reversed(results))

    return [SearchResult(**r) for r in reversed_results]

@app.post("/qa", response_model=QAResponse)
async def question_answer(request: QARequest):
    """
    Question answering using RAG (MOCK VERSION)

    Ask questions about documents and get AI-generated answers.
    Currently returns mock responses. Will be replaced with real Ollama integration.

    Args:
        request: QARequest with question and context_limit

    Returns:
        QAResponse with answer, sources, and execution time

    Example:
        ```json
        {
            "question": "Who attended meetings in 2015?",
            "context_limit": 10
        }
        ```
    """
    question_lower = request.question.lower()

    # Simple keyword matching for different responses
    if "flight" in question_lower or "travel" in question_lower:
        response_data = MOCK_QA_RESPONSES.get("flights", MOCK_QA_RESPONSES["default"])
    elif "meeting" in question_lower or "calendar" in question_lower:
        response_data = MOCK_QA_RESPONSES.get("meetings", MOCK_QA_RESPONSES["default"])
    elif "location" in question_lower or "where" in question_lower:
        response_data = MOCK_QA_RESPONSES.get("locations", MOCK_QA_RESPONSES["default"])
    else:
        response_data = MOCK_QA_RESPONSES["default"]

    return QAResponse(**response_data)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
```

**Changes:**
- Created complete FastAPI application
- Added CORS middleware for frontend access
- Implemented all required endpoints with mock data
- Added comprehensive docstrings for auto-generated API docs
- Used Pydantic models for validation
- Simple keyword matching for realistic Q&A responses

---

## File: `services/api/models.py`

**Before:** File doesn't exist

**After:**
```python
from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class SearchRequest(BaseModel):
    """Request model for search endpoints"""
    query: str = Field(
        ...,
        description="Search query string",
        example="meetings in 2015"
    )
    limit: Optional[int] = Field(
        20,
        description="Maximum number of results to return",
        ge=1,
        le=100
    )

    class Config:
        json_schema_extra = {
            "example": {
                "query": "flight logs to Caribbean",
                "limit": 10
            }
        }


class SearchResult(BaseModel):
    """Single search result"""
    file_name: str = Field(..., description="Name of the file")
    file_type: str = Field(..., description="File extension (pdf, xlsx, etc.)")
    file_path: str = Field(..., description="Full path to the file")
    content_snippet: str = Field(..., description="Relevant text excerpt")
    relevance_score: float = Field(
        ...,
        description="Relevance score (0-1)",
        ge=0.0,
        le=1.0
    )

    class Config:
        json_schema_extra = {
            "example": {
                "file_name": "flight_logs_2014.pdf",
                "file_type": "pdf",
                "file_path": "/data/input/documents/flight_logs_2014.pdf",
                "content_snippet": "Flight from Teterboro to Palm Beach, January 15, 2014...",
                "relevance_score": 0.92
            }
        }


class QARequest(BaseModel):
    """Request model for Q&A endpoint"""
    question: str = Field(
        ...,
        description="Question to ask about the documents",
        example="Who attended meetings in 2015?"
    )
    context_limit: Optional[int] = Field(
        10,
        description="Number of document chunks to use as context",
        ge=1,
        le=20
    )

    class Config:
        json_schema_extra = {
            "example": {
                "question": "What locations are mentioned most frequently?",
                "context_limit": 10
            }
        }


class QASource(BaseModel):
    """Source document for Q&A answer"""
    file_name: str = Field(..., description="Source file name")
    relevance: float = Field(
        ...,
        description="Relevance score (0-1)",
        ge=0.0,
        le=1.0
    )


class QAResponse(BaseModel):
    """Response from Q&A endpoint"""
    answer: str = Field(..., description="Generated answer")
    sources: List[QASource] = Field(..., description="Source documents used")
    execution_time_ms: float = Field(
        ...,
        description="Time taken to generate answer (milliseconds)"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "answer": "Based on the flight logs and calendar entries, several locations are mentioned frequently including Palm Beach, New York, and various Caribbean islands.",
                "sources": [
                    {"file_name": "flight_logs_2014.pdf", "relevance": 0.92},
                    {"file_name": "calendar_2015.xlsx", "relevance": 0.87}
                ],
                "execution_time_ms": 1250.5
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    timestamp: str = Field(..., description="Current timestamp (ISO format)")


class StatsResponse(BaseModel):
    """System statistics response"""
    total_files: int = Field(..., description="Total number of indexed files")
    total_chunks: int = Field(..., description="Total text chunks extracted")
    total_embeddings: int = Field(..., description="Total vector embeddings generated")
    files_by_type: Dict[str, int] = Field(..., description="File count by type")
    processing_status: Dict[str, int] = Field(..., description="Processing status counts")

    class Config:
        json_schema_extra = {
            "example": {
                "total_files": 1523,
                "total_chunks": 45234,
                "total_embeddings": 45234,
                "files_by_type": {
                    "pdf": 234,
                    "xlsx": 89,
                    "jpg": 456
                },
                "processing_status": {
                    "completed": 1523,
                    "pending": 0,
                    "failed": 0
                }
            }
        }
```

**Changes:**
- Created all Pydantic models for request/response validation
- Added field validation (min/max values, string lengths)
- Added comprehensive descriptions for API docs
- Added example values for Swagger UI
- Models match frontend expectations exactly

---

## File: `services/api/mock_data.py`

**Before:** File doesn't exist

**After:**
```python
"""
Mock data for API endpoints

This file contains realistic mock data for testing the API
without requiring database or LLM integration.
"""

MOCK_SEARCH_RESULTS = [
    {
        "file_name": "flight_logs_2014.pdf",
        "file_type": "pdf",
        "file_path": "/data/input/documents/flight_logs_2014.pdf",
        "content_snippet": "Flight log entry: January 15, 2014. Departure from Teterboro Airport (TEB) at 09:45 EST. Destination: Palm Beach International (PBI). Passenger manifest includes...",
        "relevance_score": 0.92
    },
    {
        "file_name": "calendar_2015.xlsx",
        "file_type": "xlsx",
        "file_path": "/data/input/spreadsheets/calendar_2015.xlsx",
        "content_snippet": "Meeting scheduled for February 3, 2015 at 2:00 PM. Location: Palm Beach estate. Attendees listed in column D. Subject: Business development discussion...",
        "relevance_score": 0.87
    },
    {
        "file_name": "guest_list_march_2015.dat",
        "file_type": "dat",
        "file_path": "/data/input/data/guest_list_march_2015.dat",
        "content_snippet": "Guest registry for March 2015 events. Format: Name, Date, Location, Status. Contains 47 entries with timestamps and locations primarily in Caribbean region...",
        "relevance_score": 0.85
    },
    {
        "file_name": "property_photos_001.jpg",
        "file_type": "jpg",
        "file_path": "/data/input/images/property_photos_001.jpg",
        "content_snippet": "[OCR] Exterior view of waterfront property. Visible text on signage: 'Little St. James'. Date stamp visible in corner: 03/15/2014...",
        "relevance_score": 0.83
    },
    {
        "file_name": "financial_records_q1_2015.xlsx",
        "file_type": "xlsx",
        "file_path": "/data/input/spreadsheets/financial_records_q1_2015.xlsx",
        "content_snippet": "Quarterly financial summary Q1 2015. Transaction categories include: Travel expenses, Property maintenance, Professional services. Total transactions: 234...",
        "relevance_score": 0.81
    },
    {
        "file_name": "video_transcript_20150420.txt",
        "file_type": "txt",
        "file_path": "/data/processed/transcripts/video_transcript_20150420.txt",
        "content_snippet": "Transcript extracted from video file dated April 20, 2015. Discussion regarding upcoming travel plans and property management decisions. Duration: 14 minutes...",
        "relevance_score": 0.79
    },
    {
        "file_name": "contact_directory.opt",
        "file_type": "opt",
        "file_path": "/data/input/data/contact_directory.opt",
        "content_snippet": "Contact database export. Fields: Name, Phone, Email, Category, Last Contact Date. Contains 156 entries across various categories including business, personal...",
        "relevance_score": 0.76
    },
    {
        "file_name": "aerial_footage_frames.mov",
        "file_type": "mov",
        "file_path": "/data/input/video/aerial_footage_frames.mov",
        "content_snippet": "[Frame Analysis] Aerial video of island property. Duration: 8 minutes. 240 frames extracted. Notable features: mansion, helipad, dock facilities...",
        "relevance_score": 0.74
    },
    {
        "file_name": "correspondence_2014_batch1.pdf",
        "file_type": "pdf",
        "file_path": "/data/input/documents/correspondence_2014_batch1.pdf",
        "content_snippet": "Email and letter correspondence from 2014. Topics include travel arrangements, meeting confirmations, and business communications. 67 pages total...",
        "relevance_score": 0.72
    },
    {
        "file_name": "event_planning_notes.xlsx",
        "file_type": "xlsx",
        "file_path": "/data/input/spreadsheets/event_planning_notes.xlsx",
        "content_snippet": "Event planning spreadsheet with dates, locations, guest counts, and logistical details for events between January 2014 and December 2015...",
        "relevance_score": 0.70
    }
]

MOCK_QA_RESPONSES = {
    "default": {
        "answer": "Based on the available documents, I found several relevant pieces of information. The flight logs from 2014 indicate multiple trips between Teterboro Airport and Palm Beach International, with some flights continuing to Caribbean destinations. The calendar entries from 2015 show various meetings scheduled at the Palm Beach estate and other locations. The guest lists and contact records contain names and dates, though I should note that comprehensive analysis would require reviewing all source documents in detail.",
        "sources": [
            {"file_name": "flight_logs_2014.pdf", "relevance": 0.92},
            {"file_name": "calendar_2015.xlsx", "relevance": 0.87},
            {"file_name": "guest_list_march_2015.dat", "relevance": 0.85}
        ],
        "execution_time_ms": 1250.5
    },
    "flights": {
        "answer": "The flight logs document numerous trips throughout 2014 and 2015. Primary routes include: Teterboro Airport (TEB) to Palm Beach International (PBI), with several flights continuing to Caribbean destinations. The logs contain passenger manifests, departure times, and destination information. Specific details are available in the flight_logs_2014.pdf document.",
        "sources": [
            {"file_name": "flight_logs_2014.pdf", "relevance": 0.95},
            {"file_name": "travel_expenses_q1_2015.xlsx", "relevance": 0.78}
        ],
        "execution_time_ms": 1450.2
    },
    "meetings": {
        "answer": "According to the calendar and scheduling documents, numerous meetings were held throughout 2015. Notable entries include meetings scheduled at the Palm Beach estate in February and March 2015. The calendar_2015.xlsx file contains detailed scheduling information including dates, times, locations, and attendee lists. Event planning notes provide additional context about larger gatherings.",
        "sources": [
            {"file_name": "calendar_2015.xlsx", "relevance": 0.93},
            {"file_name": "event_planning_notes.xlsx", "relevance": 0.84},
            {"file_name": "guest_list_march_2015.dat", "relevance": 0.81}
        ],
        "execution_time_ms": 1680.7
    },
    "locations": {
        "answer": "The documents reference several key locations repeatedly: Palm Beach estate (Florida), Teterboro Airport (New Jersey), Little St. James island (US Virgin Islands), and various other Caribbean locations. Property photos and aerial footage provide visual documentation of some properties. Financial records indicate property maintenance expenses at multiple locations.",
        "sources": [
            {"file_name": "property_photos_001.jpg", "relevance": 0.88},
            {"file_name": "aerial_footage_frames.mov", "relevance": 0.86},
            {"file_name": "flight_logs_2014.pdf", "relevance": 0.85},
            {"file_name": "financial_records_q1_2015.xlsx", "relevance": 0.79}
        ],
        "execution_time_ms": 1820.3
    }
}

MOCK_STATS = {
    "total_files": 1523,
    "total_chunks": 45234,
    "total_embeddings": 45234,
    "files_by_type": {
        "pdf": 234,
        "xlsx": 89,
        "jpg": 456,
        "png": 178,
        "dat": 123,
        "opt": 67,
        "mov": 45,
        "txt": 267,
        "doc": 64
    },
    "processing_status": {
        "pending": 0,
        "processing": 0,
        "completed": 1523,
        "failed": 0
    }
}
```

**Changes:**
- Created realistic mock search results with variety
- Included different file types (pdf, xlsx, jpg, dat, opt, mov, txt)
- Realistic content snippets
- Varied relevance scores (0.70-0.95)
- Multiple Q&A responses based on question type
- Realistic execution times
- Mock stats that look plausible

---

## File: `services/api/requirements.txt`

**Before:** File doesn't exist

**After:**
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-multipart==0.0.6
```

**Changes:**
- Added FastAPI framework
- Added Uvicorn ASGI server
- Added Pydantic for data validation
- Added multipart for file uploads (future use)

---

## File: `services/api/Dockerfile`

**Before:** File doesn't exist

**After:**
```dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run uvicorn server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

**Changes:**
- Created lightweight Python container
- Installed dependencies
- Configured for development with --reload
- Exposed port 8000

---

## Testing Commands

### Start API in Docker
```bash
cd services/api
docker build -t doc-analyzer-api .
docker run -p 8000:8000 doc-analyzer-api

# Or with docker-compose
docker-compose up api
```

### Test Endpoints
```bash
# Health check
curl http://localhost:8000/health

# Stats
curl http://localhost:8000/stats

# Semantic search
curl -X POST http://localhost:8000/search/semantic \
  -H "Content-Type: application/json" \
  -d '{"query": "flights to Caribbean", "limit": 5}'

# Keyword search
curl -X POST http://localhost:8000/search/keyword \
  -H "Content-Type: application/json" \
  -d '{"query": "meetings", "limit": 10}'

# Q&A
curl -X POST http://localhost:8000/qa \
  -H "Content-Type: application/json" \
  -d '{"question": "What locations are mentioned?", "context_limit": 10}'
```

### View API Docs
```bash
# Open in browser
open http://localhost:8000/docs
```

---

## Summary

**Total New Files:** 5
- main.py (150 lines)
- models.py (120 lines)
- mock_data.py (100 lines)
- requirements.txt (4 lines)
- Dockerfile (15 lines)

**Total Lines of Code:** ~390 lines

**No Existing Files Modified** (except docker-compose.yml verification)

All code is ready to copy and test immediately!
