# Code Snippets - Project Setup & Customization

This document contains before/after code comparisons for all significant changes in this session.

---

## File: `docusaurus/docusaurus.config.ts`

### Adding Mermaid Support

**Before:**
```typescript
import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const config: Config = {
  title: 'Epstein Document Analyzer',
  tagline: 'Intelligent Document Search & Analysis',

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
        },
        blog: {
          showReadingTime: true,
          // ... blog config
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  themeConfig: {
    // ... existing config
  } satisfies Preset.ThemeConfig,
};

export default config;
```

**After:**
```typescript
import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const config: Config = {
  title: 'Epstein Document Analyzer',
  tagline: 'AI-Powered Local Document Search & Analysis',

  // Enable Mermaid diagram support
  markdown: {
    mermaid: true,
  },
  themes: ['@docusaurus/theme-mermaid'],

  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
        },
        blog: false,  // Disabled - not needed for analysis tool
        theme: {
          customCss: './src/css/custom.css',
        },
      } satisfies Preset.Options,
    ],
  ],

  themeConfig: {
    // Mermaid theme configuration
    mermaid: {
      theme: {
        light: 'base',
        dark: 'dark',
      },
      options: {
        themeVariables: {
          primaryColor: '#3399ff',
          primaryTextColor: '#fff',
          primaryBorderColor: '#0066cc',
          lineColor: '#3399ff',
          secondaryColor: '#66b3ff',
          tertiaryColor: '#99ccff',
          fontFamily: 'Inter, system-ui, sans-serif',
        },
      },
    },
    // ... rest of theme config
  } satisfies Preset.ThemeConfig,
};

export default config;
```

**Changes:**
- Added `markdown.mermaid: true` to enable Mermaid parsing
- Added `@docusaurus/theme-mermaid` to themes array
- Disabled blog preset (not needed)
- Added custom Mermaid theme configuration matching site colors
- Updated tagline for clarity

---

## File: `docusaurus/package.json`

### Adding Mermaid Dependency

**Before:**
```json
{
  "name": "docs",
  "version": "0.0.0",
  "private": true,
  "scripts": {
    "docusaurus": "docusaurus",
    "start": "docusaurus start",
    "build": "docusaurus build",
    "serve": "docusaurus serve"
  },
  "dependencies": {
    "@docusaurus/core": "3.9.2",
    "@docusaurus/preset-classic": "3.9.2",
    "@mdx-js/react": "^3.0.0",
    "axios": "^1.6.0",
    "clsx": "^2.0.0",
    "prism-react-renderer": "^2.3.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  }
}
```

**After:**
```json
{
  "name": "docs",
  "version": "0.0.0",
  "private": true,
  "scripts": {
    "docusaurus": "docusaurus",
    "start": "docusaurus start",
    "build": "docusaurus build",
    "serve": "docusaurus serve",
    "clear": "docusaurus clear"
  },
  "dependencies": {
    "@docusaurus/core": "3.9.2",
    "@docusaurus/preset-classic": "3.9.2",
    "@docusaurus/theme-mermaid": "3.9.2",
    "@mdx-js/react": "^3.0.0",
    "axios": "^1.6.0",
    "clsx": "^2.0.0",
    "prism-react-renderer": "^2.3.0",
    "react": "^19.0.0",
    "react-dom": "^19.0.0"
  }
}
```

**Changes:**
- Added `@docusaurus/theme-mermaid": "3.9.2"` for diagram support

**Installation Command:**
```bash
cd docusaurus
npm install @docusaurus/theme-mermaid@3.9.2
```

---

## File: `docusaurus/src/css/custom.css`

### Custom App Styling

