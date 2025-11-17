# Task Breakdown: Docusaurus Integration

## Task 1: Create Search Page in Docusaurus
**Complexity**: Medium
**Dependencies**: None
**Affected Components**:
- View: New Docusaurus page `docs/src/pages/search.tsx`
- Controller: API calls to FastAPI backend (existing)
- Model: No changes (uses existing database)

**Steps**:
1. Create `docs/src/pages/search.tsx`
2. Copy Search component logic from `services/ui/src/App.js`
3. Add Docusaurus-specific styling
4. Test API connectivity

**Success Criteria**:
- [ ] Can perform semantic search
- [ ] Can perform keyword search
- [ ] Results display correctly
- [ ] Accessible at `/search`

---

## Task 2: Create Q&A Page in Docusaurus
**Complexity**: Medium
**Dependencies**: None
**Affected Components**:
- View: New Docusaurus page `docs/src/pages/qa.tsx`
- Controller: API calls to FastAPI backend (existing)
- Model: No changes (uses existing database + LLM)

**Steps**:
1. Create `docs/src/pages/qa.tsx`
2. Copy Q&A component logic from `services/ui/src/App.js`
3. Add Docusaurus-specific styling
4. Test LLM integration

**Success Criteria**:
- [ ] Can ask questions
- [ ] LLM generates answers
- [ ] Shows source documents
- [ ] Accessible at `/qa`

---

## Task 3: Create Stats Dashboard Component
**Complexity**: Simple
**Dependencies**: None
**Affected Components**:
- View: Reusable component `docs/src/components/Stats.tsx`
- Controller: API calls to FastAPI backend (existing)

**Steps**:
1. Create `docs/src/components/Stats.tsx`
2. Extract stats logic from `services/ui/src/App.js`
3. Make reusable across pages
4. Add to homepage and/or navbar

**Success Criteria**:
- [ ] Shows total files, processed, processing, size
- [ ] Updates dynamically
- [ ] Reusable component

---

## Task 4: Update Docusaurus Configuration
**Complexity**: Simple
**Dependencies**: Tasks 1-3 complete
**Affected Components**:
- Config: `docs/docusaurus.config.ts`
- Navbar: Add links to Search and Q&A

**Steps**:
1. Add navbar items for Search and Q&A
2. Configure any needed plugins
3. Set API URL environment variable
4. Test navigation

**Success Criteria**:
- [ ] Navbar links work
- [ ] Pages accessible from nav
- [ ] Branding consistent

---

## Task 5: Update Docker Configuration
**Complexity**: Simple
**Dependencies**: Tasks 1-4 complete
**Affected Components**:
- Infrastructure: `docker-compose.yml`
- Nginx config (if needed)

**Steps**:
1. Remove `ui` service from docker-compose.yml
2. Add Docusaurus build/serve if needed
3. Update port mapping (decide on 3000 vs 3001)
4. Test container startup

**Success Criteria**:
- [ ] Docusaurus container runs
- [ ] Standalone UI removed
- [ ] Port accessible
- [ ] All features work

---

## Task 6: Add Custom Styling
**Complexity**: Simple
**Dependencies**: Tasks 1-3 complete
**Affected Components**:
- View: `docs/src/css/custom.css`

**Steps**:
1. Port styles from `services/ui/src/App.css`
2. Adapt to Docusaurus theme
3. Ensure responsive design
4. Test dark mode compatibility

**Success Criteria**:
- [ ] Styling matches or improves original
- [ ] Responsive on mobile
- [ ] Works in light/dark mode

---

## Overall Dependencies

```mermaid
graph TD
    T1[Task 1: Search Page]
    T2[Task 2: Q&A Page]
    T3[Task 3: Stats Component]
    T4[Task 4: Docusaurus Config]
    T5[Task 5: Docker Config]
    T6[Task 6: Custom Styling]

    T1 --> T4
    T2 --> T4
    T3 --> T4
    T4 --> T5
    T1 --> T6
    T2 --> T6
    T3 --> T6
```

## Estimated Timeline
- **Tasks 1-3**: 30-45 minutes (parallel work possible)
- **Task 4**: 10 minutes
- **Task 5**: 15 minutes
- **Task 6**: 20 minutes
- **Testing**: 15 minutes
- **Total**: ~1.5-2 hours
