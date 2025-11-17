# Code Snippets: Docusaurus Integration

## 1. Search Page Component

### File: `docs/src/pages/search.tsx`

**New File** (migrated from `services/ui/src/App.js`)

```typescript
import React, { useState } from 'react';
import Layout from '@theme/Layout';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export default function SearchPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchType, setSearchType] = useState<'semantic' | 'keyword'>('semantic');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [isSearching, setIsSearching] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;

    setIsSearching(true);
    setSearchResults([]);

    try {
      const endpoint = searchType === 'semantic' ? '/search/semantic' : '/search/keyword';
      const response = await axios.post(`${API_URL}${endpoint}`, {
        query: searchQuery,
        limit: 20
      });
      setSearchResults(response.data);
    } catch (error) {
      console.error('Error searching:', error);
      alert('Search failed. Make sure the API is running.');
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <Layout title="Search Documents" description="Search through Epstein documents">
      <div className="container margin-vert--lg">
        <h1>Document Search</h1>

        <form onSubmit={handleSearch} className="search-form">
          <div className="search-type-selector">
            <label>
              <input
                type="radio"
                value="semantic"
                checked={searchType === 'semantic'}
                onChange={(e) => setSearchType(e.target.value as 'semantic')}
              />
              Semantic Search (AI-powered)
            </label>
            <label>
              <input
                type="radio"
                value="keyword"
                checked={searchType === 'keyword'}
                onChange={(e) => setSearchType(e.target.value as 'keyword')}
              />
              Keyword Search
            </label>
          </div>

          <div className="search-input-group">
            <input
              type="text"
              placeholder="Search documents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="search-input"
            />
            <button type="submit" disabled={isSearching}>
              {isSearching ? 'Searching...' : 'Search'}
            </button>
          </div>
        </form>

        <div className="results">
          {searchResults.length > 0 && (
            <div className="results-header">
              Found {searchResults.length} result{searchResults.length !== 1 ? 's' : ''}
            </div>
          )}

          {searchResults.map((result, index) => (
            <div key={index} className="result-card">
              <div className="result-header">
                <span className="result-filename">{result.file_name}</span>
                <span className="result-type">{result.file_type}</span>
                <span className="result-score">
                  {(result.relevance_score * 100).toFixed(1)}% match
                </span>
              </div>
              <div className="result-snippet">{result.content_snippet}</div>
              <div className="result-path">{result.file_path}</div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  );
}
```

**Changes from Original**:
- ✅ Added TypeScript types
- ✅ Wrapped in Docusaurus `<Layout>` component
- ✅ Uses Docusaurus container classes
- ✅ Preserved all search functionality
- ✅ Maintained API compatibility

---

## 2. Q&A Page Component

### File: `docs/src/pages/qa.tsx`

**New File** (migrated from `services/ui/src/App.js`)

```typescript
import React, { useState } from 'react';
import Layout from '@theme/Layout';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export default function QAPage() {
  const [qaQuestion, setQaQuestion] = useState('');
  const [qaAnswer, setQaAnswer] = useState<any>(null);
  const [isAsking, setIsAsking] = useState(false);

  const handleQA = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!qaQuestion.trim()) return;

    setIsAsking(true);
    setQaAnswer(null);

    try {
      const response = await axios.post(`${API_URL}/qa`, {
        question: qaQuestion,
        context_limit: 10
      });
      setQaAnswer(response.data);
    } catch (error) {
      console.error('Error asking question:', error);
      alert('Q&A failed. Make sure the API and LLM are running.');
    } finally {
      setIsAsking(false);
    }
  };

  return (
    <Layout title="Ask Questions" description="Ask questions about the documents">
      <div className="container margin-vert--lg">
        <h1>Document Q&A</h1>
        <p>Ask questions and get AI-powered answers based on the document collection.</p>

        <form onSubmit={handleQA} className="qa-form">
          <textarea
            placeholder="Ask a question about the documents..."
            value={qaQuestion}
            onChange={(e) => setQaQuestion(e.target.value)}
            rows={3}
            className="qa-input"
          />
          <button type="submit" disabled={isAsking}>
            {isAsking ? 'Thinking...' : 'Ask Question'}
          </button>
        </form>

        {qaAnswer && (
          <div className="qa-answer">
            <div className="answer-section">
              <h3>Answer:</h3>
              <div className="answer-text">{qaAnswer.answer}</div>
              <div className="answer-meta">
                Response time: {qaAnswer.execution_time_ms.toFixed(0)}ms
              </div>
            </div>

            {qaAnswer.sources && qaAnswer.sources.length > 0 && (
              <div className="sources-section">
                <h3>Sources:</h3>
                <ul className="sources-list">
                  {qaAnswer.sources.map((source: any, index: number) => (
                    <li key={index}>
                      {source.file_name}
                      <span className="source-relevance">
                        ({(source.relevance * 100).toFixed(1)}% relevant)
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </Layout>
  );
}
```

