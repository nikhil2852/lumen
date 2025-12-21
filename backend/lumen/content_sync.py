
"""
Data sync pipeline - Fetch from YouTube and sync to ChromaDB
"""

from typing import List, Optional
from pathlib import Path
import time

from lumen.registry import ProviderRegistry
from lumen.chroma_manager import ChromaDBManager
from lumen.models import ContentMetadata
from lumen.data import ContentDataManager


class ContentSyncPipeline:
    """Coordinate fetching content from various providers and syncing to ChromaDB"""
    
    def __init__(self, chroma_persist_dir: Path = None):
        """
        Initialize the sync pipeline.
        
        Args:
            chroma_persist_dir: Directory for ChromaDB persistence
        """
        self.registry = ProviderRegistry()
        self.chroma = ChromaDBManager(persist_dir=chroma_persist_dir)
        self.local_manager = ContentDataManager()
    
    # ========================================================================
    # FETCH & SYNC
    # ========================================================================
    
    def fetch_and_sync_url(self, url: str) -> bool:
        """
        Fetch content from any supported URL and add to ChromaDB.
        
        Args:
            url: Content URL
            
        Returns:
            True if successful
        """
        print(f"📥 Processing URL: {url}")
        
        # Find provider
        provider = self.registry.get_provider_for_url(url)
        if not provider:
            print(f"❌ No provider found for URL: {url}")
            return False
            
        print(f"   Using provider: {provider.name}")
        
        # Fetch content
        try:
            content = provider.fetch(url)
            if not content:
                print(f"❌ Failed to fetch content from {provider.name}")
                return False
        except Exception as e:
            print(f"❌ Error fetching content: {e}")
            return False
        
        # Enrich with AI
        self._enrich_content_with_ai(content)
        
        # Add to ChromaDB
        if self.chroma.add_content(content):
            print(f"✅ Synced: {content.title}")
            return True
        
        return False

    def _enrich_content_with_ai(self, content: ContentMetadata):
        """
        Use AI to infer mood, difficulty, and tags from content text.
        """
        from lumen.ai_models import ai_manager
        
        text_to_analyze = f"{content.title} {content.description[:500]}"
        
        # 1. Infer Mood
        mood_labels = ["educational", "inspirational", "relaxing", "entertaining"]
        mood_scores = ai_manager.classify_content(text_to_analyze, mood_labels)
        best_mood = max(mood_scores, key=mood_scores.get)
        
        # Map back to ContentMood enum (heuristic mapping)
        try:
            from lumen.models import ContentMood
            content.mood = ContentMood(best_mood)
        except:
             pass # Keep default

        # 2. Infer Difficulty
        diff_labels = ["beginner friendly", "intermediate", "advanced", "expert"]
        diff_scores = ai_manager.classify_content(text_to_analyze, diff_labels)
        best_diff = max(diff_scores, key=diff_scores.get)
        
        # Map to DifficultyLevel
        from lumen.models import DifficultyLevel
        if "beginner" in best_diff: content.difficulty = DifficultyLevel.BEGINNER
        elif "advanced" in best_diff: content.difficulty = DifficultyLevel.ADVANCED
        elif "expert" in best_diff: content.difficulty = DifficultyLevel.ADVANCED
        else: content.difficulty = DifficultyLevel.INTERMEDIATE

        print(f"   🤖 AI Analysis: Mood={content.mood.value}, Diff={content.difficulty.value}")

    # Deprecated wrapper for backward compatibility
    def fetch_and_sync_video(self, video_url: str) -> bool:
        """
        Fetch a single YouTube video and add to ChromaDB.
        
        Args:
            video_url: YouTube video URL or ID
            
        Returns:
            True if successful
        """
        print(f"⚠️  `fetch_and_sync_video` is deprecated. Use `fetch_and_sync_url` instead.")
        return self.fetch_and_sync_url(video_url)
    
    def fetch_and_sync_search(self, query: str, max_results: int = 20) -> int:
        """
        Search default provider (YouTube) and sync results.
        
        Args:
            query: Search query
            max_results: Maximum videos to fetch
            
        Returns:
            Number of videos synced
        """
        # Default to YouTube for search for now
        provider = self.registry.get_provider_by_name("YouTube")
        if not provider:
            print("❌ YouTube provider not available for search")
            return 0
            
        print(f"🔍 Searching {provider.name} for: '{query}'")
        
        try:
            # We know it's YouTubeProvider which has search, or any provider implementing search
            contents = provider.search(query, max_results)
            print(f"   Found {len(contents)} results")
            
            synced = 0
            for content in contents:
                self._enrich_content_with_ai(content)
                if self.chroma.add_content(content):
                    synced += 1
                    print(f"   ✓ {content.title[:50]}...")
                    time.sleep(0.1)
            
            print(f"✅ Synced {synced}/{len(contents)} items")
            return synced
            
        except Exception as e:
            print(f"   ⚠ Error searching: {e}")
            return 0
    
    def fetch_and_sync_channel(self, channel_url: str, max_videos: int = 50) -> int:
        """
        Fetch all videos from a channel and sync to ChromaDB.
        
        Args:
            channel_url: YouTube channel URL
            max_videos: Maximum videos to fetch
            
        Returns:
            Number of videos synced
        """
        print(f"📺 Fetching channel: {channel_url}")
        
        # Specific to YouTube, try to get specific provider
        provider = self.registry.get_provider_by_name("YouTube")
        if not provider:
            print("❌ YouTube provider not available for channel fetching")
            return 0
            
        try:
            # Assuming YouTubeProvider has a method to fetch channel videos
            contents = provider.fetch_channel_videos(channel_url, max_videos)
            print(f"   Found {len(contents)} videos")
            
            synced = 0
            for content in contents:
                self._enrich_content_with_ai(content)
                if self.chroma.add_content(content):
                    synced += 1
                    print(f"   ✓ {content.title[:50]}...")
                    time.sleep(0.1)
            
            print(f"✅ Synced {synced}/{len(contents)} videos")
            return synced
        except AttributeError:
            print(f"❌ YouTube provider does not support direct channel video fetching.")
            return 0
        except Exception as e:
            print(f"   ⚠ Error fetching channel: {e}")
            return 0

    def fetch_and_sync_playlist(self, playlist_url: str, max_videos: int = 100) -> int:
        """
        Fetch all videos from a playlist and sync to ChromaDB.
        
        Args:
            playlist_url: YouTube playlist URL
            max_videos: Maximum videos to fetch
            
        Returns:
            Number of videos synced
        """
        print(f"📋 Fetching playlist: {playlist_url}")
        
        # Specific to YouTube, catch-all provider check
        provider = self.registry.get_provider_by_name("YouTube")
        if not provider:
            print("❌ YouTube provider not available for playlist fetching")
            return 0
            
        try:
             # Assuming YouTubeProvider has a method to fetch playlist videos
            contents = provider.fetch_playlist_videos(playlist_url, max_videos)
            print(f"   Found {len(contents)} videos")
            
            synced = 0
            for content in contents:
                self._enrich_content_with_ai(content)
                if self.chroma.add_content(content):
                    synced += 1
                    print(f"   ✓ {content.title[:50]}...")
                    time.sleep(0.1)
            
            print(f"✅ Synced {synced}/{len(contents)} videos")
            return synced
        except AttributeError:
             print(f"❌ YouTube provider does not support direct playlist video fetching.")
             return 0
        except Exception as e:
            print(f"   ⚠ Error fetching playlist: {e}")
            return 0
    
    def sync_local_content(self) -> int:
        """Sync all local sample content to ChromaDB"""
        print("📦 Syncing local sample content...")
        
        from lumen.data_init import initialize_content_store
        local_manager = initialize_content_store()
        contents = local_manager.get_all()
        
        synced = self.chroma.add_batch(contents)
        return synced
    
    # ========================================================================
    # SEARCH
    # ========================================================================
    
    def search(self, query: str, limit: int = 10) -> List[dict]:
        """
        Search content in ChromaDB.
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of results with scores
        """
        return self.chroma.search_semantic(query, limit)
    
    def search_with_filters(self, 
                           query: str,
                           category: Optional[str] = None,
                           difficulty: Optional[str] = None,
                           mood: Optional[str] = None,
                           limit: int = 10) -> List[dict]:
        """Search with filters"""
        return self.chroma.search_hybrid(query, category, difficulty, mood, limit)
    
    def recommend_content(self, 
                         user_query: str,
                         user_mood: Optional[str] = None,
                         user_energy: Optional[str] = None,
                         limit: int = 5) -> List[ContentMetadata]:
        """
        Get personalized recommendations based on user state.
        
        Args:
            user_query: What user is looking for
            user_mood: Current mood (can be used to filter)
            user_energy: Energy level (affects difficulty selection)
            limit: Number of recommendations
            
        Returns:
            List of recommended content
        """
        # Adjust filters based on energy level
        difficulty_filter = None
        if user_energy == "low":
            difficulty_filter = "beginner"
        elif user_energy == "high":
            difficulty_filter = "advanced"
        
        # Search with context
        results = self.chroma.search_hybrid(
            query=user_query,
            difficulty=difficulty_filter,
            limit=limit * 2
        )
        
        # Extract content items
        recommendations = [r['content'] for r in results[:limit]]
        return recommendations
    
    # ========================================================================
    # STATS
    # ========================================================================
    
    def get_stats(self) -> dict:
        """Get database statistics"""
        return self.chroma.get_stats()
    
    def list_categories(self) -> List[str]:
        """Get list of categories"""
        return self.chroma.list_categories()
    
    def print_stats(self):
        """Print formatted statistics"""
        stats = self.get_stats()
        
        print("\n" + "="*70)
        print("CHROMADB STATISTICS")
        print("="*70)
        print(f"Total Items: {stats['total_items']}")
        print(f"Collection Count: {stats['collection_count']}")
        
        if stats['categories']:
            print("\nCategories:")
            for cat, count in sorted(stats['categories'].items(), key=lambda x: x[1], reverse=True):
                print(f"  {cat}: {count}")
        
        if stats['difficulties']:
            print("\nDifficulties:")
            for diff, count in stats['difficulties'].items():
                print(f"  {diff}: {count}")
        
        if stats['moods']:
            print("\nMoods:")
            for mood, count in stats['moods'].items():
                print(f"  {mood}: {count}")
        
        print("="*70 + "\n")
