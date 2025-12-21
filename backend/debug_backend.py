
import sys
import traceback
from pathlib import Path

# Add backend dir to sys.path
sys.path.append(str(Path(__file__).parent))

try:
    print("1. Testing Imports...")
    from lumen.ai_models import ai_manager
    from lumen.reality_tuner import RealityTuner
    from lumen.chroma_manager import ChromaDBManager
    print("   Imports successful.")
    
    print("\n2. Testing AI Model Loading (Lazy)...")
    # This triggers the lazy load
    print("   Loading CrossEncoder...")
    _ = ai_manager.cross_encoder
    print("   Loading Classifier...")
    _ = ai_manager.classifier
    print("   Models loaded.")

    print("\n3. Testing ChromaDB...")
    chroma = ChromaDBManager(persist_dir=Path(__file__).parent / "chroma_db")
    results = chroma.search_semantic("AI Agents", limit=2)
    print(f"   Chroma Search returned {len(results)} results.")
    
    print("\n4. Testing Reality Tuner...")
    tuner = RealityTuner()
    twin_state = {"fatigue": 0.8, "focus": 0.2} # Tired user
    
    # Mock content if chroma empty
    if not results:
        results = [
            {"title": "Relaxing Ocean", "description": "Calm waves sound for sleep.", "id": "1", "metadata": {}},
            {"title": "Advanced Calculus", "description": "Hard math problems.", "id": "2", "metadata": {}}
        ]
        # Extract content dicts if they are wrapped in chromadb results
        # Assuming chroma search returns list of dicts with 'metadata' or 'content' key
    
    # Reality tuner needs list of dicts with title/description
    # Adjust based on what chroma returns
    content_list = []
    for r in results:
        # Normalize structure for tuner
        c = r.get('content', r)
        if isinstance(c, dict):
             content_list.append(c)
        else:
             content_list.append({"title": "Unknown", "description": "No desc"})

    ranked = tuner.rank_content(content_list, twin_state)
    print("   Ranking successful.")
    print(f"   Top result: {ranked[0].get('title')} (Should be 'Relaxing' if fatigue is high)")

    print("\n✅ BACKEND CHECK PASSED")

except Exception as e:
    print("\n❌ BACKEND CHECK FAILED")
    traceback.print_exc()
