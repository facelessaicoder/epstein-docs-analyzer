# Session: Build Minimal API with Mock Endpoints

**Session ID:** session-2025-01-17-1115
**Date:** 2025-01-17
**Status:** 📋 Awaiting Approval

## High-Level Goals

Build a minimal FastAPI backend with mock endpoints to make the existing frontend UI fully functional for testing. This unlocks the ability to test and iterate on the UI while building out real backend functionality in future sessions.

## Objectives

1. **FastAPI Skeleton**
   - Create basic FastAPI application structure
   - Add CORS configuration for frontend access
   - Set up proper error handling

2. **Mock Search Endpoints**
   - `/search/semantic` - Returns hardcoded search results
   - `/search/keyword` - Returns hardcoded search results
   - Realistic mock data matching expected schema

3. **Mock Q&A Endpoint**
   - `/qa` - Returns hardcoded Q&A responses
   - Mock sources list
   - Realistic response times

4. **Health & Stats Endpoints**
   - `/health` - Service health check
   - `/stats` - Mock system statistics
   - Ready for monitoring integration

5. **API Documentation**
   - Auto-generated Swagger/OpenAPI docs at `/docs`
   - Request/response schemas defined
   - Example requests provided

## Why This Session?

**ROI:** ⭐⭐⭐⭐⭐ (Highest possible)
**Effort:** 🔨 Low (2-3 hours)
**Impact:** Unlocks entire frontend for testing and development

This is the #1 priority from the ROI analysis because:
- Frontend is ready and waiting
- Mock data allows UI iteration without backend dependencies
- Provides foundation for real endpoints later
- Immediate visual feedback on progress
- Low complexity, high value

## Summary of Changes

### New Files to Create
- `services/api/main.py` - FastAPI application
- `services/api/requirements.txt` - Python dependencies
- `services/api/Dockerfile` - Container configuration
- `services/api/models.py` - Pydantic models for request/response
- `services/api/mock_data.py` - Hardcoded mock data

### Existing Files to Modify
- `docker-compose.yml` - Ensure API service is properly configured
- `.env` - Add any required environment variables

### No Changes Needed
- Frontend code (already ready)
- Database (not needed for mock endpoints)
- Other services (not started yet)

## Links to Related Documentation

- [Task Breakdown](./task-breakdown.md) - Detailed task hierarchy
- [MVC Architecture](./mvc-architecture.md) - Architectural analysis
- [Code Snippets](./code-snippets.md) - Complete code examples
- [Architecture Diagram](./diagrams/architecture.mmd) - System overview
- [Data Flow Diagram](./diagrams/data-flow.mmd) - Request/response flow
- [Sequence Diagram](./diagrams/sequence.mmd) - API interaction flow

## Success Criteria

- [ ] API starts successfully via `docker-compose up api`
- [ ] Health check responds at `http://localhost:8000/health`
- [ ] Search UI receives results when searching
- [ ] Q&A UI receives answers when asking questions
- [ ] API docs accessible at `http://localhost:8000/docs`
- [ ] No CORS errors in browser console
- [ ] Mock data looks realistic and matches schema
- [ ] Response times are fast (< 100ms for mocks)

## Risk Assessment

**Low Risk Session:**
- No database dependencies
- No external service dependencies
- No complex logic
- Easy to test
- Easy to rollback if needed

**Potential Issues:**
- CORS configuration might need adjustment
- Mock data schema might not match frontend expectations exactly

**Mitigation:**
- Test with frontend after each endpoint
- Iterate on mock data structure as needed
- Keep mock data simple initially

## Time Estimate

**Total:** 2-3 hours

- FastAPI skeleton: 30 minutes
- Mock endpoints: 1 hour
- Testing & debugging: 30-60 minutes
- Documentation: 30 minutes

## Next Steps After This Session

1. **Phase 2:** Setup PostgreSQL database
2. **Phase 3:** Build real file ingestion
3. **Phase 4:** Replace mock endpoints with real logic
4. **Phase 5:** Add OCR and embedding workers

This session is the foundation that makes all subsequent work testable!