**Changes from Original**:
- ✅ Added TypeScript types
- ✅ Wrapped in Docusaurus `<Layout>` component
- ✅ Added descriptive subtitle
- ✅ Preserved all Q&A functionality

---

## 3. Stats Component

### File: `docs/src/components/Stats.tsx`

**New File** (extracted from `services/ui/src/App.js`)

```typescript
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

interface StatsData {
  total_files: number;
  completed_files: number;
  processing_files: number;
  failed_files: number;
  total_size_bytes: number;
  unique_file_types: number;
}

export default function Stats() {
  const [stats, setStats] = useState<StatsData | null>(null);

  useEffect(() => {
    loadStats();
    const interval = setInterval(loadStats, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  const loadStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Error loading stats:', error);
    }
  };

  const formatBytes = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  if (!stats) return <div>Loading stats...</div>;

  return (
    <div className="stats-dashboard">
      <div className="stat-card">
        <div className="stat-value">{stats.total_files.toLocaleString()}</div>
        <div className="stat-label">Total Files</div>
      </div>
      <div className="stat-card">
        <div className="stat-value">{stats.completed_files.toLocaleString()}</div>
        <div className="stat-label">Processed</div>
      </div>
      <div className="stat-card">
        <div className="stat-value">{stats.processing_files.toLocaleString()}</div>
        <div className="stat-label">Processing</div>
      </div>
      <div className="stat-card">
        <div className="stat-value">{formatBytes(stats.total_size_bytes)}</div>
        <div className="stat-label">Total Size</div>
      </div>
    </div>
  );
}
```

**Changes from Original**:
- ✅ Extracted into reusable component
- ✅ Added TypeScript interface for stats data
- ✅ Auto-refreshes every 30 seconds
- ✅ Can be used on any page

---

## 4. Docusaurus Configuration Updates

### File: `docs/docusaurus.config.ts`

**Before**:
```typescript
const config: Config = {
  // ... existing config
  themeConfig: {
    navbar: {
      title: 'Epstein Doc Analyzer',
      items: [
        {
          type: 'docSidebar',
          sidebarId: 'tutorialSidebar',
          position: 'left',
          label: 'Tutorial',
        },
        {to: '/blog', label: 'Blog', position: 'left'},
      ],
    },
  },
};
```

**After**:
```typescript
const config: Config = {
  // ... existing config
  themeConfig: {
    navbar: {
      title: 'Epstein Doc Analyzer',
      items: [
        {
          type: 'docSidebar',
          sidebarId: 'tutorialSidebar',
          position: 'left',
          label: 'Docs',
        },
        {to: '/search', label: 'Search', position: 'left'},      // NEW
        {to: '/qa', label: 'Q&A', position: 'left'},            // NEW
        {to: '/blog', label: 'Blog', position: 'left'},
      ],
    },
  },
  // Add environment variable passthrough
  customFields: {
    API_URL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  },
};
```

**Changes**:
- ✅ Added "Search" link to navbar
- ✅ Added "Q&A" link to navbar
- ✅ Set up API URL as custom field

---

## 5. Custom Styling

### File: `docs/src/css/custom.css`

**Additions** (appended to existing file):

