
"""
Inject mock AI content directly into ChromaDB to bypass YouTube fetch errors.
"""
from lumen.chroma_manager import ChromaDBManager
from lumen.models import ContentMetadata
from datetime import datetime

from pathlib import Path

def seed_mocks():
    print("🌱 Injecting Mock AI Content...")
    # Matches backend/main.py path
    persist_dir = Path("./chroma_db") 
    chroma = ChromaDBManager(persist_dir=persist_dir)
    
    mock_items = [
        ContentMetadata(
            id="mock_1",
            title="The Future of AI Agents",
            description="A deep dive into autonomous AI agents, LLMs, and how they will transform the workforce. Covers AutoGPT, BabyAGI, and LangChain.",
            url="https://youtube.com/watch?v=mock1",
            provider="Mock",
            content_type="video",
            category="Technology",
            published_at=datetime.now(),
            tags=["AI", "Agents", "Future"],
            mood="inspiring",
            difficulty="intermediate"
        ),
        ContentMetadata(
            id="mock_2",
            title="Building Your First Neural Network",
            description="Step by step tutorial on creating a simple neural network from scratch using Python and PyTorch.",
            url="https://youtube.com/watch?v=mock2",
            provider="Mock",
            content_type="video",
            category="Coding",
            published_at=datetime.now(),
            tags=["Coding", "Tutorial", "AI"],
            mood="educational",
            difficulty="beginner"
        ),
        ContentMetadata(
            id="mock_3",
            title="Relaxing Lo-Fi for Coding",
            description="Focus music for deep work and programming sessions. No lyrics, just vibes.",
            url="https://youtube.com/watch?v=mock3",
            provider="Mock",
            content_type="video",
            category="Music",
            published_at=datetime.now(),
            tags=["Music", "Focus"],
            mood="calming",
            difficulty="beginner"
        ),
        ContentMetadata(
            id="mock_4",
            title="Advanced RAG Techniques",
            description="Retrieval Augmented Generation patterns for production LLM applications. Vector DBs, Hybrid Search, and Re-ranking.",
            url="https://youtube.com/watch?v=mock4",
            provider="Mock",
            content_type="video",
            category="Technology",
            published_at=datetime.now(),
            tags=["RAG", "LLM", "Advanced"],
            mood="educational",
            difficulty="advanced"
        )
    ]
    
    for item in mock_items:
        try:
            chroma.add_content(item)
            print(f"✅ Added: {item.title}")
        except Exception as e:
            print(f"❌ Failed: {item.title} - {e}")

    print("✨ Mock Seeding Complete!")

if __name__ == "__main__":
    seed_mocks()
