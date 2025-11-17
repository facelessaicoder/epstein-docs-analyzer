---
sidebar_position: 4
---

# Q&A Guide

Learn how to ask questions and get AI-powered answers from your document collection.

## What is Document Q&A?

The Q&A feature uses **Retrieval-Augmented Generation (RAG)** to answer questions based on your documents:

1. **Retrieval**: Find relevant document chunks using semantic search
2. **Augmentation**: Provide context to the LLM
3. **Generation**: LLM generates an answer based only on the retrieved documents

**Key benefit:** Answers are grounded in your actual documents, not hallucinated by the AI.

## Using Q&A

Navigate to [Ask Questions](/qa) or click "Ask Questions" in the navbar.

### Basic Usage

1. **Type your question** in the text area
2. **Click "Ask Question"**
3. **Wait for response** (typically 5-30 seconds)
4. **Review the answer** and **check sources**

### Example Questions

**Good questions:**
- "Who attended meetings in 2015?"
- "What locations are mentioned most frequently?"
- "Summarize the flight logs from January 2005"
- "What financial transactions occurred in the Caribbean?"
- "List all names mentioned in the Excel spreadsheets"

**Less effective:**
- Single-word questions: "Names?" (too vague)
- Yes/no questions without context: "Was he there?" (who is "he"? where is "there"?)
- Questions requiring knowledge outside documents: "What is Jeffrey Epstein's net worth?" (unless in your documents)

## Understanding Responses

Each Q&A response includes:

### Answer
The AI-generated answer based on retrieved document chunks.

### Execution Time
How long it took to generate the answer (in milliseconds).

Typical times:
- **5-10 seconds**: Simple questions, small context
- **10-30 seconds**: Complex questions, large context
- **30+ seconds**: Very complex questions or large LLM models

### Sources
The documents used to generate the answer, with relevance scores.

**Always check sources!** Verify that:
- Sources are relevant to your question
- The answer makes sense given the sources
- High relevance scores (>70%)

## How It Works

```mermaid
sequenceDiagram
    participant User
    participant UI as Q&A Interface
    participant API as FastAPI
    participant DB as PostgreSQL
    participant LLM as Ollama (Local)

    User->>UI: Ask question
    UI->>API: POST /qa
    API->>DB: Semantic search for<br/>relevant chunks
    DB-->>API: Return top 10 chunks
    API->>API: Build prompt with<br/>question + context
    API->>LLM: Generate answer
    LLM->>LLM: Process with<br/>Qwen/Llama model
    LLM-->>API: Generated answer
    API-->>UI: Response with<br/>answer + sources
    UI-->>User: Display answer
```

## Advanced Techniques

### Multi-Turn Questions

Build on previous answers:
1. First: "Who attended meetings in 2015?"
2. Then: "What companies were they affiliated with?"
3. Finally: "Which of those companies had financial dealings?"

(Note: Currently each question is independent - context isn't preserved between questions)

### Targeted Questions

Reference specific document types:
- "What do the Excel files say about..."
- "According to the flight logs..."
- "What do the images show about..."

### Comparison Questions

Ask the LLM to compare information:
- "What's the difference between the 2014 and 2015 records?"
- "Compare the East Coast and Caribbean locations"

## Configuration

### Context Limit

Default: 10 document chunks

Adjust in the Q&A interface or via API:

```bash
curl -X POST http://localhost:8000/qa \
  -H "Content-Type: application/json" \
  -d '{
    "question": "your question",
    "context_limit": 15
  }'
```

**Trade-offs:**
- **More context (15-20)**: More comprehensive, but slower and may dilute relevance
- **Less context (5-8)**: Faster, more focused, but may miss information

### LLM Model

Default: `qwen2.5:32b` (if you have 64GB RAM)

Change in `.env`:
```bash
# Smaller, faster model
LLM_MODEL=qwen2.5:14b

# Larger, more capable model
LLM_MODEL=llama3.1:70b-instruct-q4_0
```

Restart API after changing:
```bash
docker-compose restart api
```

## Troubleshooting

### Slow Responses

**Causes:**
- Large LLM model
- CPU-only inference (no GPU)
- High context limit

**Solutions:**
```bash
# Use smaller model
LLM_MODEL=qwen2.5:14b

# Reduce context
# In UI: fewer chunks retrieved
# Or modify qa.tsx to pass context_limit: 5

# Enable GPU (NVIDIA only)
# See SETUP.md for GPU configuration
```

### "Q&A failed" Error

**Check:**
```bash
# Is Ollama running?
docker-compose ps ollama

# Is the model downloaded?
docker-compose exec ollama ollama list

# Are there embeddings in the database?
curl http://localhost:8000/stats

# Check API logs
docker-compose logs api
```

**Fix:**
```bash
# Pull the model
docker-compose exec ollama ollama pull qwen2.5:32b

# Restart services
docker-compose restart ollama api
```

### Poor Quality Answers

**Issues:**
1. **Irrelevant sources** - Try rephrasing your question
2. **Not enough context** - Increase context_limit
3. **Contradictory information** - Documents may contain conflicting data
4. **Hallucination** - LLM making up information

**Solutions:**
- Always check the sources
- Try different phrasings
- Use search first to verify information
- Compare with keyword search results

### Answer Contradicts Documents

**This shouldn't happen** - answers should be grounded in sources.

If it does:
1. Check the sources list
2. Verify source relevance scores
3. Try a different model (some are better at following context)
4. Report the issue with examples

## API Usage

Full API documentation: http://localhost:8000/docs

### Q&A Endpoint

```bash
curl -X POST http://localhost:8000/qa \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What locations are mentioned?",
    "context_limit": 10
  }'
```

**Response:**
```json
{
  "answer": "Based on the documents, the following locations are mentioned: ...",
  "sources": [
    {
      "file_name": "flight_logs.xlsx",
      "relevance": 0.89
    }
  ],
  "execution_time_ms": 12453
}
```

## Best Practices

✅ **Do:**
- Ask specific, focused questions
- Check the sources for every answer
- Verify critical information with search
- Use natural language
- Experiment with different phrasings

❌ **Don't:**
- Trust answers blindly without checking sources
- Ask questions requiring external knowledge
- Expect the LLM to remember previous questions (yet)
- Ask extremely broad questions ("Tell me everything")

## Next Steps

- [Search for specific documents](./search-guide.md)
- [Learn about the API](./api-reference.md)
- [Configure LLM models](./configuration.md)