**Before:**
```css
/**
 * Default Docusaurus CSS variables
 */

:root {
  --ifm-color-primary: #2e8555;
  --ifm-color-primary-dark: #29784c;
  --ifm-color-primary-darker: #277148;
  --ifm-color-primary-darkest: #205d3b;
  --ifm-color-primary-light: #33925d;
  --ifm-color-primary-lighter: #359962;
  --ifm-color-primary-lightest: #3cad6e;
  --ifm-code-font-size: 95%;
  --docusaurus-highlighted-code-line-bg: rgba(0, 0, 0, 0.1);
}

[data-theme='dark'] {
  --ifm-color-primary: #25c2a0;
  --ifm-color-primary-dark: #21af90;
  --ifm-color-primary-darker: #1fa588;
  --ifm-color-primary-darkest: #1a8870;
  --ifm-color-primary-light: #29d5b0;
  --ifm-color-primary-lighter: #32d8b4;
  --ifm-color-primary-lightest: #4fddbf;
  --docusaurus-highlighted-code-line-bg: rgba(0, 0, 0, 0.3);
}
```

**After:**
```css
/**
 * Custom App Theme - Epstein Document Analyzer
 * Professional blue color scheme optimized for document analysis
 */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  /* Primary brand colors */
  --ifm-color-primary: #0066cc;
  --ifm-color-primary-dark: #0052a3;
  --ifm-color-primary-darker: #004a99;
  --ifm-color-primary-darkest: #003d7a;
  --ifm-color-primary-light: #1a75d1;
  --ifm-color-primary-lighter: #3384d6;
  --ifm-color-primary-lightest: #66a3e0;

  /* Custom app variables */
  --doc-analyzer-bg: #f5f7fa;
  --doc-analyzer-card-bg: #ffffff;
  --doc-analyzer-border: #e1e4e8;
  --doc-analyzer-text: #24292e;
  --doc-analyzer-text-secondary: #586069;
  --doc-analyzer-accent: #0066cc;
  --doc-analyzer-success: #28a745;
  --doc-analyzer-warning: #ffc107;
  --doc-analyzer-error: #dc3545;

  /* Typography */
  --ifm-font-family-base: 'Inter', system-ui, -apple-system, sans-serif;
  --ifm-code-font-size: 95%;
  --ifm-heading-font-weight: 600;

  /* Spacing */
  --ifm-spacing-horizontal: 1.5rem;
  --ifm-navbar-height: 4rem;

  /* Code highlighting */
  --docusaurus-highlighted-code-line-bg: rgba(0, 102, 204, 0.1);
}

[data-theme='dark'] {
  /* Dark mode colors */
  --ifm-color-primary: #3399ff;
  --ifm-color-primary-dark: #1a8aff;
  --ifm-color-primary-darker: #0080ff;
  --ifm-color-primary-darkest: #0066cc;
  --ifm-color-primary-light: #4da6ff;
  --ifm-color-primary-lighter: #66b3ff;
  --ifm-color-primary-lightest: #99ccff;

  /* Dark mode app variables */
  --doc-analyzer-bg: #0d1117;
  --doc-analyzer-card-bg: #161b22;
  --doc-analyzer-border: #30363d;
  --doc-analyzer-text: #c9d1d9;
  --doc-analyzer-text-secondary: #8b949e;
  --doc-analyzer-accent: #3399ff;

  --docusaurus-highlighted-code-line-bg: rgba(51, 153, 255, 0.2);
}

/* ===================================
   Search Page Styles
   =================================== */

.search-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.search-form {
  margin-bottom: 2rem;
}

.search-type-selector {
  display: flex;
  gap: 1.5rem;
  margin-bottom: 1rem;
}

.search-type-selector label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
  font-weight: 500;
  color: var(--doc-analyzer-text);
}

.search-type-selector input[type="radio"] {
  cursor: pointer;
}

.search-input-group {
  display: flex;
  gap: 1rem;
}

.search-input {
  flex: 1;
  padding: 0.75rem 1rem;
  border: 2px solid var(--doc-analyzer-border);
  border-radius: 8px;
  font-size: 1rem;
  background: var(--doc-analyzer-card-bg);
  color: var(--doc-analyzer-text);
  transition: border-color 0.2s;
}

.search-input:focus {
  outline: none;
  border-color: var(--doc-analyzer-accent);
  box-shadow: 0 0 0 3px rgba(0, 102, 204, 0.1);
}

/* Result cards */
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
  border-color: var(--doc-analyzer-accent);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
}

.result-filename {
  font-weight: 600;
  color: var(--doc-analyzer-text);
  font-size: 1.1rem;
}

.result-type {
  display: inline-block;
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 500;
}

.result-score {
  color: var(--doc-analyzer-accent);
  font-weight: 600;
}

.result-snippet {
  color: var(--doc-analyzer-text-secondary);
  line-height: 1.6;
  margin-bottom: 0.75rem;
}

.result-path {
  font-size: 0.875rem;
}

.result-path code {
  color: var(--doc-analyzer-text-secondary);
}

/* Loading spinner */
.loading-spinner {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 3rem;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid var(--doc-analyzer-border);
  border-top-color: var(--doc-analyzer-accent);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* ===================================
   Q&A Page Styles
   =================================== */

.qa-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.qa-form {
  margin-bottom: 2rem;
}

.qa-input {
  width: 100%;
  padding: 1rem;
  border: 2px solid var(--doc-analyzer-border);
  border-radius: 8px;
  font-size: 1rem;
  font-family: var(--ifm-font-family-base);
  background: var(--doc-analyzer-card-bg);
  color: var(--doc-analyzer-text);
  margin-bottom: 1rem;
  resize: vertical;
  transition: border-color 0.2s;
}

.qa-input:focus {
  outline: none;
  border-color: var(--doc-analyzer-accent);
  box-shadow: 0 0 0 3px rgba(0, 102, 204, 0.1);
}

.qa-answer {
  background: var(--doc-analyzer-card-bg);
  border: 1px solid var(--doc-analyzer-border);
  border-radius: 8px;
}

.answer-section h3 {
  color: var(--doc-analyzer-accent);
  margin-bottom: 1rem;
}

.answer-text {
  line-height: 1.7;
  color: var(--doc-analyzer-text);
  margin-bottom: 1rem;
}

.answer-meta {
  color: var(--doc-analyzer-text-secondary);
  font-size: 0.875rem;
}

.sources-list {
  list-style: none;
  padding: 0;
}

.sources-list li {
  padding: 0.75rem;
  background: var(--doc-analyzer-bg);
  border-radius: 6px;
  margin-bottom: 0.5rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.source-relevance {
  margin-left: 1rem;
}

/* ===================================
   Navbar Customization
   =================================== */

.navbar {
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
}

.navbar__title {
  font-weight: 700;
}

/* ===================================
   Footer Customization
   =================================== */

.footer {
  background: var(--doc-analyzer-card-bg);
  border-top: 1px solid var(--doc-analyzer-border);
}

.footer__copyright {
  font-weight: 500;
}

/* ===================================
   Responsive Design
   =================================== */

@media (max-width: 768px) {
  .search-input-group {
    flex-direction: column;
  }

  .result-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }

  .search-page,
  .qa-page {
    padding: 1rem;
  }
}
```

