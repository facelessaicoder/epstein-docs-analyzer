---
sidebar_position: 1
---

# Welcome to Epstein Document Analyzer

A powerful, containerized document processing and analysis platform designed to parse, index, and search through large collections of diverse file types **100% locally**.

## 🎯 Overview

The Epstein Document Analyzer is a complete local document analysis system that combines:
- **Multi-format Processing** - Handle .dat, .opt, images, PDFs, Excel files, videos, and more
- **AI-Powered Search** - Semantic search using vector embeddings
- **Local LLM Q&A** - Ask questions about your documents using local AI models (no cloud!)
- **Complete Privacy** - Everything runs on your machine, no data leaves your system

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Frontend"
        UI[Web UI<br/>Docusaurus]
    end

    subgraph "API Layer"
        API[FastAPI Backend<br/>:8000]
    end

    subgraph "Data Layer"
        DB[(PostgreSQL<br/>+ pgvector)]
        Redis[(Redis Queue)]
    end

    subgraph "AI Layer"
        Ollama[Ollama<br/>Local LLM]
    end

    subgraph "Processing"
        Workers[Processing Workers<br/>OCR, Excel, Video, Embeddings]
    end

    UI -->|HTTP| API
    API --> DB
    API --> Ollama
    API --> Redis
    Redis --> Workers
    Workers --> DB
    Workers --> Ollama

    style UI fill:#3399ff,stroke:#0066cc,color:#fff
    style API fill:#66b3ff,stroke:#3399ff
    style DB fill:#99ccff,stroke:#66b3ff
    style Redis fill:#99ccff,stroke:#66b3ff
    style Ollama fill:#cce6ff,stroke:#99ccff
    style Workers fill:#e6f2ff,stroke:#cce6ff
```

## 🚀 Quick Start

### Prerequisites

- **Docker Desktop** (Windows/Mac)
- **16GB+ RAM** (64GB recommended for large LLMs)
- **50GB+ free disk space**

### Installation

1. **Clone or download the project**
   ```bash
   cd epstein-doc-analyzer
   ```

2. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env and set DOCUMENTS_PATH to your files location
   ```

3. **Start all services**
   ```bash
   # Windows
   quickstart.bat

   # Linux/Mac
   ./quickstart.sh
   ```

4. **Access the interfaces**
   - **Web UI**: http://localhost:3000
   - **API Docs**: http://localhost:8000/docs
   - **API**: http://localhost:8000

## 📚 Key Features

### Semantic Search
Search by meaning, not just keywords. The system understands context and finds conceptually similar content even if exact words don't match.

### Document Q&A (RAG)
Ask natural language questions about your documents. The system:
1. Finds relevant chunks using semantic search
2. Sends them to local LLM (Qwen, Llama, etc.)
3. Generates answers based only on your documents
4. Shows source files used

### Multi-Format Processing

| Format | Extraction Method | Output |
|--------|------------------|---------|
| PDF, Images | Tesseract OCR | Text + metadata |
| Excel (.xlsx) | openpyxl | Sheets + embedded images |
| Videos (.mov) | ffmpeg | Extracted frames |
| Text files | Direct read | Full content |
| .dat, .opt | Custom parser | Structured data |

### Vector Embeddings
All text is converted to vector embeddings using `nomic-embed-text` model, enabling semantic search across your entire document collection.

## 🔧 Technology Stack

- **Frontend**: React + Docusaurus
- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL + pgvector extension
- **Queue**: Redis
- **LLM**: Ollama (local inference)
- **OCR**: Tesseract
- **Video**: FFmpeg
- **Containers**: Docker Compose

## 📖 Documentation Structure

- **[Getting Started](./getting-started.md)** - Detailed setup guide
- **[Search Guide](./search-guide.md)** - How to use search features
- **[Q&A Guide](./qa-guide.md)** - How to ask questions
- **[API Reference](./api-reference.md)** - API endpoints and usage
- **[Sessions](./sessions/)** - Development session logs

## 🎓 Use Cases

- **Document Research** - Search through large document collections
- **Legal Discovery** - Find relevant documents quickly
- **Investigative Journalism** - Analyze document dumps
- **Academic Research** - Process and search research materials
- **Personal Archive** - Index and search your personal documents

## 🔒 Privacy & Security

✅ **100% Local** - No cloud services, all processing happens on your machine
✅ **No Telemetry** - No data collection or tracking
✅ **Open Source** - Full transparency, inspect all code
✅ **Air-gapped Ready** - Works without internet after initial setup

## 💡 Next Steps

1. Read the [Getting Started Guide](./getting-started.md)
2. Configure your [Document Path](./configuration.md)
3. Learn about [Search Capabilities](./search-guide.md)
4. Explore the [API](./api-reference.md)

## 🤝 Contributing

This project follows a session-based development model. Each coding session is fully documented with:
- Task breakdowns
- MVC architecture analysis
- Code snippets (before/after)
- Mermaid diagrams

Check the [Sessions](./sessions/) section to see how the project evolved!

---

**Ready to get started?** Head to [Getting Started](./getting-started.md) →
