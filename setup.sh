#!/bin/bash

# Lumen Environment Setup Script
# This script sets up the necessary environment variables and dependencies

echo "🔧 Setting up Lumen Environment..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your actual API keys:"
    echo "   - LINKUP_API_KEY (for internet search) - Get from: https://docs.linkup.so"
    echo "   - OPENROUTER_API_KEY (for AI features) - Get from: https://openrouter.ai/keys"
    echo "   - BRIGHT_DATA_API_TOKEN (optional, for enhanced scraping)"
    echo ""
    echo "Quick setup command:"
    echo "   nano .env  # or vim .env"
    echo ""
    echo "After adding keys, reload your shell or run: source .env"
else
    echo "✅ .env file already exists"
    # Check if API keys are configured
    if grep -q "LINKUP_API_KEY=your_" .env 2>/dev/null || ! grep -q "LINKUP_API_KEY=" .env; then
        echo "⚠️  LINKUP_API_KEY not configured in .env"
    fi
    if grep -q "OPENROUTER_API_KEY=your_" .env 2>/dev/null || ! grep -q "OPENROUTER_API_KEY=" .env; then
        echo "⚠️  OPENROUTER_API_KEY not configured in .env"
    fi
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
if command -v uv &> /dev/null; then
    echo "Using uv for fast installation..."
    
    # Backend dependencies (main project)
    if [ -f backend/requirements.txt ]; then
        echo "Installing backend dependencies..."
        cd backend && uv pip install -r requirements.txt && cd ..
    else
        echo "⚠️  Backend requirements.txt not found, installing core dependencies..."
        uv pip install fastapi uvicorn sqlalchemy chromadb sentence-transformers requests python-multipart python-jose[cryptography] passlib[bcrypt] pydantic python-dotenv
    fi
    
    # Deep researcher dependencies (if directory exists)
    if [ -d backend/multiplatform_deep_researcher ]; then
        if [ -f backend/multiplatform_deep_researcher/requirements.txt ]; then
            echo "Installing deep researcher dependencies..."
            cd backend/multiplatform_deep_researcher && uv pip install -r requirements.txt && cd ../..
        else
            echo "⚠️  Deep researcher requirements.txt not found, skipping..."
        fi
    fi
    
    # Install frontend dependencies
    if [ -d frontend ] && [ -f frontend/package.json ]; then
        echo "Installing frontend dependencies..."
        cd frontend && npm install && cd ..
    else
        echo "⚠️  Frontend package.json not found, skipping..."
    fi
    
else
    echo "❌ 'uv' not found. Please install uv first:"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo "   Then re-run this script"
    exit 1
fi

echo ""
echo "🎯 Next Steps:"
echo "1. Edit .env file with your API keys (LINKUP_API_KEY, OPENROUTER_API_KEY)"
echo "2. Run: ./dev.sh to start the application"
echo "3. Visit: http://localhost:3000 for the frontend"
echo "4. Visit: http://localhost:8000/health for backend status"
echo "5. Visit: http://localhost:8000/docs for API documentation"
echo ""
echo "🧪 To verify everything works:"
echo "   ./verify.sh"
echo ""
echo "🚀 Ready to start Lumen!"