#!/bin/bash

echo "=================================="
echo "Epstein Document Analyzer"
echo "Quick Start Script"
echo "=================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop and try again."
    exit 1
fi

echo "✓ Docker is running"

# Check if .env file exists and DOCUMENTS_PATH is set
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please create it from .env.example"
    exit 1
fi

DOCUMENTS_PATH=$(grep DOCUMENTS_PATH .env | cut -d '=' -f2)
if [ "$DOCUMENTS_PATH" == "/path/to/your/epstein/files" ]; then
    echo "❌ Please edit .env and set DOCUMENTS_PATH to your actual documents location"
    exit 1
fi

echo "✓ Configuration found"
echo ""

# Ask user what they want to do
echo "What would you like to do?"
echo "1) First-time setup (pull models and start services)"
echo "2) Start all services"
echo "3) Stop all services"
echo "4) View logs"
echo "5) Check status"
echo "6) Reset everything (WARNING: deletes all data)"
echo ""
read -p "Enter choice [1-6]: " choice

case $choice in
    1)
        echo ""
        echo "Starting first-time setup..."
        echo "This will take 20-60 minutes depending on your internet connection."
        echo ""

        # Start Ollama
        echo "Starting Ollama..."
        docker-compose up -d ollama
        sleep 10

        # Pull models
        echo "Pulling LLM model (this is large, ~20GB)..."
        docker-compose exec ollama ollama pull qwen2.5:32b

        echo "Pulling embedding model..."
        docker-compose exec ollama ollama pull nomic-embed-text

        # Start all services
        echo "Starting all services..."
        docker-compose up -d

        echo ""
        echo "✓ Setup complete!"
        echo ""
        echo "Web UI: http://localhost:3000"
        echo "API: http://localhost:8000"
        echo "API Docs: http://localhost:8000/docs"
        echo ""
        echo "The ingestion service is now scanning your documents."
        echo "You can monitor progress with: docker-compose logs -f ingestion"
        ;;

    2)
        echo "Starting all services..."
        docker-compose up -d
        echo ""
        echo "✓ Services started!"
        echo ""
        echo "Web UI: http://localhost:3000"
        echo "API: http://localhost:8000"
        ;;

    3)
        echo "Stopping all services..."
        docker-compose down
        echo "✓ Services stopped"
        ;;

    4)
        echo "Viewing logs (Ctrl+C to exit)..."
        docker-compose logs -f
        ;;

    5)
        echo "Service Status:"
        docker-compose ps
        echo ""
        echo "Statistics:"
        curl -s http://localhost:8000/stats | python -m json.tool 2>/dev/null || echo "API not responding"
        ;;

    6)
        read -p "Are you sure you want to delete ALL data? (yes/no): " confirm
        if [ "$confirm" == "yes" ]; then
            echo "Stopping and removing all services and data..."
            docker-compose down -v
            echo "✓ Everything has been reset"
        else
            echo "Cancelled"
        fi
        ;;

    *)
        echo "Invalid choice"
        exit 1
        ;;
esac
