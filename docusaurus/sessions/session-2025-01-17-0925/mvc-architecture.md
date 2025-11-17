# MVC Architecture Analysis - Project Setup & Customization

## Overview

This session focuses on the **View** layer (Docusaurus UI) and **Model** layer (file system organization, configuration). No **Controller** logic changes are required except for configuration updates.

---

## Model Layer Changes

### File System Organization

**Current State:**
```
epstein-doc-analyzer/
├── sidebars/                    # ❌ Wrong location
│   └── session-2025-01-17-0030/
├── docs/                        # ✅ Renamed to docusaurus
├── services/
├── data/
└── [config files]
```

**Target State:**
```
epstein-doc-analyzer/
├── docusaurus/                  # ✅ Clean, organized
│   ├── docs/
│   │   └── sidebars/           # ✅ Moved here
│   │       └── session-*/
│   ├── sessions/               # ✅ Session documentation
│   │   └── session-*/
│   ├── src/
│   ├── blog/
│   └── [docusaurus config]
├── services/
├── data/
└── [minimal root config]
```

**Changes:**
1. Move `sidebars/` → `docusaurus/docs/sidebars/`
2. Keep session docs in `docusaurus/sessions/`
3. Remove clutter from root

**Rationale:**
- Separation of concerns: Docusaurus-specific content stays in docusaurus/
- Cleaner root directory for project overview
- Easier to navigate and maintain

---

### Configuration Models

#### Package Dependencies

**Before:**
```json
{
  "dependencies": {
    "@docusaurus/core": "3.9.2",
    "@docusaurus/preset-classic": "3.9.2"
  }
}
```

**After:**
```json
{
  "dependencies": {
    "@docusaurus/core": "3.9.2",
    "@docusaurus/preset-classic": "3.9.2",
    "@docusaurus/theme-mermaid": "3.9.2"
  },
  "devDependencies": {
    // ... existing
  }
}
```

**Changes:**
- Add `@docusaurus/theme-mermaid` for diagram support

---

#### Theme Configuration Model

**Before:**
```typescript
themeConfig: {
  navbar: {
    items: [
      {type: 'docSidebar', label: 'Docs'},
      {to: '/search', label: 'Search'},
      {to: '/qa', label: 'Q&A'},
      {to: '/blog', label: 'Blog'}  // ❌ Not needed
    ]
  }
}
```

**After:**
```typescript
themeConfig: {
  navbar: {
    title: 'Epstein Doc Analyzer',
    items: [
      {type: 'docSidebar', label: 'Documentation'},
      {to: '/search', label: 'Search Documents'},
      {to: '/qa', label: 'Ask Questions'}
      // Blog removed - not relevant for this app
    ]
  },
  colorMode: {
    defaultMode: 'dark',
    respectPrefersColorScheme: true
  }
}
```

**Changes:**
- Remove blog link (not needed for analysis tool)
- Update labels to be more descriptive
- Set dark mode as default (better for data analysis)

---

## View Layer Changes

### Custom CSS Variables

**File:** `docusaurus/src/css/custom.css`

**Before (Default Docusaurus):**
```css
:root {
  --ifm-color-primary: #2e8555;
  --ifm-color-primary-dark: #29784c;
  /* ... more default colors */
}
```

**After (Custom App Theme):**
```css
:root {
  --ifm-color-primary: #0066cc;
  --ifm-color-primary-dark: #0052a3;
  --ifm-color-primary-darker: #004a99;
  --ifm-color-primary-darkest: #003d7a;
  --ifm-color-primary-light: #1a75d1;
  --ifm-color-primary-lighter: #3384d6;
  --ifm-color-primary-lightest: #66a3e0;

  /* Custom variables for document analyzer */
  --doc-analyzer-bg: #f5f7fa;
  --doc-analyzer-card-bg: #ffffff;
  --doc-analyzer-border: #e1e4e8;
  --doc-analyzer-text: #24292e;
  --doc-analyzer-accent: #0066cc;
}

[data-theme='dark'] {
  --ifm-color-primary: #3399ff;
  --doc-analyzer-bg: #0d1117;
  --doc-analyzer-card-bg: #161b22;
  --doc-analyzer-border: #30363d;
  --doc-analyzer-text: #c9d1d9;
  --doc-analyzer-accent: #3399ff;
}

/* Custom app-specific styles */
.search-page,
.qa-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.result-card {
  background: var(--doc-analyzer-card-bg);
  border: 1px solid var(--doc-analyzer-border);
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 1rem;
  transition: all 0.2s ease;
}

.result-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}
```

**Changes:**
- Custom color palette focused on blues (professional, trustworthy)
- Dark mode optimized for long reading sessions
- Card-based design for search results
- Hover effects for better UX

---

### Search Page View

**File:** `docusaurus/src/pages/search.tsx`

**Current State:**
- Basic form with minimal styling
- Results displayed in simple divs
- No loading animations
- No empty state handling

**Enhanced View:**
```tsx
// Add loading spinner component
const LoadingSpinner = () => (
  <div className="loading-spinner">
    <div className="spinner"></div>
    <p>Searching documents...</p>
  </div>
);

// Add empty state component
const EmptyState = ({searchQuery}: {searchQuery: string}) => (
  <div className="empty-state">
    <svg>...</svg>
    <h3>No results found</h3>
    <p>Try adjusting your search query: "{searchQuery}"</p>
  </div>
);

// Enhanced result card
const ResultCard = ({result}: {result: SearchResult}) => (
  <div className="result-card">
    <div className="result-header">
      <div className="result-title">
        <FileIcon type={result.file_type} />
        <span>{result.file_name}</span>
      </div>
      <div className="result-meta">
        <span className="badge">{result.file_type}</span>
        <span className="score">{(result.relevance_score * 100).toFixed(1)}%</span>
      </div>
    </div>
    <div className="result-snippet">{highlightMatches(result.content_snippet)}</div>
    <div className="result-path"><code>{result.file_path}</code></div>
  </div>
);
```

