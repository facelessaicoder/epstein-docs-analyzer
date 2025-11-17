# Epstein Document Analyzer - Complete Setup Guide

This guide will walk you through setting up the entire document analysis platform from scratch on your Windows PC.

## Prerequisites

### 1. Install Docker Desktop

Docker Desktop is required to run all the services in containers.

1. Download Docker Desktop for Windows: https://www.docker.com/products/docker-desktop
2. Run the installer
3. Follow the installation wizard
4. Restart your computer if prompted
5. Open Docker Desktop and wait for it to start (you'll see the Docker icon in your system tray)

**Verify installation:**
```bash
docker --version
docker-compose --version
```

### 2. Configure Your Documents Path

Edit the `.env` file and set the path to your Epstein files:

```bash
# Example for Windows (using Git Bash path format):
DOCUMENTS_PATH=/c/Users/YourName/Documents/epstein-files

# Or if they're on a different drive:
DOCUMENTS_PATH=/d/data/epstein-files
```

**Important:** Make sure the path exists and contains your files!

## Quick Start

Once Docker is installed and configured:

```bash
# Navigate to project directory
cd epstein-doc-analyzer

# Start all services
docker-compose up -d

# This will:
# - Build all Docker images (takes 10-15 minutes first time)
# - Start PostgreSQL database
# - Start Redis queue
# - Start Ollama for LLM
# - Start all processing workers
# - Start API server
# - Start web UI
```

## Step-by-Step Setup

### Step 1: Pull and Start Services

```bash
# Pull the LLM model (this is large, ~20GB for qwen2.5:32b)
# This might take 30-60 minutes depending on your internet connection
docker-compose up -d ollama
docker-compose exec ollama ollama pull qwen2.5:32b

# Pull the embedding model (much smaller, ~500MB)
docker-compose exec ollama ollama pull nomic-embed-text

# Start all other services
docker-compose up -d
```

### Step 2: Monitor Service Status

```bash
# Check if all services are running
docker-compose ps

# You should see:
# - doc-analyzer-db (PostgreSQL)
# - doc-analyzer-redis
# - doc-analyzer-ollama
# - doc-analyzer-ingestion
# - doc-analyzer-ocr (2 workers)
# - doc-analyzer-excel (2 workers)
# - doc-analyzer-video
# - doc-analyzer-embeddings (2 workers)
# - doc-analyzer-api
# - doc-analyzer-ui

# Watch the logs
docker-compose logs -f

# Or watch specific service
docker-compose logs -f ingestion
```

### Step 3: Wait for Initial Indexing

The ingestion service will automatically scan your documents directory and start processing files. This can take several hours depending on:
- Number of files
- File sizes
- File types (videos take longest)

Monitor progress:
```bash
# Watch ingestion logs
docker-compose logs -f ingestion

# Or check the stats via API
curl http://localhost:8000/stats
```

### Step 4: Access the Web UI

Once services are running, open your browser to:

**http://localhost:3000**

You'll see:
- Real-time statistics
- Search interface (keyword and semantic)
- Q&A interface

## Using the Platform

### Search

1. **Semantic Search** (AI-powered, understands meaning):
   - Uses vector embeddings to find conceptually similar content
   - Example: "meetings with powerful figures" will find related content even if exact words aren't used

2. **Keyword Search** (exact word matching):
   - Traditional full-text search
   - Example: "flight logs" will find documents containing those exact words

### Q&A (RAG - Retrieval-Augmented Generation)

Ask natural language questions:
- "Who attended meetings in 2015?"
- "What locations are mentioned most frequently?"
- "Summarize the contents of the spreadsheets"

The system will:
1. Find relevant document chunks using semantic search
2. Send them to the local LLM (Qwen 2.5 32B)
3. Generate an answer based only on the retrieved content
4. Show you which documents were used as sources

## Recommended LLM Models

Based on your 64GB RAM:

### Primary Recommendation: Qwen 2.5 32B
```bash
docker-compose exec ollama ollama pull qwen2.5:32b
```
- Excellent performance
- Good balance of speed and capability
- Fits comfortably in 64GB

### Alternative: Llama 3.1 70B (Quantized)
```bash
docker-compose exec ollama ollama pull llama3.1:70b-instruct-q4_0
```
- More powerful but slower
- Uses ~40GB RAM
- Better for complex analysis

### Lighter Option: Qwen 2.5 14B
```bash
docker-compose exec ollama ollama pull qwen2.5:14b
```
- Faster responses
- Uses ~10GB RAM
- Good for simpler questions

To change models, edit `.env`:
```bash
LLM_MODEL=qwen2.5:32b  # or llama3.1:70b-instruct-q4_0
```

Then restart the API:
```bash
docker-compose restart api
```

## Monitoring and Troubleshooting

### Check Service Health

```bash
# API health check
curl http://localhost:8000/health

# Database statistics
curl http://localhost:8000/stats

# List files
curl http://localhost:8000/files?limit=10
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f ocr-worker
docker-compose logs -f ingestion

# Last 100 lines
docker-compose logs --tail=100 api
```

### Restart a Service

```bash
# Restart specific service
docker-compose restart api

# Restart all services
docker-compose restart

# Stop all services
docker-compose down

# Start all services
docker-compose up -d
```

### Database Access

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U analyzer -d doc_analyzer

# Useful queries:
SELECT COUNT(*) FROM files;
SELECT COUNT(*) FROM extracted_content;
SELECT COUNT(*) FROM embeddings;
SELECT * FROM v_statistics;
SELECT * FROM v_processing_summary LIMIT 10;
```

### Common Issues

#### 1. Services won't start
```bash
# Check Docker is running
docker ps

# Check logs for errors
docker-compose logs

# Restart Docker Desktop
```

#### 2. Out of memory errors
```bash
# Check resource usage
docker stats

# Reduce number of workers in docker-compose.yml
# Change "replicas: 2" to "replicas: 1"
```

#### 3. Slow processing
- Normal for first run (building indexes, generating embeddings)
- Videos take longest to process
- Check worker logs to see progress
- Consider increasing worker replicas if you have CPU/RAM headroom

#### 4. LLM responses are slow
- Normal for large models (30-60 seconds for complex questions)
- Try a smaller model like qwen2.5:14b
- Ensure you have GPU support (NVIDIA GPU + CUDA) for faster inference

## Performance Tips

### Enable GPU Acceleration (NVIDIA GPUs only)

If you have an NVIDIA GPU with CUDA support:

1. Install NVIDIA Container Toolkit: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html

2. The docker-compose.yml already includes GPU configuration for Ollama

3. Verify GPU is being used:
```bash
docker-compose exec ollama nvidia-smi
```

### Optimize for Speed

1. **Increase workers** (if you have spare CPU):
   Edit `docker-compose.yml` and increase `replicas`:
   ```yaml
   ocr-worker:
     deploy:
       replicas: 4  # increase from 2
   ```

2. **Reduce video frame extraction**:
   Edit `.env`:
   ```bash
   VIDEO_FRAME_INTERVAL=60  # extract 1 frame per minute instead of 30 seconds
   ```

3. **Use faster LLM**:
   ```bash
   LLM_MODEL=qwen2.5:14b  # faster but less capable
   ```

## Stopping the Platform

```bash
# Stop all services but keep data
docker-compose down

# Stop and remove all data (WARNING: deletes everything)
docker-compose down -v
```

## Backing Up Data

```bash
# Backup database
docker-compose exec postgres pg_dump -U analyzer doc_analyzer > backup.sql

# Restore database
docker-compose exec -T postgres psql -U analyzer doc_analyzer < backup.sql
```

## Next Steps

1. **Documentation**: Run Docusaurus to view full docs
   ```bash
   cd docusaurus
   npm start
   # Visit http://localhost:3001
   ```

2. **API Documentation**: Visit http://localhost:8000/docs for interactive API docs

3. **Customize Processing**: Edit worker code in `services/` directories

4. **Add File Types**: Update `FILE_TYPE_MAP` in `services/ingestion/main.py`

## Support

For issues, questions, or contributions:
- Check logs: `docker-compose logs -f`
- View API docs: http://localhost:8000/docs
- Database stats: `curl http://localhost:8000/stats`

## Architecture Overview

```
Documents → Ingestion → Type Detection → Processing Queues
                                              ↓
                                    ┌─────────┴─────────┐
                                    ↓                   ↓
                              OCR/Extract          Excel/Video
                                    ↓                   ↓
                                    └─────────┬─────────┘
                                              ↓
                                         Embeddings
                                              ↓
                                    ┌─────────┴─────────┐
                                    ↓                   ↓
                              PostgreSQL + Vector   Search API
                                              ↓
                                          Web UI + LLM Q&A
```

Enjoy analyzing your documents locally with complete privacy!
