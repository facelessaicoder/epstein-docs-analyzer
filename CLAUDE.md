# Claude Code Session Documentation Requirements

## Overview
Before starting any coding tasks, Claude must create comprehensive session documentation that breaks down the implementation from an MVC (Model-View-Controller) architectural perspective.

## Documentation Structure

### Session Directory Location
```
docusaurus/sessions/
└── session-{YYYY-MM-DD-HHMM}/
    ├── README.md (Session overview)
    ├── task-breakdown.md
    ├── mvc-architecture.md
    ├── code-snippets.md
    └── diagrams/
        ├── architecture.mmd
        ├── data-flow.mmd
        └── sequence.mmd
```

### Required Documentation Files

#### 1. README.md (Session Overview)
- Session timestamp and unique identifier
- High-level goals and objectives
- Summary of changes to be made
- Links to related documentation

#### 2. task-breakdown.md
Must include:
- **Task hierarchy** - Parent tasks and subtasks
- **Dependencies** - What needs to be completed first
- **Estimated complexity** - Simple/Medium/Complex
- **Affected components** - Which parts of the system will change
- **Success criteria** - How to verify completion

Example structure:
```markdown
## Task 1: Update Authentication System
- **Complexity**: Medium
- **Dependencies**: None
- **Affected Components**:
  - Model: User model
  - View: Login component
  - Controller: Auth controller
- **Success Criteria**:
  - [ ] Users can log in with new flow
  - [ ] Tests pass
  - [ ] Security audit complete
```

#### 3. mvc-architecture.md
Detailed breakdown from MVC perspective:

**Model Layer Changes:**
- Database schema modifications
- Data validation rules
- Business logic updates
- Code snippets with before/after comparisons

**View Layer Changes:**
- UI component modifications
- Template updates
- User interaction flows
- Screenshots or wireframes (if applicable)

**Controller Layer Changes:**
- Route changes
- Request handling logic
- Response formatting
- API endpoint modifications

#### 4. code-snippets.md
Must include:
- **Before** and **After** code comparisons
- Inline comments explaining changes
- Import statements and dependencies
- Error handling examples
- Test cases

Format:
```markdown
### File: `services/api/main.py`

**Before:**
\```python
# Old implementation
def process_file(file_id):
    return {"status": "ok"}
\```

**After:**
\```python
# New implementation with error handling
async def process_file(file_id: UUID) -> Dict[str, Any]:
    try:
        file = await db.get_file(str(file_id))
        return {"status": "success", "file": file}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")
\```

**Changes:**
- Added async/await for better performance
- Added type hints for clarity
- Added proper error handling
- Converted file_id to string for database query
```

#### 5. Mermaid Diagrams

**architecture.mmd** - System architecture:
```mermaid
graph TB
    Client[Web UI]
    API[FastAPI Backend]
    DB[(PostgreSQL)]
    Redis[(Redis Queue)]
    Workers[Processing Workers]

    Client -->|HTTP| API
    API -->|Query| DB
    API -->|Queue Jobs| Redis
    Workers -->|Consume| Redis
    Workers -->|Update| DB
```

**data-flow.mmd** - Data flow diagram:
```mermaid
sequenceDiagram
    participant U as User
    participant UI as Web UI
    participant API as API Server
    participant DB as Database
    participant Q as Queue
    participant W as Worker

    U->>UI: Upload File
    UI->>API: POST /files
    API->>DB: Insert File Metadata
    API->>Q: Queue Processing Job
    API->>UI: Return File ID
    UI->>U: Show Success
    W->>Q: Poll for Jobs
    Q->>W: Return Job
    W->>DB: Update Status
```

**sequence.mmd** - Detailed sequence diagrams for complex operations

## When to Create Documentation

**ALWAYS create session docs BEFORE coding when:**
- Implementing new features
- Refactoring existing code
- Fixing complex bugs
- Updating architecture
- Making breaking changes

**You MAY skip session docs for:**
- Typo fixes
- Comment updates
- Minor configuration changes
- Hot fixes (but document after the fix)