**Changes:**
- Complete custom color scheme (blue theme)
- Custom CSS variables for consistency
- Search page styling with cards and hover effects
- Q&A page styling
- Loading animations
- Responsive design
- Dark mode optimized
- Custom typography with Inter font

---

## File: `docusaurus/src/pages/search.tsx`

### Enhanced Search Page Styling

**Before:**
```tsx
<div className="container margin-vert--lg">
  <h1>Document Search</h1>
  <p className="margin-bottom--lg">
    Search through {searchType === 'semantic' ? 'AI-powered semantic' : 'keyword-based'} search
  </p>
  {/* ... rest of component */}
</div>
```

**After:**
```tsx
<div className="search-page">
  <h1>Document Search</h1>
  <p className="margin-bottom--lg">
    Search through {searchType === 'semantic' ? 'AI-powered semantic' : 'keyword-based'} search
  </p>
  {/* ... rest of component with custom classes */}
</div>
```

**Changes:**
- Changed container class to `search-page` for custom styling
- Other elements use custom CSS classes defined in custom.css

---

## File: `docusaurus/src/pages/qa.tsx`

### Enhanced Q&A Page Styling

**Before:**
```tsx
<div className="container margin-vert--lg">
  <h1>Document Q&A</h1>
  {/* ... rest of component */}
</div>
```

