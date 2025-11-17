# Epstein Document Analyzer

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](docker-compose.yml)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](services/api)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](docusaurus)

A powerful, containerized document processing and analysis platform designed to parse, index, and search through large collections of diverse file types **100% locally** with complete privacy.

> **Open Source**: This project is completely free and open source under the MIT License. Use it, modify it, learn from it - no restrictions.

## Features

- **Multi-format Support**: Process .dat, .opt, images, text, Excel files (with embedded images), videos (.mov), and more
- **Intelligent Processing**: Type-specific extraction pipelines with status tracking
- **OCR & Analysis**: Tesseract OCR + local LLM for deep document understanding
- **Semantic Search**: Vector embeddings for intelligent content discovery
- **Local LLM Q&A**: Run powerful local models (Llama 3.1, Qwen) for document Q&A
- **Fully Containerized**: Run on Windows or Mac with Docker
- **100% Free & Local**: No cloud services, complete privacy

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Web UI (React)                        │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────┴────────────────────────────────────┐
│                    Search & Q/A API (FastAPI)                │
│  - Full-text search  - Vector search  - LLM integration     │
└────┬──────────────────┬──────────────────┬──────────────────┘
     │                  │                  │
┌────┴────┐      ┌──────┴──────┐    ┌─────┴──────┐
│PostgreSQL│      │   Ollama    │    │   Redis    │
│(pgvector)│      │  (Local LLM)│    │   Queue    │
└─────────┘      └─────────────┘    └──────┬──────┘
                                            │
                    ┌───────────────────────┴────────────────┐
                    │         Processing Workers             │
                    ├────────────────────────────────────────┤
                    │ • File Ingestion & Metadata Indexing  │
                    │ • OCR Service (Tesseract)             │
                    │ • Excel Parser (images + data)        │
                    │ • Video Frame Extractor (ffmpeg)      │
                    │ • Document Parser (Apache Tika)       │
                    │ • Embedding Generator                 │
                    └───────────────────────────────────────┘
```

## Quick Start

### Prerequisites

1. **Docker Desktop** (Windows/Mac)
   - Download: https://www.docker.com/products/docker-desktop

2. **System Requirements**
   - 16GB+ RAM (64GB recommended for large LLMs)
   - 50GB+ free disk space

### Installation

```bash
# Clone or navigate to project directory
cd epstein-doc-analyzer

# Set up environment variables
cp .env.example .env

# Edit .env and set your document source path
# DOCUMENTS_PATH=/path/to/your/epstein/files

# Start all services
docker-compose up -d

# Wait for services to initialize (first time takes ~10 minutes)
# Check status
docker-compose ps

# Access the UI
# http://localhost:3000
```

### First Time Setup

```bash
# Pull the LLM model (Qwen 2.5 32B recommended for 64GB RAM)
docker-compose exec ollama ollama pull qwen2.5:32b

# Start document ingestion
curl -X POST http://localhost:8000/api/ingest/start
```

## Documentation

Full documentation is available at: http://localhost:3001 (after running `npm start` in the docusaurus folder)

## Project Structure

```
epstein-doc-analyzer/
├── docusaurus/              # Docusaurus documentation
├── services/
│   ├── ingestion/          # File discovery & metadata indexing
│   ├── ocr/                # Tesseract OCR service
│   ├── excel-processor/    # Excel + image extraction
│   ├── video-processor/    # Video frame extraction
│   ├── embeddings/         # Generate vector embeddings
│   ├── api/                # FastAPI backend
│   └── ui/                 # React frontend
├── data/
│   ├── input/              # Mount point for source documents
│   ├── processed/          # Extracted content & analysis
│   └── database/           # PostgreSQL data
├── docker-compose.yml      # All services orchestration
└── .env                    # Configuration
```

## Development

Each service can be developed independently:

```bash
# API development
cd services/api
pip install -r requirements.txt
uvicorn main:app --reload

# UI development
cd services/ui
npm install
npm start
```

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Quick contribution ideas:**
- Implement the API endpoints (see `docusaurus/sessions/session-2025-01-17-1115/`)
- Add tests for existing functionality
- Improve documentation
- Add support for new file types
- Optimize performance

## Session Documentation

This project uses a unique **session-based documentation** approach. Each major feature is documented in `docusaurus/sessions/` with:
- Complete task breakdowns
- MVC architecture analysis
- Before/after code snippets
- Mermaid diagrams

This makes it easy to understand how and why the system was built.

## Project Status

**Current State**: ~25% complete

- ✅ Frontend UI (Docusaurus + React)
- ✅ Project structure and documentation
- ⏳ Mock API (session docs complete, awaiting implementation)
- ❌ Database (PostgreSQL + pgvector)
- ❌ File ingestion pipeline
- ❌ LLM integration (Ollama)

See [Project Status](docusaurus/docs/project-status.md) for detailed ROI analysis and roadmap.

## License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

**TL;DR**: You can use this code for anything - personal, commercial, educational, whatever. No restrictions.

## Acknowledgments

- Built with session-based documentation inspired by "vibe coding"
- Designed for complete local operation and privacy
- All dependencies are open source

## Support

- **Documentation**: Full docs at `http://localhost:3001` (run `npm start` in `docusaurus/`)
- **Issues**: Report bugs or request features via GitHub Issues
- **Discussions**: Ask questions via GitHub Discussions

---

**Made with ☕ and session docs** • [View Documentation](docusaurus/docs/intro.md) • [Read Session Logs](docusaurus/sessions/)