## Example Session

```
docusaurus/sessions/session-2025-01-17-1430/
├── README.md
│   └── "Session: Fix UUID Serialization in Ingestion Service"
├── task-breakdown.md
│   └── Lists 3 tasks: 1) Fix UUID issue, 2) Add tests, 3) Update docs
├── mvc-architecture.md
│   └── Model: UUID to string conversion
│   └── Controller: Queue message formatting
├── code-snippets.md
│   └── Before/after for main.py line 173
└── diagrams/
    └── data-flow.mmd
        └── Shows file ingestion → queue → workers flow
```

## Compliance

- Claude MUST create this documentation structure before writing code
- Claude MUST include code snippets for all significant changes
- Claude MUST include at least one Mermaid diagram showing data/control flow
- Claude SHOULD update existing session docs if returning to previous work

## **MANDATORY REVIEW PROCESS**

### Before Any Coding Begins:

1. **Create Complete Session Documentation** (all 5 components)
2. **Present Documentation to User for Review**
3. **Wait for Explicit Approval** - User must review and approve the plan
4. **Only After Approval** - Begin implementation

### Review Checklist:

The user will review:
- [ ] Task breakdown is clear and achievable
- [ ] MVC architecture makes sense
- [ ] Estimated time/complexity is reasonable
- [ ] Success criteria are well-defined
- [ ] No critical issues or blockers identified

### Approval Required:

User will respond with one of:
- ✅ **"Approved"** or **"Go ahead"** → Proceed with implementation
- 🔄 **"Revise [specific feedback]"** → Update docs and re-submit
- ❌ **"Cancel"** or **"Skip this session"** → Do not implement

**IMPORTANT:** Claude must NOT write any implementation code until receiving explicit approval from the user. Documentation and planning are always done first and presented for review.

## Benefits

This documentation approach:
- ✓ Provides clear audit trail of all changes
- ✓ Makes it easy to understand why changes were made
- ✓ Helps onboard new developers
- ✓ Creates reusable patterns and examples
- ✓ Facilitates code review
- ✓ Serves as technical debt documentation

---

## **VIBE CODING STANDARDS**

### File Header Requirements

**MANDATORY:** Every source code file MUST include a header with the following information:

```python
"""
File: services/api/endpoints/search.py
Dependencies: fastapi, pydantic, sqlalchemy, pgvector
Purpose: Semantic and keyword search endpoints for document retrieval

This module provides search functionality using:
- Vector similarity search via pgvector
- Full-text keyword search via PostgreSQL
- Hybrid search combining both methods

Maintenance Notes:
- Search limit defaults to 20, max 100
- Embeddings are generated by sentence-transformers
- CORS configured for localhost:3000 development
- Last updated: 2025-01-17 (Added hybrid search)
"""
```

**TypeScript/JavaScript Example:**
```typescript
/**
 * File: docusaurus/src/pages/search.tsx
 * Dependencies: react, @docusaurus/router, axios
 * Purpose: Search interface for semantic and keyword document queries
 *
 * This component provides:
 * - Search input with query validation
 * - Result display with relevance scores
 * - Filter controls for file types
 *
 * Maintenance Notes:
 * - API endpoint: http://localhost:8000/search/semantic
 * - Results limited to 20 by default
 * - Uses debouncing for search-as-you-type (300ms delay)
 * - Last updated: 2025-01-17 (Fixed process.env browser error)
 */
```

### Function Documentation Standards

**MANDATORY:** Every function MUST be wrapped with clear documentation:

```python
def semantic_search(query: str, limit: int = 20, filters: Optional[Dict] = None) -> List[SearchResult]:
    """
    Perform semantic search using vector embeddings.

    AI-Generated Function: Uses pgvector cosine similarity

    Inputs:
        - query (str): Natural language search query
        - limit (int, optional): Maximum results to return (default: 20, max: 100)
        - filters (Dict, optional): File type or date filters
            Example: {"file_type": "pdf", "date_after": "2014-01-01"}

    Expected Output:
        - List[SearchResult]: Ranked list of matching documents with:
            - file_name: Document filename
            - snippet: Relevant text excerpt
            - score: Relevance score (0.0-1.0)
            - metadata: File metadata (type, size, date)

    Raises:
        - ValueError: If limit exceeds 100 or query is empty
        - DatabaseError: If vector search fails

    Example:
        >>> results = semantic_search("flight logs 2014", limit=10)
        >>> print(results[0].file_name)
        'flight_logs_2014.pdf'

    SOLID Principles Applied:
        - Single Responsibility: Only handles search, not result formatting
        - Dependency Inversion: Accepts database connection via DI
    """
    # Input validation
    if not query or not query.strip():
        raise ValueError("Query cannot be empty")

    if limit > 100:
        raise ValueError("Limit cannot exceed 100")

    # Generate query embedding
    embedding = generate_embedding(query)

    # Perform vector search
    results = db.vector_search(
        embedding=embedding,
        limit=limit,
        filters=filters
    )

    return results
```

**TypeScript Example:**
```typescript
/**
 * Fetch search results from API
 *
 * AI-Generated Function: Handles API communication for search
 *
 * @param query - Search query string
 * @param searchType - 'semantic' or 'keyword'
 * @param limit - Maximum results (default: 20)
 *
 * @returns Promise<SearchResult[]> - Array of search results with:
 *   - fileName: Name of matching document
 *   - snippet: Relevant text excerpt
 *   - score: Relevance score (0-1)
 *   - fileType: Document type (pdf, xlsx, etc.)
 *
 * @throws Error if API request fails or returns non-200 status
 *
 * @example
 * ```typescript
 * const results = await fetchSearchResults("epstein island", "semantic", 10);
 * console.log(results[0].fileName);
 * ```
 *
 * SOLID Principles:
 * - Single Responsibility: Only fetches data, doesn't transform
 * - Open/Closed: Easily extended for new search types
 */
async function fetchSearchResults(
  query: string,
  searchType: 'semantic' | 'keyword',
  limit: number = 20
): Promise<SearchResult[]> {
  // Input validation
  if (!query.trim()) {
    throw new Error("Query cannot be empty");
  }

  // API call
  const response = await axios.post(`${API_URL}/search/${searchType}`, {
    query,
    limit
  });

  return response.data;
}
```

### Pre-Generation Code Checks

**MANDATORY:** Before generating or editing code, Claude MUST:

1. **Check for Existing Patterns**
   - Read existing files in the same directory
   - Identify naming conventions (camelCase, snake_case, etc.)
   - Match existing error handling patterns
   - Follow established import organization

2. **Verify Dependencies**
   - Check if imports are already used elsewhere
   - Verify versions match existing requirements
   - Ensure no duplicate or conflicting dependencies

3. **Review File Headers**
   - Check if file already has a header
   - Update "Last updated" date if editing existing file
   - Add to maintenance notes what changed

4. **Pattern Consistency Check**
   ```
   ✓ Are we using async/await or callbacks?
   ✓ Are we using classes or functional components?
   ✓ What's the established error handling pattern?
   ✓ How are other endpoints structured?
   ✓ What logging format is used?
   ```

### SOLID Design Principles

**MANDATORY:** All code MUST adhere to SOLID principles:

#### 1. **Single Responsibility Principle (SRP)**
Each function/class should do ONE thing only.

❌ **Bad:**
```python
def process_file(file_path):
    # Does too much: reads, parses, validates, stores
    content = open(file_path).read()
    parsed = parse_pdf(content)
    if not is_valid(parsed):
        raise ValueError()
    db.store(parsed)
    send_notification("File processed")
```

✅ **Good:**
```python
def read_file(file_path: str) -> bytes:
    """Read file content from disk."""
    return open(file_path, 'rb').read()

def parse_pdf_content(content: bytes) -> Document:
    """Parse PDF bytes into Document object."""
    return parse_pdf(content)

def validate_document(doc: Document) -> bool:
    """Validate document structure and content."""
    return is_valid(doc)
```

