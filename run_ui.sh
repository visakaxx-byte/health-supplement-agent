#!/bin/bash
# Launch Gradio UI for Health Supplement Customer Support

set -e

echo "🚀 Starting NutriWell Customer Support UI..."

# Check if services are running
if ! docker ps | grep -q qdrant; then
    echo "⚠️  Qdrant not running. Starting services..."
    docker-compose up -d
    sleep 3
fi

# Check if database exists
if [ ! -f "customer_support_chat/data/health_supplement.db" ]; then
    echo "⚠️  Database not found. Initializing..."
    python3 scripts/init_db.py
fi

# Check if vector database is initialized
echo "🔍 Checking Qdrant collections..."
python3 -c "
from qdrant_client import QdrantClient
try:
    client = QdrantClient(host='localhost', port=6333)
    collections = [c.name for c in client.get_collections().collections]
    print(f'✅ Vector database ready. Collections: {collections}')
except Exception as e:
    print(f'⚠️  Qdrant check failed: {e}')
    print('Continuing anyway...')
"

# Launch Streamlit UI
echo "🌐 Launching Streamlit UI at http://localhost:8501"
python3 -m streamlit run app_streamlit.py --server.headless=true
