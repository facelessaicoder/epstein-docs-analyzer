---
sidebar_position: 2
---

# Getting Started

Complete guide to setting up and running the Epstein Document Analyzer.

## Prerequisites

Before you begin, ensure you have:

- **Docker Desktop** installed and running
  - [Download for Windows](https://www.docker.com/products/docker-desktop)
  - [Download for Mac](https://www.docker.com/products/docker-desktop)
- **16GB+ RAM** (64GB recommended for large LLMs)
- **50GB+ free disk space**
- **Your document collection** ready to analyze

## Step 1: Get the Project

```bash
# Clone or download the project
cd epstein-doc-analyzer
```

## Step 2: Configure Environment

1. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file** and set your documents path:
   ```bash
   # Windows example (Git Bash format)
   DOCUMENTS_PATH=/c/Users/YourName/Documents/epstein-files

   # Mac/Linux example
   DOCUMENTS_PATH=/Users/yourname/Documents/epstein-files

   # Or external drive
   DOCUMENTS_PATH=/d/data/epstein-files
   ```

3. **Verify the path exists:**
   ```bash
   ls "$DOCUMENTS_PATH"
   ```

## Step 3: First-Time Setup

Use the quickstart script for easy setup:

### Windows
```bash
quickstart.bat
# Select option 1: First-time setup
```

### Mac/Linux
```bash
./quickstart.sh
# Select option 1: First-time setup
```

This will:
1. Start Ollama service
2. Download LLM models (~20GB - takes 20-60 minutes)
3. Download embedding model (~500MB)
4. Start all services

## Step 4: Verify Services

Check that all services are running:

```bash
docker-compose ps
```

You should see:
- ✅ doc-analyzer-db (PostgreSQL)
- ✅ doc-analyzer-redis
- ✅ doc-analyzer-ollama
- ✅ doc-analyzer-ingestion
- ✅ doc-analyzer-ocr (2 workers)
- ✅ doc-analyzer-excel (2 workers)
- ✅ doc-analyzer-video
- ✅ doc-analyzer-embeddings (2 workers)
- ✅ doc-analyzer-api
- ✅ doc-analyzer-docs

## Step 5: Access the Application

Once all services are running:

- **Web UI**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **API Endpoint**: http://localhost:8000

## Step 6: Monitor Initial Processing

The ingestion service will automatically scan your documents directory:

```bash
# Watch ingestion logs
docker-compose logs -f ingestion

# Check statistics
curl http://localhost:8000/stats
```

Processing time depends on:
- Number of files
- File sizes
- File types (videos take longest)

## Common Issues

### Docker Not Running
```bash
# Check if Docker is running
docker ps

# Start Docker Desktop if needed
```

### Out of Memory
```bash
# Check resource usage
docker stats

# Reduce workers in docker-compose.yml if needed
# Change "replicas: 2" to "replicas: 1"
```

### API Not Responding
```bash
# Check API logs
docker-compose logs api

# Restart API service
docker-compose restart api
```

### LLM Model Download Failed
```bash
# Manually pull models
docker-compose exec ollama ollama pull qwen2.5:32b
docker-compose exec ollama ollama pull nomic-embed-text
```

## Next Steps

Now that your system is running:

1. [Learn how to search](./search-guide.md)
2. [Ask questions using Q&A](./qa-guide.md)
3. [Explore the API](./api-reference.md)
4. [Customize your setup](./configuration.md)

## Need Help?

- Check [API Documentation](http://localhost:8000/docs)
- View logs: `docker-compose logs -f [service-name]`
- Check database stats: `curl http://localhost:8000/stats`
- Read the [SETUP.md](https://github.com/your-repo/blob/main/SETUP.md) for detailed troubleshooting