#### 2. **Open/Closed Principle (OCP)**
Open for extension, closed for modification.

✅ **Good:** Use protocols/interfaces
```python
class SearchStrategy(Protocol):
    def search(self, query: str) -> List[Result]:
        ...

class SemanticSearch(SearchStrategy):
    def search(self, query: str) -> List[Result]:
        # Vector search implementation
        pass

class KeywordSearch(SearchStrategy):
    def search(self, query: str) -> List[Result]:
        # Keyword search implementation
        pass
```

#### 3. **Liskov Substitution Principle (LSP)**
Subtypes must be substitutable for their base types.

#### 4. **Interface Segregation Principle (ISP)**
Don't force clients to depend on methods they don't use.

#### 5. **Dependency Inversion Principle (DIP)**
Depend on abstractions, not concretions.

✅ **Good:** Inject dependencies
```python
def process_documents(
    db: DatabaseProtocol,
    storage: StorageProtocol,
    logger: LoggerProtocol
):
    # Function depends on interfaces, not concrete implementations
    pass
```

### Issue Detection and Escalation

**MANDATORY:** If Claude detects ANY of the following, STOP and inform the user immediately:

#### 🚨 Red Flags - Stop Immediately

1. **SOLID Violation Detected**
   ```
   "⚠️ DESIGN ISSUE DETECTED

   Location: services/api/main.py:45
   Issue: Function 'process_and_store_file' violates Single Responsibility

   Current: Function reads file, parses, validates, and stores (4 responsibilities)
   Recommendation: Split into separate functions:
   - read_file()
   - parse_content()
   - validate_document()
   - store_document()

   Should I proceed with refactoring? This will require session documentation."
   ```

2. **Code Duplication**
   ```
   "⚠️ DUPLICATION DETECTED

   Found: Similar validation logic in 3 files:
   - services/api/endpoints/search.py:23
   - services/api/endpoints/qa.py:34
   - services/ingestion/validator.py:12

   Recommendation: Extract to shared validation module
   Location: services/api/validation/common.py

   Should I create a shared validator?"
   ```

3. **Security Concerns**
   ```
   "🔒 SECURITY ISSUE DETECTED

   Location: services/api/endpoints/files.py:67
   Issue: SQL query uses string concatenation (SQL injection risk)

   Current: f"SELECT * FROM files WHERE name = '{file_name}'"
   Fix: Use parameterized query with prepared statement

   This is a CRITICAL issue. Should I fix immediately?"
   ```

4. **Performance Anti-Patterns**
   ```
   "⚡ PERFORMANCE ISSUE DETECTED

   Location: services/embeddings/generator.py:45
   Issue: N+1 query problem - loading documents in loop

   Current: for doc in docs: db.load_embeddings(doc.id)
   Recommendation: Batch load - db.load_embeddings_batch([d.id for d in docs])

   Impact: Could cause 1000+ queries instead of 1
   Should I refactor?"
   ```

5. **Missing Error Handling**
   ```
   "⚠️ ERROR HANDLING MISSING

   Location: services/ocr/worker.py:89
   Issue: External API call with no try/catch

   Risk: Uncaught exceptions will crash worker
   Recommendation: Add exception handling for:
   - Network timeouts
   - API rate limits
   - Invalid responses

   Should I add proper error handling?"
   ```

6. **Inconsistent Patterns**
   ```
   "⚠️ PATTERN INCONSISTENCY DETECTED

   Issue: Mixing async/await with callbacks

   Found:
   - File 1: Uses async/await (modern)
   - File 2: Uses callbacks (legacy)
   - File 3: Uses promises.then() (mixed)

   Recommendation: Standardize on async/await
   This affects 12 files across 3 services.

   Should I create a refactoring session?"
   ```

### Code Update Workflow

**MANDATORY WORKFLOW** when editing existing files:

```
1. READ the existing file completely
2. CHECK the file header - note last update date
3. IDENTIFY existing patterns (naming, structure, error handling)
4. LOOK for similar functions - match their documentation style
5. SCAN for SOLID violations in surrounding code
6. IF violations found → STOP and inform user
7. IF no violations → Proceed with edit
8. UPDATE file header:
   - Increment "Last updated" date
   - Add maintenance note describing change
9. ENSURE new code matches existing patterns
10. ADD proper function documentation (inputs/outputs)
```

### Example: Complete File with Standards

```python
"""
File: services/api/endpoints/search.py
Dependencies: fastapi, pydantic, sqlalchemy, sentence-transformers
Purpose: Search endpoints for semantic and keyword document retrieval

This module provides:
- POST /search/semantic - Vector similarity search
- POST /search/keyword - Full-text PostgreSQL search
- POST /search/hybrid - Combined search with result fusion

Maintenance Notes:
- 2025-01-17: Initial implementation with mock data
- 2025-01-18: Added pgvector integration
- 2025-01-19: Implemented result caching with Redis
- 2025-01-20: Added hybrid search with RRF (Reciprocal Rank Fusion)

SOLID Compliance:
- SRP: Each endpoint handles one search type
- OCP: Search strategies extensible via SearchStrategy protocol
- DIP: Database injected via dependency injection
"""

from typing import List, Optional, Dict, Protocol
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import SearchResult
from ..search.strategies import SemanticSearch, KeywordSearch, HybridSearch

router = APIRouter(prefix="/search", tags=["search"])


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class SearchRequest(BaseModel):
    """
    Search request model with validation.

    Attributes:
        query: Natural language search query (1-500 chars)
        limit: Maximum results to return (1-100)
        filters: Optional filters (file_type, date_range, etc.)
    """
    query: str = Field(..., min_length=1, max_length=500)
    limit: int = Field(default=20, ge=1, le=100)
    filters: Optional[Dict[str, any]] = None


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/semantic", response_model=List[SearchResult])
async def semantic_search(
    request: SearchRequest,
    db: Session = Depends(get_db)
) -> List[SearchResult]:
    """
    Perform semantic search using vector embeddings.

    AI-Generated Function: Vector similarity search via pgvector

    Inputs:
        - request (SearchRequest): Search parameters
            - query: Natural language search query
            - limit: Max results (default 20, max 100)
            - filters: Optional file type/date filters
        - db (Session): Database session (injected)

    Expected Output:
        - List[SearchResult]: Ranked results with:
            - file_name: Document filename
            - snippet: Relevant text excerpt (200 chars)
            - score: Cosine similarity score (0.0-1.0)
            - metadata: File type, size, date

    Raises:
        - HTTPException(400): Invalid query or filters
        - HTTPException(500): Search service unavailable

    Example:
        POST /search/semantic
        {
            "query": "flight logs to Caribbean",
            "limit": 10,
            "filters": {"file_type": "pdf"}
        }

    SOLID Principles:
        - SRP: Only handles semantic search endpoint
        - DIP: Depends on SearchStrategy interface
    """
    try:
        # Validate input
        if not request.query.strip():
            raise HTTPException(
                status_code=400,
                detail="Query cannot be empty"
            )

        # Execute search using strategy pattern
        search_strategy = SemanticSearch(db)
        results = await search_strategy.search(
            query=request.query,
            limit=request.limit,
            filters=request.filters
        )

        return results

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Log error (logging injected elsewhere)
        raise HTTPException(
            status_code=500,
            detail="Search service temporarily unavailable"
        )
```

### Checklist Before Committing Code

- [ ] File header present with all required fields
- [ ] All functions have input/output documentation
- [ ] SOLID principles followed (no violations)
- [ ] Consistent with existing codebase patterns
- [ ] Error handling implemented
- [ ] No security vulnerabilities (SQL injection, XSS, etc.)
- [ ] No performance anti-patterns (N+1 queries, etc.)
- [ ] Type hints added (Python) or types defined (TypeScript)
- [ ] Example usage provided in docstrings
- [ ] Maintenance notes updated if editing existing file
