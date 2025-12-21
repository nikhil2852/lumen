
from typing import List, Optional, Type
from lumen.providers.base import ContentProvider
from lumen.providers.youtube import YouTubeProvider

class ProviderRegistry:
    """Registry to manage and select content providers"""
    
    def __init__(self):
        self.providers: List[ContentProvider] = []
        self._register_default_providers()
    
    def _register_default_providers(self):
        """Register built-in providers"""
        try:
            self.register(YouTubeProvider())
        except Exception as e:
            print(f"⚠ Failed to register YouTubeProvider: {e}")

    def register(self, provider: ContentProvider):
        """Register a new provider instance"""
        self.providers.append(provider)
        print(f"✓ Registered provider: {provider.name}")

    def get_provider_for_url(self, url: str) -> Optional[ContentProvider]:
        """Find the first provider that can handle the URL"""
        for provider in self.providers:
            if provider.can_handle(url):
                return provider
        return None

    def get_provider_by_name(self, name: str) -> Optional[ContentProvider]:
        """Get provider by name"""
        for provider in self.providers:
            if provider.name.lower() == name.lower():
                return provider
        return None