**Changes:**
- Add loading states with animations
- Add empty state for no results
- Enhance result cards with icons
- Add syntax highlighting for matches
- Improve visual hierarchy

---

### Mermaid Diagram View

**Integration Point:** All markdown documentation files

**Before:**
No Mermaid support - diagrams must be images

**After:**
```markdown
## System Architecture

\```mermaid
graph TB
    Client[Web UI]
    API[FastAPI Backend]
    DB[(PostgreSQL)]

    Client -->|HTTP| API
    API -->|Query| DB

    style Client fill:#3399ff,stroke:#0066cc
    style API fill:#66b3ff,stroke:#3399ff
    style DB fill:#99ccff,stroke:#66b3ff
\```
```

**Rendered Output:**
- Interactive diagrams
- Custom theme colors matching site
- Zoom/pan capabilities
- Export to SVG/PNG

---

## Controller Layer Changes

### Docusaurus Configuration

**File:** `docusaurus/docusaurus.config.ts`

**Before:**
```typescript
const config: Config = {
  title: 'Epstein Document Analyzer',
  presets: [
    ['classic', {
      docs: {...},
      blog: {...},  // ❌ Not needed
      theme: {...}
    }]
  ]
};
```

**After:**
```typescript
import type {Config} from '@docusaurus/types';

const config: Config = {
  title: 'Epstein Document Analyzer',
  tagline: 'AI-Powered Local Document Search & Analysis',

  // Mermaid support
  markdown: {
    mermaid: true,
  },
  themes: ['@docusaurus/theme-mermaid'],

  presets: [
    ['classic', {
      docs: {
        sidebarPath: './sidebars.ts',
      },
      blog: false,  // ✅ Disabled - not needed
      theme: {
        customCss: './src/css/custom.css',
      },
    }],
  ],

  themeConfig: {
    mermaid: {
      theme: {
        light: 'base',
        dark: 'dark'
      },
      options: {
        themeVariables: {
          primaryColor: '#3399ff',
          primaryTextColor: '#fff',
          primaryBorderColor: '#0066cc',
          lineColor: '#3399ff',
          secondaryColor: '#66b3ff',
          tertiaryColor: '#99ccff',
        }
      }
    },
    // ... rest of theme config
  },
};

export default config;
```

**Changes:**
- Enable Mermaid plugin
- Configure custom Mermaid theme
- Disable blog functionality
- Update metadata

---

### Build Configuration

**File:** `docker-compose.yml`

**Before:**
```yaml
docs:
  build:
    context: ./docusaurus
    dockerfile: Dockerfile.prod
```

**After:**
```yaml
docs:
  build:
    context: ./docusaurus
    dockerfile: Dockerfile.prod
  # No changes needed - path already updated in previous session
```

**No controller changes needed** - previous session already updated Docker config.

---

## Data Flow

### User Search Interaction

```
User Input → Search Component → API Call → Results Display
    ↓
[Search Query]
    ↓
[Validation]
    ↓
[API Request: POST /search/semantic]
    ↓
[Loading State: Show spinner]
    ↓
[Response Received]
    ↓
[Results Rendered: Cards with highlighting]
```

### Mermaid Rendering

```
Markdown File → Docusaurus Parser → Mermaid Plugin → SVG Render
    ↓
[Code block with mermaid tag]
    ↓
[Mermaid.js library]
    ↓
[Apply custom theme]
    ↓
[Render interactive SVG]
    ↓
[Inject into DOM]
```

---

## Security Considerations

### View Layer
- **XSS Protection:** All user input sanitized before display
- **CSRF:** API calls include proper headers
- **Content Security Policy:** Configure CSP headers for production

### Model Layer
- **File System:** Session docs are read-only after creation
- **Configuration:** Sensitive config in .env, not committed to git

---

## Performance Optimizations

### View Layer
1. **Code Splitting:** Docusaurus automatically splits routes
2. **Lazy Loading:** Search results load incrementally
3. **CSS Minification:** Production build minifies all CSS
4. **Image Optimization:** Use WebP for custom images

### Model Layer
1. **Mermaid Caching:** Rendered diagrams cached by browser
2. **Static Generation:** Most pages pre-rendered at build time

---

## Testing Strategy

### View Layer Tests
- Visual regression testing for custom styles
- Cross-browser testing (Chrome, Firefox, Safari)
- Mobile responsiveness testing
- Dark/light mode switching

### Model Layer Tests
- Verify file moves completed successfully
- Verify all config paths updated
- Verify npm dependencies installed

### Integration Tests
- Mermaid diagrams render correctly
- Search page connects to API
- Q&A page connects to API
- All documentation links work

---

## Rollback Plan

If issues arise:

1. **Revert file moves:**
   ```bash
   mv docusaurus/docs/sidebars ./sidebars
   ```

2. **Revert package.json:**
   ```bash
   npm uninstall @docusaurus/theme-mermaid
   ```

3. **Revert config:**
   ```bash
   git checkout docusaurus/docusaurus.config.ts
   ```

4. **Revert CSS:**
   ```bash
   git checkout docusaurus/src/css/custom.css
   ```
