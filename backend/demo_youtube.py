#!/usr/bin/env python3
"""
Demo script for YouTube + ChromaDB integration.
Shows how to fetch YouTube content and search it.
"""

import os

# Disable tokenizers parallelism warning
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

from pathlib import Path
from lumen.content_sync import ContentSyncPipeline


def demo_local_sync():
    """Demo: Sync local sample content to ChromaDB"""
    print("\n" + "="*70)
    print("DEMO 1: Sync Local Content")
    print("="*70)
    
    pipeline = ContentSyncPipeline()
    
    # Sync local content
    count = pipeline.sync_local_content()
    
    # Show stats
    pipeline.print_stats()


def demo_search():
    """Demo: Search content in ChromaDB"""
    print("\n" + "="*70)
    print("DEMO 2: Search Content")
    print("="*70)
    
    pipeline = ContentSyncPipeline()
    pipeline.sync_local_content()
    
    # Search examples
    queries = [
        "Learn Python programming",
        "Machine learning tutorial",
        "Meditation and relaxation",
    ]
    
    for query in queries:
        print(f"\n🔍 Searching for: '{query}'")
        results = pipeline.search(query, limit=3)
        
        for i, result in enumerate(results, 1):
            content = result['content']
            score = result['score']
            print(f"  {i}. {content.title}")
            print(f"     Score: {score:.2%} | Category: {content.category} | Mood: {content.mood.value}")


def demo_filtering():
    """Demo: Filter by category/difficulty"""
    print("\n" + "="*70)
    print("DEMO 3: Filter Content")
    print("="*70)
    
    pipeline = ContentSyncPipeline()
    pipeline.sync_local_content()
    
    # Filter by category
    print("\n📁 Python Programming content:")
    results = pipeline.chroma.search_by_filters(
        category="Programming",
        limit=5
    )
    for content in results:
        print(f"  - {content.title}")
    
    # Filter by difficulty
    print("\n🎯 Beginner content:")
    results = pipeline.chroma.search_by_filters(
        difficulty="beginner",
        limit=5
    )
    for content in results:
        print(f"  - {content.title}")
    
    # Filter by mood
    print("\n😊 Educational content:")
    results = pipeline.chroma.search_by_filters(
        mood="educational",
        limit=5
    )
    for content in results:
        print(f"  - {content.title}")


def demo_recommendations():
    """Demo: Get personalized recommendations"""
    print("\n" + "="*70)
    print("DEMO 4: Personalized Recommendations")
    print("="*70)
    
    pipeline = ContentSyncPipeline()
    pipeline.sync_local_content()
    
    # Different user scenarios
    scenarios = [
        {
            "name": "Energetic learner",
            "query": "programming",
            "energy": "high",
        },
        {
            "name": "Tired student",
            "query": "relaxation",
            "energy": "low",
        },
        {
            "name": "Curious explorer",
            "query": "machine learning",
            "energy": None,
        },
    ]
    
    for scenario in scenarios:
        print(f"\n👤 {scenario['name']}:")
        recs = pipeline.recommend_content(
            user_query=scenario['query'],
            user_energy=scenario['energy'],
            limit=3
        )
        
        for i, content in enumerate(recs, 1):
            print(f"  {i}. {content.title} ({content.difficulty.value})")


def demo_youtube_single():
    """Demo: Fetch a single YouTube video"""
    print("\n" + "="*70)
    print("DEMO 5: Fetch YouTube Video")
    print("="*70)
    
    pipeline = ContentSyncPipeline()
    
    # Try multiple videos - some may be unavailable
    video_urls = [
        ("https://www.youtube.com/watch?v=Qs_y0lTJAp0", "Python Tutorial for Beginners"),
        ("https://www.youtube.com/watch?v=3xUW1Do9zOs", "Learn Python Programming"),
    ]
    
    success = False
    for video_url, desc in video_urls:
        print(f"\nAttempt: {desc}")
        print(f"URL: {video_url}")
        if pipeline.fetch_and_sync_video(video_url):
            print("✅ Video fetched and synced!")
            pipeline.print_stats()
            success = True
            break
        else:
            print(f"⚠ Video unavailable, trying next...")
    
    if not success:
        print("\n📝 Note: YouTube fetching requires internet and video availability.")
        print("   Try adding videos from your own YouTube searches in the Streamlit app!")
        print("   Use: Sidebar → Add YouTube Content → Search Query")


def main():
    """Run all demos"""
    print("\n")
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║          LUMEN: YouTube + ChromaDB Integration Demo               ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    
    try:
        # Run demos
        demo_local_sync()
        demo_search()
        demo_filtering()
        demo_recommendations()
        
        # YouTube demo (may fail without internet)
        try:
            demo_youtube_single()
        except Exception as e:
            print(f"\n⚠ YouTube demo skipped: {e}")
            print("(This requires internet connection and YouTube access)")
        
        print("\n" + "="*70)
        print("✅ All demos completed!")
        print("="*70)
        print("\nNext steps:")
        print("1. Run the Streamlit app: streamlit run main.py")
        print("2. Use the sidebar to add YouTube content")
        print("3. Search and get recommendations!")
        print()
    
    except Exception as e:
        print(f"\n❌ Error running demos: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
