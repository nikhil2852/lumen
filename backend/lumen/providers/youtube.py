
from typing import Optional, List, Dict
import re
from .base import ContentProvider
from lumen.models import ContentMetadata
from lumen.youtube_fetcher import YouTubeContentFetcher

class YouTubeProvider(ContentProvider):
    """Provider for YouTube content"""
    
    def __init__(self):
        self.fetcher = YouTubeContentFetcher()

    @property
    def name(self) -> str:
        return "YouTube"

    def can_handle(self, url: str) -> bool:
        """Check if URL is a YouTube URL"""
        return self.fetcher._extract_video_id(url) is not None

    def fetch(self, url: str) -> Optional[ContentMetadata]:
        """Fetch video metadata"""
        raw_data = self.fetcher.fetch_video_metadata(url)
        if raw_data:
            return self.fetcher.convert_to_content_metadata(raw_data)
        return None

    def search(self, query: str, max_results: int = 20) -> List[ContentMetadata]:
        """Search YouTube"""
        raw_videos = self.fetcher.fetch_search_results(query, max_results)
        return self.fetcher.convert_batch_to_content_metadata(raw_videos)

    def fetch_channel_videos(self, channel_url: str, max_videos: int = 50) -> List[ContentMetadata]:
        """Fetch videos from a channel"""
        raw_videos = self.fetcher.fetch_channel_videos(channel_url, max_videos)
        return self.fetcher.convert_batch_to_content_metadata(raw_videos)

    def fetch_playlist_videos(self, playlist_url: str, max_videos: int = 50) -> List[ContentMetadata]:
        """Fetch videos from a playlist"""
        raw_videos = self.fetcher.fetch_playlist_videos(playlist_url, max_videos)
        return self.fetcher.convert_batch_to_content_metadata(raw_videos)