**After:**
```tsx
<div className="qa-page">
  <h1>Document Q&A</h1>
  {/* ... rest of component with custom classes */}
</div>
```

**Changes:**
- Changed container class to `qa-page` for custom styling

---

## File: `docusaurus/docusaurus.config.ts` (Navbar)

### Simplified Navigation

**Before:**
```typescript
navbar: {
  title: 'Epstein Doc Analyzer',
  items: [
    {
      type: 'docSidebar',
      sidebarId: 'tutorialSidebar',
      position: 'left',
      label: 'Docs',
    },
    {to: '/search', label: 'Search', position: 'left'},
    {to: '/qa', label: 'Q&A', position: 'left'},
    {to: '/blog', label: 'Blog', position: 'left'},
  ],
}
```

**After:**
```typescript
navbar: {
  title: 'Epstein Doc Analyzer',
  logo: {
    alt: 'Document Analyzer',
    src: 'img/logo.svg',
  },
  items: [
    {
      type: 'docSidebar',
      sidebarId: 'tutorialSidebar',
      position: 'left',
      label: 'Documentation',
    },
    {to: '/search', label: 'Search Documents', position: 'left'},
    {to: '/qa', label: 'Ask Questions', position: 'left'},
  ],
  hideOnScroll: true,
}
```

**Changes:**
- Removed blog link
- Updated labels to be more descriptive
- Added `hideOnScroll` for better reading experience
- Logo configured (logo.svg needs to be added)

---

## File: `docusaurus/docusaurus.config.ts` (Footer)

### Custom Footer

**Before:**
```typescript
footer: {
  style: 'dark',
  links: [
    // ... default Docusaurus links
  ],
  copyright: `Free & Local Document Analysis | Powered by Ollama`,
}
```

**After:**
```typescript
footer: {
  style: 'dark',
  links: [
    {
      title: 'Documentation',
      items: [
        {
          label: 'Getting Started',
          to: '/docs/intro',
        },
        {
          label: 'API Reference',
          href: 'http://localhost:8000/docs',
        },
      ],
    },
    {
      title: 'Tools',
      items: [
        {
          label: 'Search Documents',
          to: '/search',
        },
        {
          label: 'Ask Questions',
          to: '/qa',
        },
      ],
    },
    {
      title: 'About',
      items: [
        {
          label: 'Architecture',
          to: '/docs/architecture',
        },
        {
          label: 'Privacy',
          to: '/docs/privacy',
        },
      ],
    },
  ],
  copyright: `100% Free & Local Document Analysis | Powered by Ollama | Built with Docusaurus`,
}
```

**Changes:**
- Removed default Docusaurus/Facebook links
- Added project-specific links
- Organized into logical sections
- Updated copyright message

---

## Installation & Build Commands

### Install Mermaid Support
```bash
cd docusaurus
npm install @docusaurus/theme-mermaid@3.9.2
```

### Build and Test
```bash
# Development server
npm start

# Production build
npm run build

# Serve production build
npm run serve
```

### Docker Build
```bash
# Build Docker image
docker-compose build docs

# Start services
docker-compose up -d docs
```

---

## Testing Checklist

After applying these changes, verify:

- [ ] `npm start` runs without errors
- [ ] Site loads at http://localhost:3000
- [ ] Custom blue theme is applied
- [ ] Dark mode works correctly
- [ ] Search page has custom styling
- [ ] Q&A page has custom styling
- [ ] Mermaid diagrams render (add test diagram to verify)
- [ ] Navbar shows only: Documentation, Search Documents, Ask Questions
- [ ] Footer shows custom links
- [ ] Responsive design works on mobile
- [ ] Docker build succeeds