```css
/* Search & Q/A Page Styles */
.search-form, .qa-form {
  margin: 2rem 0;
}

.search-type-selector {
  margin-bottom: 1rem;
  display: flex;
  gap: 2rem;
}

.search-type-selector label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
}

.search-input-group {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.search-input, .qa-input {
  flex: 1;
  padding: 0.75rem;
  border: 2px solid var(--ifm-color-emphasis-300);
  border-radius: var(--ifm-button-border-radius);
  font-size: 1rem;
}

.search-input:focus, .qa-input:focus {
  outline: none;
  border-color: var(--ifm-color-primary);
}

.search-form button, .qa-form button {
  padding: 0.75rem 2rem;
  background: var(--ifm-color-primary);
  color: white;
  border: none;
  border-radius: var(--ifm-button-border-radius);
  cursor: pointer;
  font-weight: 600;
}

.search-form button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Results */
.results {
  margin-top: 2rem;
}

.results-header {
  font-size: 0.9rem;
  color: var(--ifm-color-emphasis-600);
  margin-bottom: 1rem;
}

.result-card {
  border: 1px solid var(--ifm-color-emphasis-200);
  border-radius: var(--ifm-card-border-radius);
  padding: 1.5rem;
  margin-bottom: 1rem;
}

.result-header {
  display: flex;
  gap: 1rem;
  align-items: center;
  margin-bottom: 0.75rem;
}

.result-filename {
  font-weight: 600;
  flex: 1;
}

.result-type {
  background: var(--ifm-color-emphasis-200);
  padding: 0.25rem 0.75rem;
  border-radius: 1rem;
  font-size: 0.85rem;
}

.result-score {
  color: var(--ifm-color-primary);
  font-weight: 600;
  font-size: 0.9rem;
}

.result-snippet {
  color: var(--ifm-color-emphasis-700);
  line-height: 1.6;
  margin-bottom: 0.5rem;
}

.result-path {
  font-size: 0.85rem;
  color: var(--ifm-color-emphasis-500);
  font-family: monospace;
}

/* Q&A Answer */
.qa-answer {
  margin-top: 2rem;
  border: 2px solid var(--ifm-color-primary);
  border-radius: var(--ifm-card-border-radius);
  padding: 1.5rem;
}

.answer-section {
  margin-bottom: 1.5rem;
}

.answer-text {
  font-size: 1.1rem;
  line-height: 1.8;
  margin: 1rem 0;
}

.answer-meta {
  font-size: 0.85rem;
  color: var(--ifm-color-emphasis-600);
}

.sources-section h3 {
  margin-top: 0;
}

.sources-list {
  list-style: none;
  padding: 0;
}

.sources-list li {
  padding: 0.5rem 0;
  border-bottom: 1px solid var(--ifm-color-emphasis-200);
}

.source-relevance {
  color: var(--ifm-color-emphasis-600);
  font-size: 0.9rem;
  margin-left: 0.5rem;
}

/* Stats Dashboard */
.stats-dashboard {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin: 2rem 0;
}

.stat-card {
  background: var(--ifm-background-color);
  border: 1px solid var(--ifm-color-emphasis-200);
  border-radius: var(--ifm-card-border-radius);
  padding: 1.5rem;
  text-align: center;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: var(--ifm-color-primary);
}

.stat-label {
  font-size: 0.9rem;
  color: var(--ifm-color-emphasis-600);
  margin-top: 0.5rem;
}
```

**Changes**:
- ✅ All styles ported from `services/ui/src/App.css`
- ✅ Adapted to use Docusaurus CSS variables
- ✅ Dark mode compatible (uses `var(--ifm-*)` variables)
- ✅ Responsive grid layouts

---

## 6. Docker Compose Changes

### File: `docker-compose.yml`

**Before**:
```yaml
services:
  # ... other services ...

  ui:
    build:
      context: ./services/ui
      dockerfile: Dockerfile
    container_name: doc-analyzer-ui
    ports:
      - "3000:80"
    environment:
      - REACT_APP_API_URL=http://localhost:8000
    depends_on:
      - api
```

**After**:
```yaml
services:
  # ... other services ...

  # Standalone UI removed - functionality moved to Docusaurus

  # Optional: Add Docusaurus service if desired
  docs:
    build:
      context: ./docs
      dockerfile: Dockerfile
    container_name: doc-analyzer-docs
    ports:
      - "3000:3000"  # Changed from 3001 to 3000
    environment:
      - REACT_APP_API_URL=http://localhost:8000
```

**Changes**:
- ✅ Removed standalone `ui` service
- ✅ Optionally add `docs` service with proper build
- ✅ Freed up port 3000 for Docusaurus (or keep 3001)

---

## Summary

All code maintains compatibility with the existing FastAPI backend - only the View layer changes. The Model (PostgreSQL) and Controller (FastAPI) remain completely unchanged.
