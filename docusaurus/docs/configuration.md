---
sidebar_position: 6
---

# Configuration

Learn how to configure and customize the Epstein Document Analyzer.

## Environment Variables

All configuration is done via the `.env` file in the project root.

### Required Variables

```bash
# Path to your documents
DOCUMENTS_PATH=/path/to/your/documents

# Database password
DB_PASSWORD=changeme123
```

### Optional Variables

```bash
# LLM Model (default: qwen2.5:32b)
LLM_MODEL=qwen2.5:32b

# Embedding Model (default: nomic-embed-text)
EMBEDDING_MODEL=nomic-embed-text

# Video frame extraction interval in seconds (default: 30)
VIDEO_FRAME_INTERVAL=30

# API Port (default: 8000)
API_PORT=8000

# Docs Port (default: 3000)
DOCS_PORT=3000
```

## LLM Model Selection

Choose a model based on your RAM:

### For 64GB RAM (Recommended)

```bash
LLM_MODEL=qwen2.5:32b
```
- Excellent performance
- Good balance of speed and capability
- ~35GB RAM usage

### For 32-48GB RAM

```bash
LLM_MODEL=qwen2.5:14b
```
- Faster responses
- ~10GB RAM usage
- Good for simpler questions

### For 128GB+ RAM

```bash
LLM_MODEL=llama3.1:70b-instruct-q4_0
```
- Best quality answers
- ~40GB RAM usage
- Slower but more capable

### Download New Models

```bash
docker-compose exec ollama ollama pull qwen2.5:14b
docker-compose exec ollama ollama pull llama3.1:70b-instruct-q4_0
```

After changing models, restart the API:
```bash
docker-compose restart api
```

## Performance Tuning

### Worker Replicas

Edit `docker-compose.yml` to adjust worker counts:

```yaml
ocr-worker:
  deploy:
    replicas: 2  # Increase for more parallel OCR processing

embeddings-worker:
  deploy:
    replicas: 2  # Increase for faster embedding generation
```

**Considerations:**
- More workers = faster processing but more RAM/CPU usage
- Recommended: 1-2 workers per service for 16GB RAM
- Can increase to 4-8 workers with 64GB+ RAM

### Video Processing

Videos are the slowest to process. Adjust frame extraction:

```bash
# Extract 1 frame every 60 seconds (faster, less data)
VIDEO_FRAME_INTERVAL=60

# Extract 1 frame every 10 seconds (slower, more data)
VIDEO_FRAME_INTERVAL=10
```

### Database Optimization

For large collections (100k+ chunks):

```bash
# Connect to database
docker-compose exec postgres psql -U analyzer -d doc_analyzer

# Run vacuum
VACUUM ANALYZE;

# Reindex
REINDEX DATABASE doc_analyzer;
```

## GPU Acceleration

### NVIDIA GPUs

If you have an NVIDIA GPU with CUDA support:

1. Install [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)

2. The `docker-compose.yml` already includes GPU configuration for Ollama

3. Verify GPU is being used:
```bash
docker-compose exec ollama nvidia-smi
```

**Performance improvement:**
- CPU-only: 10-30 seconds per question
- With GPU: 1-5 seconds per question

### AMD/Apple Silicon

Currently not supported by Ollama in Docker. Run Ollama natively on the host:

1. Install [Ollama](https://ollama.ai/) on your host
2. Update `.env`:
```bash
OLLAMA_URL=http://host.docker.internal:11434
```
3. Comment out the `ollama` service in `docker-compose.yml`

## Security Configuration

### Database Security

Change the default password:

```bash
# In .env
DB_PASSWORD=your-secure-password-here
```

Restart database:
```bash
docker-compose down
docker-compose up -d
```

### Network Isolation

For production, restrict network access:

```yaml
# In docker-compose.yml
api:
  ports:
    - "127.0.0.1:8000:8000"  # Only local access

docs:
  ports:
    - "127.0.0.1:3000:80"  # Only local access
```

### API Authentication

Add API key authentication (future feature):

```bash
API_KEY=your-secret-key
API_AUTH_ENABLED=true
```

## Storage Configuration

### Data Directories

```
data/
├── input/          # Your source documents (read-only)
├── processed/      # Extracted content and processed files
└── database/       # PostgreSQL data
    └── pgdata/
```

### Disk Space Management

Monitor disk usage:
```bash
du -sh data/processed
du -sh data/database
```

Clean up processed files (if needed):
```bash
# WARNING: This will require reprocessing
rm -rf data/processed/*
```

Clean up database (requires full reindexing):
```bash
# WARNING: This deletes all indexed data
docker-compose down -v
docker-compose up -d
```

## Logging Configuration

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f ingestion
docker-compose logs -f ocr-worker

# Last 100 lines
docker-compose logs --tail=100 api
```

### Log Levels

Edit service environment in `docker-compose.yml`:

```yaml
api:
  environment:
    - LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
```

## Backup & Restore

### Backup Database

```bash
# Create backup
docker-compose exec postgres pg_dump -U analyzer doc_analyzer > backup.sql

# With timestamp
docker-compose exec postgres pg_dump -U analyzer doc_analyzer > backup-$(date +%Y%m%d).sql
```

### Restore Database

```bash
# Stop services
docker-compose stop api embeddings-worker

# Restore
docker-compose exec -T postgres psql -U analyzer doc_analyzer < backup.sql

# Restart
docker-compose start api embeddings-worker
```

### Backup Processed Files

```bash
# Tar and compress
tar -czf processed-backup.tar.gz data/processed/

# Restore
tar -xzf processed-backup.tar.gz
```

## Advanced Configuration

### Custom File Type Handlers

Edit `services/ingestion/main.py`:

```python
FILE_TYPE_MAP = {
    '.pdf': 'pdf',
    '.xlsx': 'excel',
    '.dat': 'dat',
    '.custom': 'custom',  # Add your custom type
}
```

Create handler in appropriate service.

### Chunk Size

Edit chunking logic in workers:

```python
# Default: 1000 characters per chunk
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200  # Overlap between chunks
```

### Vector Dimensions

Change embedding model dimensions (requires reindexing):

```sql
-- In database init.sql
CREATE TABLE embeddings (
    embedding vector(768)  -- Change dimension here
);
```

## Monitoring

### Prometheus Metrics (Future)

Planned endpoints:
- `/metrics` - Prometheus metrics
- `/health/detailed` - Detailed health check

### Resource Usage

```bash
# Real-time stats
docker stats

# Container-specific
docker stats doc-analyzer-api
```

## Troubleshooting Configuration

### Changes Not Applied

1. Restart services:
```bash
docker-compose restart [service-name]
```

2. Rebuild if needed:
```bash
docker-compose down
docker-compose up -d --build
```

### Port Conflicts

Change ports in `.env` or `docker-compose.yml`:

```yaml
ports:
  - "8001:8000"  # External:Internal
```

### Environment Variables Not Loading

```bash
# Verify .env is in project root
ls -la .env

# Check docker-compose can see variables
docker-compose config
```

## Next Steps

- [Return to Getting Started](./getting-started.md)
- [Learn about Search](./search-guide.md)
- [Explore the API](./api-reference.md)
