
from abc import ABC, abstractmethod
from typing import Dict, Optional, List
from lumen.models import ContentMetadata

class ContentProvider(ABC):
    """Abstract Base Class for all content providers"""

    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """Return True if this provider can handle the given URL"""
        pass

    @abstractmethod
    def fetch(self, url: str) -> Optional[ContentMetadata]:
        """Fetch content metadata from the URL"""
        pass

    @abstractmethod
    def search(self, query: str, max_results: int = 20) -> List[ContentMetadata]:
        """Search for content provided by this provider"""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the name of the provider"""
        pass
