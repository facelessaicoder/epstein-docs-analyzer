---
sidebar_position: 3
---

# Search Guide

Learn how to effectively search through your document collection.

## Search Types

The Epstein Document Analyzer offers two types of search:

### 1. Semantic Search (AI-Powered)

**Best for:** Finding conceptually related content

Semantic search uses vector embeddings to understand the *meaning* of your query, not just exact word matches.

**Example:**
- Query: `"meetings with influential people"`
- Finds: Documents mentioning "gatherings," "appointments," "encounters" with "powerful figures," "dignitaries," "VIPs"

**How it works:**
1. Your query is converted to a vector embedding
2. The system finds document chunks with similar vector representations
3. Results are ranked by semantic similarity

### 2. Keyword Search

**Best for:** Finding exact terms or phrases

Traditional full-text search that matches exact words.

**Example:**
- Query: `"flight logs"`
- Finds: Only documents containing the exact phrase "flight logs"

## Using the Search Interface

Navigate to [Search Documents](/search) or click "Search Documents" in the navbar.

### Basic Search

1. **Select search type** (Semantic or Keyword)
2. **Enter your query**
3. **Click Search**

### Understanding Results

Each result shows:
- **File name** - The document containing the match
- **File type** - Format (.pdf, .xlsx, .dat, etc.)
- **Relevance score** - Percentage match (higher = more relevant)
- **Content snippet** - Preview of matching text
- **File path** - Location of the file

### Tips for Better Results

#### For Semantic Search:
✅ Use natural language queries
✅ Describe concepts, not just keywords
✅ Be specific about context

❌ Don't use boolean operators (AND, OR, NOT)
❌ Don't rely on exact phrasing

**Good queries:**
- "Financial transactions in 2015"
- "Travel to Caribbean islands"
- "Meetings with politicians"

**Less effective:**
- "money AND 2015" (use natural language instead)
- Single words like "money" (too broad)

#### For Keyword Search:
✅ Use specific terms
✅ Use quotes for exact phrases
✅ Try variations of terms

**Good queries:**
- `"Little St. James"`
- `"pilot logs"`
- `"guest list"`

## Advanced Techniques

### Combining Multiple Searches

Run multiple searches with different queries to triangulate information:

1. First search: Broad semantic query
2. Second search: Specific keyword from results
3. Third search: Related concepts

### Filtering by File Type

Note the file types in results and adjust your search strategy:
- **Excel files** often contain structured data (names, dates, numbers)
- **PDFs** often contain documents, letters, official records
- **Images** will show OCR-extracted text
- **Videos** will show text from extracted frames

### Using Context

Look at the **file path** in results - documents in the same directory are often related.

## Search API

For programmatic access, use the API directly:

### Semantic Search
```bash
curl -X POST http://localhost:8000/search/semantic \
  -H "Content-Type: application/json" \
  -d '{"query": "your search query", "limit": 20}'
```

### Keyword Search
```bash
curl -X POST http://localhost:8000/search/keyword \
  -H "Content-Type: application/json" \
  -d '{"query": "your keywords", "limit": 20}'
```

See the [API Reference](./api-reference.md) for complete documentation.

## Performance Considerations

### Search Speed

- **Semantic search**: ~500ms - 2 seconds (depends on collection size)
- **Keyword search**: ~100ms - 500ms (faster, but less intelligent)

### Results Limit

Default: 20 results

Adjust in API calls or modify the `search.tsx` component.

## Troubleshooting

### No Results Found

**Possible causes:**
1. Documents haven't been processed yet (check ingestion logs)
2. Embeddings haven't been generated (check worker logs)
3. Query too specific

**Solutions:**
```bash
# Check if documents are indexed
curl http://localhost:8000/stats

# Verify embeddings exist
docker-compose logs embeddings-worker

# Try broader queries
```

### Slow Search

**Causes:**
- Large document collection
- High server load

**Solutions:**
- Reduce result limit
- Optimize database (vacuum, reindex)
- Add more RAM to containers

### Irrelevant Results

For semantic search:
- Make queries more specific
- Try keyword search for exact matches
- Combine multiple searches

## Next Steps

- [Ask questions about results using Q&A](./qa-guide.md)
- [Explore the API](./api-reference.md)
- [Configure search settings](./configuration.md)
