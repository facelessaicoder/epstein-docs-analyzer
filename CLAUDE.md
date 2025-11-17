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
