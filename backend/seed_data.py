
"""
Seed the database with some initial AI content so the search works immediately.
"""
from lumen.content_sync import ContentSyncPipeline
import sys

def seed():
    print("🌱 Seeding Database with AI Content...")
    pipeline = ContentSyncPipeline()
    
    urls = [
        "https://www.youtube.com/watch?v=Sal78SpUPNQ", # Andrej Karpathy - LLMs
        "https://www.youtube.com/watch?v=zjkBMFhNj_g", # Intro to Large Language Models
        "https://www.youtube.com/watch?v=jkrNMKz9pWU", # Genesis of ChatGPT
        "https://www.youtube.com/watch?v=Yf1o072pYHI", # LangChain Explanation
    ]
    
    for url in urls:
        try:
            pipeline.fetch_and_sync_url(url)
            print(f"✅ Synced: {url}")
        except Exception as e:
            print(f"❌ Failed: {url} - {e}")

    print("✨ Seeding Complete!")

if __name__ == "__main__":
    seed()
