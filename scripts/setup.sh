#!/bin/bash

set -e

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo " TrendAI — First-time setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# 1. Copy env if missing
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ .env created from .env.example"
    echo "Edit .env before continuing"
    exit 1
fi

# 2. Start infra
echo "🐳 Starting infrastructure containers..."
docker compose up -d postgres redis ollama

# 3. Wait for ollama
echo "⏳ Waiting for Ollama..."

until curl -sf http://localhost:11434/api/tags > /dev/null; do
    sleep 3
done

echo "✅ Ollama ready"

# 4. Pull model
echo "📥 Pulling mistral model..."
docker compose exec ollama ollama pull mistral:7b-instruct-q4_K_M

echo "✅ Model ready"

# 5. Start everything
echo "🚀 Starting all services..."
docker compose up -d

echo ""
echo "Frontend → http://localhost:3000"
echo "API docs → http://localhost:8000/docs"