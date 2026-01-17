#!/bin/bash

# Configuration
FRONTEND_DIR="./frontend"
BACKEND_DIR="./backend"

# Function to kill child processes on exit
cleanup() {
    echo "Stopping development servers..."
    kill $(jobs -p) 2>/dev/null
    exit
}

trap cleanup SIGINT SIGTERM

echo "🧹 Cleaning up existing server processes on ports 8000 and 3000..."
lsof -ti:8000 | xargs kill -9 2>/dev/null
lsof -ti:3000 | xargs kill -9 2>/dev/null

echo "🚀 Starting Lumen Development Servers..."

# Start Backend
echo "📡 Starting Backend (FastAPI)..."
cd "$BACKEND_DIR" || exit
uv run python main.py &
BACKEND_PID=$!
cd ..

# Start Frontend
echo "💻 Starting Frontend (Next.js)..."
cd "$FRONTEND_DIR" || exit
npm run dev &
FRONTEND_PID=$!
cd ..

echo "✅ Both servers are starting..."
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "Press Ctrl+C to stop both."

# Wait for background processes
wait
