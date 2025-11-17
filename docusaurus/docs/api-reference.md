---
sidebar_position: 5
---

# API Reference

Complete reference for the Epstein Document Analyzer REST API.

## Base URL

```
http://localhost:8000
```

## Interactive Documentation

Visit http://localhost:8000/docs for interactive API documentation with:
- Try-it-out functionality
- Request/response schemas
- Example requests
- Authentication details

## Endpoints

### Health Check

#### `GET /health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-17T10:30:00Z"
}
```

---

### Statistics

#### `GET /stats`

Get system statistics and document counts.

**Response:**
```json
{
  "total_files": 1523,
  "total_chunks": 45234,
  "total_embeddings": 45234,
  "files_by_type": {
    "pdf": 234,
    "xlsx": 89,
    "jpg": 456,
    "dat": 123,
    "opt": 67,
    "mov": 45
  },
  "processing_status": {
    "pending": 12,
    "processing": 3,
    "completed": 1508,
    "failed": 0
  }
}
```

---

### Search

#### `POST /search/semantic`

Semantic search using vector embeddings.

**Request:**
```json
{
  "query": "meetings in 2015",
  "limit": 20
}
```

**Parameters:**
- `query` (required): Search query string
- `limit` (optional): Maximum results to return (default: 20)

**Response:**
```json
[
  {
    "file_name": "calendar_2015.pdf",
    "file_type": "pdf",
    "file_path": "/data/input/documents/calendar_2015.pdf",
    "content_snippet": "Meeting scheduled for January 15, 2015 with...",
    "relevance_score": 0.89
  }
]
```

#### `POST /search/keyword`

Keyword-based full-text search.

**Request:**
```json
{
  "query": "flight logs",
  "limit": 20
}
```

**Response:** Same format as semantic search.

---

### Q&A

#### `POST /qa`

Ask questions about documents using RAG.

**Request:**
```json
{
  "question": "Who attended meetings in 2015?",
  "context_limit": 10
}
```

**Parameters:**
- `question` (required): Question string
- `context_limit` (optional): Number of document chunks to use as context (default: 10)

**Response:**
```json
{
  "answer": "Based on the documents, the following people attended meetings in 2015: John Doe, Jane Smith...",
  "sources": [
    {
      "file_name": "calendar_2015.pdf",
      "relevance": 0.92
    },
    {
      "file_name": "guest_list.xlsx",
      "relevance": 0.87
    }
  ],
  "execution_time_ms": 12453
}
```

---

### Files

#### `GET /files`

List all indexed files.

**Query Parameters:**
- `limit` (optional): Maximum files to return (default: 100)
- `offset` (optional): Pagination offset (default: 0)
- `file_type` (optional): Filter by file type (pdf, xlsx, etc.)

**Example:**
```bash
GET /files?limit=50&offset=0&file_type=pdf
```

**Response:**
```json
{
  "total": 1523,
  "files": [
    {
      "id": "uuid-here",
      "file_name": "document.pdf",
      "file_type": "pdf",
      "file_path": "/data/input/document.pdf",
      "file_size": 1024000,
      "ingestion_date": "2025-01-17T09:00:00Z",
      "processing_status": "completed",
      "chunk_count": 45
    }
  ]
}
```

#### `GET /files/{file_id}`

Get details for a specific file.

**Response:**
```json
{
  "id": "uuid-here",
  "file_name": "document.pdf",
  "file_type": "pdf",
  "file_path": "/data/input/document.pdf",
  "file_size": 1024000,
  "ingestion_date": "2025-01-17T09:00:00Z",
  "processing_status": "completed",
  "chunk_count": 45,
  "chunks": [
    {
      "chunk_id": "uuid-chunk",
      "content": "Extracted text content...",
      "page_number": 1
    }
  ]
}
```

---

### Ingestion

#### `POST /api/ingest/start`

Manually trigger document ingestion.

**Response:**
```json
{
  "status": "started",
  "message": "Ingestion process initiated"
}
```

#### `POST /api/ingest/requeue`

Requeue failed files for processing.

**Response:**
```json
{
  "status": "requeued",
  "count": 5
}
```

---

## Error Responses

All endpoints return standard HTTP status codes:

### Success Codes
- `200 OK` - Request successful
- `201 Created` - Resource created

### Client Error Codes
- `400 Bad Request` - Invalid request parameters
- `404 Not Found` - Resource not found
- `422 Unprocessable Entity` - Validation error

### Server Error Codes
- `500 Internal Server Error` - Server error
- `503 Service Unavailable` - Service temporarily unavailable

**Error Response Format:**
```json
{
  "detail": "Error message describing what went wrong"
}
```

## Rate Limiting

Currently no rate limiting is enforced. For production deployments, consider implementing rate limiting.

## Authentication

Currently no authentication is required. For production deployments:
- Add API key authentication
- Implement OAuth2
- Use JWT tokens

## CORS

CORS is enabled for:
- `http://localhost:3000`
- `http://localhost:3001`

Modify in `services/api/main.py` for production.

## WebSocket Support

Not currently implemented. Future feature for:
- Real-time ingestion progress
- Live search suggestions
- Streaming LLM responses

## Example Usage

### Python
```python
import requests

# Semantic search
response = requests.post('http://localhost:8000/search/semantic', json={
    'query': 'meetings in 2015',
    'limit': 10
})
results = response.json()

# Q&A
response = requests.post('http://localhost:8000/qa', json={
    'question': 'Who attended meetings?',
    'context_limit': 10
})
answer = response.json()
```

### JavaScript
```javascript
// Semantic search
const searchResponse = await fetch('http://localhost:8000/search/semantic', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: 'meetings in 2015', limit: 10 })
});
const results = await searchResponse.json();

// Q&A
const qaResponse = await fetch('http://localhost:8000/qa', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    question: 'Who attended meetings?',
    context_limit: 10
  })
});
const answer = await qaResponse.json();
```

### cURL
```bash
# Semantic search
curl -X POST http://localhost:8000/search/semantic \
  -H "Content-Type: application/json" \
  -d '{"query": "meetings in 2015", "limit": 10}'

# Q&A
curl -X POST http://localhost:8000/qa \
  -H "Content-Type: application/json" \
  -d '{"question": "Who attended meetings?", "context_limit": 10}'

# Get stats
curl http://localhost:8000/stats
```

## Next Steps

- [Learn about Search](./search-guide.md)
- [Learn about Q&A](./qa-guide.md)
- [Configure the system](./configuration.md)
- [Explore interactive docs](http://localhost:8000/docs)
