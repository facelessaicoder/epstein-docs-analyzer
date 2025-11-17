# MVC Architecture: Docusaurus Integration

## Overview
This integration moves presentation logic from a standalone React app into Docusaurus while preserving the existing MVC separation.

## Current Architecture

```
┌─────────────────────────────────────────────────────┐
│  Standalone React UI (Port 3000)                    │
│  ├── Search Component (View)                        │
│  ├── Q&A Component (View)                           │
│  └── Stats Dashboard (View)                         │
└─────────────────┬───────────────────────────────────┘
                  │ HTTP Requests
┌─────────────────┴───────────────────────────────────┐
│  FastAPI Backend (Port 8000) - Controller           │
│  ├── GET /stats                                     │
│  ├── POST /search/semantic                          │
│  ├── POST /search/keyword                           │
│  └── POST /qa                                       │
└─────────────────┬───────────────────────────────────┘
                  │ Database Queries
┌─────────────────┴───────────────────────────────────┐
│  PostgreSQL (Port 5432) - Model                     │
│  ├── files table                                    │
│  ├── extracted_content table                        │
│  ├── embeddings table                               │
│  └── pgvector indexes                               │
└─────────────────────────────────────────────────────┘
```

## New Architecture (After Integration)

```
┌─────────────────────────────────────────────────────┐
│  Docusaurus (Port 3001) - View Layer                │
│  ├── Documentation Pages                            │
│  ├── /search page (Custom React)                    │
│  ├── /qa page (Custom React)                        │
│  └── Stats Component                                │
└─────────────────┬───────────────────────────────────┘
                  │ HTTP Requests (unchanged)
┌─────────────────┴───────────────────────────────────┐
│  FastAPI Backend (Port 8000) - Controller           │
│  ├── GET /stats                                     │
│  ├── POST /search/semantic                          │
│  ├── POST /search/keyword                           │
│  └── POST /qa                                       │
└─────────────────┬───────────────────────────────────┘
                  │ Database Queries (unchanged)
┌─────────────────┴───────────────────────────────────┐
│  PostgreSQL (Port 5432) - Model                     │
│  ├── files table                                    │
│  ├── extracted_content table                        │
│  ├── embeddings table                               │
│  └── pgvector indexes                               │
└─────────────────────────────────────────────────────┘
```

## Layer-by-Layer Changes

### Model Layer (PostgreSQL)
**Changes**: ❌ None

The database schema remains completely unchanged:
- Tables: files, processing_stages, extracted_content, embeddings, etc.
- Vector indexes for semantic search
- Full-text search indexes
- All SQL queries remain the same

**Rationale**: The data model is independent of presentation layer

---

### Controller Layer (FastAPI Backend)
**Changes**: ❌ None (maybe CORS update)

API endpoints remain unchanged:
- `GET /stats` - Returns processing statistics
- `POST /search/semantic` - Vector similarity search
- `POST /search/keyword` - Full-text search
- `POST /qa` - LLM-based question answering

**Potential Change**:
```python
# May need to update CORS if Docusaurus is on different port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3001"],  # Updated from 3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Rationale**: Controller logic is presentation-agnostic

---

### View Layer (React UI → Docusaurus Pages)
**Changes**: ✅ Complete migration

#### Before (Standalone React App)
```
services/ui/
├── src/
│   ├── App.js          ← Main component with all logic
│   ├── App.css         ← Styling
│   └── index.js        ← Entry point
├── public/
│   └── index.html
└── Dockerfile
```

#### After (Docusaurus Integration)
```
docs/
├── src/
│   ├── pages/
│   │   ├── search.tsx     ← NEW: Search page
│   │   └── qa.tsx         ← NEW: Q&A page
│   ├── components/
│   │   └── Stats.tsx      ← NEW: Reusable stats component
│   └── css/
│       └── custom.css     ← Updated with app styles
├── docusaurus.config.ts   ← Updated navbar
└── sidebars.ts
```

**View Components to Migrate**:

1. **Search Component**
   - Form handling (semantic vs keyword)
   - Results display
   - Loading states

2. **Q&A Component**
   - Question input
   - Answer display with sources
   - Thinking/loading state

3. **Stats Dashboard**
   - File counts
   - Processing status
   - Size formatting

**Key Differences**:
- Must use Docusaurus theming system
- Use TypeScript instead of JavaScript
- Integrate with Docusaurus navigation
- Support light/dark mode themes

---

## Data Flow Comparison

### Before: Standalone UI
```mermaid
sequenceDiagram
    participant U as User
    participant R as React App<br/>(Port 3000)
    participant A as API<br/>(Port 8000)
    participant D as Database

    U->>R: Search "flight logs"
    R->>A: POST /search/semantic
    A->>D: Vector similarity query
    D->>A: Results with embeddings
    A->>R: JSON response
    R->>U: Display results
```

### After: Docusaurus Integration
```mermaid
sequenceDiagram
    participant U as User
    participant DOC as Docusaurus<br/>(Port 3001)
    participant A as API<br/>(Port 8000)
    participant D as Database

    U->>DOC: Navigate to /search
    U->>DOC: Search "flight logs"
    DOC->>A: POST /search/semantic
    A->>D: Vector similarity query
    D->>A: Results with embeddings
    A->>DOC: JSON response
    DOC->>U: Display results
```

**Key Point**: Only the View layer changes - API and Database interactions remain identical!

---

## Benefits of This Architecture

1. **Separation of Concerns Maintained**
   - Model: Database schema unchanged
   - Controller: API endpoints unchanged
   - View: Consolidated into single interface

2. **Easier Maintenance**
   - One codebase for UI instead of two
   - Unified navigation and theming
   - Documentation co-located with application

3. **Better User Experience**
   - No confusion about which port to use
   - Seamless navigation between docs and features
   - Consistent branding

4. **Scalability**
   - Easy to add new features as Docusaurus pages
   - Can still use external API clients (Postman, curl, etc.)
   - API remains stateless and UI-agnostic
