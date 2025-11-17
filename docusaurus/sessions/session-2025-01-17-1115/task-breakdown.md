# Task Breakdown - Build Minimal API with Mock Endpoints

## Task 1: Create FastAPI Application Structure

**Complexity:** Simple
**Dependencies:** None
**Estimated Time:** 30 minutes

### Affected Components
- **Model:** New file structure in `services/api/`
- **View:** None
- **Controller:** FastAPI application setup, routing, CORS

### Subtasks
1. Create `services/api/` directory
2. Create `main.py` with FastAPI app
3. Create `requirements.txt` with dependencies
4. Create `Dockerfile` for containerization
5. Add CORS middleware for frontend access
6. Add basic error handling

### Success Criteria
- [ ] FastAPI app starts without errors
- [ ] `/` root returns welcome message
- [ ] CORS allows `localhost:3000` origin
- [ ] Docker container builds successfully

---

## Task 2: Define Data Models

**Complexity:** Simple
**Dependencies:** Task 1
**Estimated Time:** 20 minutes

### Affected Components
- **Model:** Pydantic models for request/response validation
- **View:** None
- **Controller:** Type hints in endpoints

### Subtasks
1. Create `models.py`
2. Define `SearchRequest` model
3. Define `SearchResult` model
4. Define `QARequest` model
5. Define `QAResponse` model
6. Define `HealthResponse` model
7. Define `StatsResponse` model

### Success Criteria
- [ ] All models have proper type hints
- [ ] Models match frontend expectations
- [ ] Pydantic validation works
- [ ] Models are documented with examples

---

## Task 3: Create Mock Data

**Complexity:** Simple
**Dependencies:** Task 2
**Estimated Time:** 15 minutes

### Affected Components
- **Model:** Mock data constants
- **View:** None
- **Controller:** None

### Subtasks
1. Create `mock_data.py`
2. Create realistic search results (10-15 samples)
3. Create Q&A responses (5-10 samples)
4. Create stats data
5. Add variety (different file types, scores, etc.)

### Success Criteria
- [ ] Mock data looks realistic
- [ ] Variety in results (PDFs, Excel, images, etc.)
- [ ] Relevance scores vary realistically
- [ ] Q&A sources match file names in search results

---

## Task 4: Implement Mock Search Endpoints

**Complexity:** Simple
**Dependencies:** Tasks 2, 3
**Estimated Time:** 25 minutes

### Affected Components
- **Model:** None (using mock data)
- **View:** None
- **Controller:** `/search/semantic` and `/search/keyword` endpoints

### Subtasks
1. Create `POST /search/semantic` endpoint
2. Create `POST /search/keyword` endpoint
3. Accept `query` and `limit` parameters
4. Return mock search results
5. Add response validation
6. Add example requests in docstrings

### Success Criteria
- [ ] Both endpoints respond with 200 OK
- [ ] Results match `SearchResult` model
- [ ] Limit parameter works (defaults to 20)
- [ ] Results include file names, types, snippets, scores
- [ ] Frontend receives and displays results

---

## Task 5: Implement Mock Q&A Endpoint

**Complexity:** Simple
**Dependencies:** Tasks 2, 3
**Estimated Time:** 20 minutes

### Affected Components
- **Model:** None (using mock data)
- **View:** None
- **Controller:** `/qa` endpoint

### Subtasks
1. Create `POST /qa` endpoint
2. Accept `question` and `context_limit` parameters
3. Return mock answer based on question
4. Include mock sources
5. Add realistic execution time
6. Add response validation

### Success Criteria
- [ ] Endpoint responds with 200 OK
- [ ] Answer is relevant to question (simple matching)
- [ ] Sources list is realistic
- [ ] Execution time is included
- [ ] Frontend displays answer and sources

---

## Task 6: Implement Utility Endpoints

**Complexity:** Simple
**Dependencies:** Task 1
**Estimated Time:** 15 minutes

### Affected Components
- **Model:** Health and stats models
- **View:** None
- **Controller:** `/health` and `/stats` endpoints

