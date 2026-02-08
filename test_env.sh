#!/bin/bash

# Environment Consistency Test
echo "🧪 Testing Environment Variable Loading..."

echo "1. Testing .env file location..."
if [ -f .env ]; then
    echo "✅ .env exists in project root"
    echo "📍 Path: $(pwd)/.env"
else
    echo "❌ .env not found in project root"
    exit 1
fi

echo ""
echo "2. Testing OPENROUTER_API_KEY..."
OPENROUTER_KEY=$(grep "OPENROUTER_API_KEY=" .env 2>/dev/null || echo "")
if [ ! -z "$OPENROUTER_KEY" ] && [ "$OPENROUTER_KEY" != "OPENROUTER_API_KEY=" ]; then
    echo "✅ OPENROUTER_API_KEY configured"
else
    echo "❌ OPENROUTER_API_KEY not configured"
fi

echo ""
echo "3. Testing LINKUP_API_KEY..."
LINKUP_KEY=$(grep "LINKUP_API_KEY=" .env 2>/dev/null || echo "")
if [ ! -z "$LINKUP_KEY" ] && [ "$LINKUP_KEY" != "LINKUP_API_KEY=" ]; then
    echo "✅ LINKUP_API_KEY configured"
else
    echo "❌ LINKUP_API_KEY not configured"
fi

echo ""
echo "4. Testing Deep Research Flow Environment Loading..."
cd backend && uv run python -c "
import os
from dotenv import load_dotenv

# Load from project root like we do in the app
project_root = os.path.dirname(os.getcwd())
env_path = os.path.join(project_root, '.env')
load_dotenv(env_path)

openrouter_key = os.getenv('OPENROUTER_API_KEY')
linkup_key = os.getenv('LINKUP_API_KEY')

if openrouter_key and openrouter_key.startswith('sk-or-v1'):
    print(f'✅ OPENROUTER_API_KEY loaded correctly: {openrouter_key[:15]}...')
else:
    print('❌ OPENROUTER_API_KEY not loaded correctly')

if linkup_key and linkup_key != 'your_linkup_api_key_here':
    print(f'✅ LINKUP_API_KEY loaded correctly: {linkup_key[:15]}...')
else:
    print('❌ LINKUP_API_KEY not loaded correctly')
"

echo ""
echo "🎯 Environment Test Complete!"