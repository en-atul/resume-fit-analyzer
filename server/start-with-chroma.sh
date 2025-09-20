#!/bin/bash
# Start script for Resume Job Match Advisor API with ChromaDB

echo "🚀 Starting Resume Match Multi-Agent System..."

# Check if ChromaDB is running
echo "📊 Checking ChromaDB status..."
if ! curl -s http://localhost:8001/api/v1/heartbeat > /dev/null; then
    echo "🔧 Starting ChromaDB with Docker..."
    docker-compose up -d chroma
    
    # Wait for ChromaDB to be ready
    echo "⏳ Waiting for ChromaDB to be ready..."
    for i in {1..30}; do
        if curl -s http://localhost:8001/api/v1/heartbeat > /dev/null; then
            echo "✅ ChromaDB is ready!"
            break
        fi
        echo "Waiting... ($i/30)"
        sleep 2
    done
else
    echo "✅ ChromaDB is already running!"
fi

# Activate virtual environment
echo "🐍 Activating Python virtual environment..."
source .venv/bin/activate

# Set OpenAI API key if not set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  Warning: OPENAI_API_KEY environment variable is not set"
    echo "   Please set it with: export OPENAI_API_KEY='your-api-key'"
fi

# Run the application
echo "🚀 Starting FastAPI application..."
python run.py