### Subtasks
1. Create `GET /health` endpoint
2. Return service status, timestamp
3. Create `GET /stats` endpoint
4. Return mock file counts by type
5. Return mock processing stats

### Success Criteria
- [ ] Health endpoint returns service status
- [ ] Stats endpoint returns realistic counts
- [ ] Both endpoints use proper models
- [ ] Stats data looks believable

---

## Task 7: Test Integration with Frontend

**Complexity:** Simple
**Dependencies:** Tasks 4, 5, 6
**Estimated Time:** 30 minutes

### Affected Components
- **Model:** None
- **View:** Frontend React components
- **Controller:** None

### Subtasks
1. Start API: `docker-compose up api`
2. Start frontend: `cd docusaurus && npm start`
3. Test search functionality
4. Test Q&A functionality
5. Check browser console for errors
6. Verify CORS is working
7. Test different queries
8. Verify results display correctly

### Success Criteria
- [ ] API is accessible from frontend
- [ ] No CORS errors
- [ ] Search results appear in UI
- [ ] Q&A answers appear in UI
- [ ] No console errors
- [ ] UI looks good with mock data

---

## Task 8: Add API Documentation

**Complexity:** Simple
**Dependencies:** Tasks 4, 5, 6
**Estimated Time:** 15 minutes

### Affected Components
- **Model:** None
- **View:** Swagger UI
- **Controller:** OpenAPI schema generation

### Subtasks
1. Add docstrings to all endpoints
2. Add request/response examples
3. Test Swagger UI at `/docs`
4. Verify all endpoints are documented
5. Test "Try it out" functionality

### Success Criteria
- [ ] `/docs` shows interactive API documentation
- [ ] All endpoints are listed
- [ ] Request/response schemas are clear
- [ ] Examples are helpful
- [ ] "Try it out" works for all endpoints

---

## Dependency Graph

```
Task 1 (FastAPI Setup)
  ↓
Task 2 (Data Models) ──┐
  ↓                    │
Task 3 (Mock Data)     │
  ↓                    │
  ├─→ Task 4 (Search) ─┤
  │                    │
  └─→ Task 5 (Q&A) ────┤
                       │
Task 1 ────→ Task 6 (Utils) ──┘
                       │
All Tasks ───→ Task 7 (Testing)
                       │
Tasks 4,5,6 ──→ Task 8 (Docs)
```

## Total Estimated Time

- **Simple tasks:** 8 tasks × 15-30 min average = 2-3 hours total

## Priority Order

1. **Task 1** - FastAPI Setup (foundation)
2. **Task 2** - Data Models (enables everything)
3. **Task 3** - Mock Data (needed for endpoints)
4. **Task 4** - Search Endpoints (high value)
5. **Task 5** - Q&A Endpoint (high value)
6. **Task 6** - Utility Endpoints (monitoring)
7. **Task 7** - Integration Testing (verify it works)
8. **Task 8** - Documentation (polish)

## Testing Strategy

### Unit Tests (Optional for Mock Version)
- Not critical for mock endpoints
- Can add later when implementing real logic

### Integration Tests (Required)
1. Start API in Docker
2. Test each endpoint with `curl`
3. Verify responses match schemas
4. Test from frontend UI
5. Check browser console

### Manual Testing Checklist
- [ ] API starts in Docker
- [ ] Health check responds
- [ ] Stats endpoint returns data
- [ ] Search returns results
- [ ] Q&A returns answers
- [ ] Swagger docs work
- [ ] Frontend can connect
- [ ] No CORS errors
- [ ] Results display in UI

## Rollback Plan

If anything goes wrong:

1. **API won't start:**
   - Check Docker logs: `docker-compose logs api`
   - Verify requirements.txt syntax
   - Check for Python syntax errors

2. **CORS errors:**
   - Update CORS origins in main.py
   - Restart API container

3. **Frontend can't connect:**
   - Verify API is on port 8000
   - Check docker-compose port mapping
   - Verify CORS configuration

4. **Complete rollback:**
   ```bash
   # Remove API service
   docker-compose down api

   # Delete API code
   rm -rf services/api
   ```

Easy to start over with no dependencies!
