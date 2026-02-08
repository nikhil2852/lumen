from abc import ABC, abstractmethod
from typing import Dict, Optional, List, Any
from lumen.models import ContentMetadata


class ContentProvider(ABC):
    """Abstract Base Class for all content providers"""

    @abstractmethod
    def can_handle(self, url: str) -> bool:
        """
        Return True if this provider can handle the given URL.

        Args:
            url: The URL to check

        Returns:
            bool: True if this provider can fetch content from the URL
        """
        pass

    @abstractmethod
    def fetch(self, url: str) -> Optional[ContentMetadata]:
        """
        Fetch content metadata from the given URL.

        Args:
            url: The URL to fetch content from

        Returns:
            ContentMetadata if successful, None if failed or cannot handle
        """
        pass

    @abstractmethod
    def search(
        self, query: str, max_results: int = 20, **kwargs
    ) -> List[ContentMetadata]:
        """
        Search for content provided by this provider.

        Args:
            query: Search query string
            max_results: Maximum number of results to return
            **kwargs: Additional provider-specific parameters

        Returns:
            List of ContentMetadata objects
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Return the name of this provider.

        Returns:
            str: Human-readable provider name
        """
        pass

    @property
    def priority(self) -> int:
        """
        Return the priority of this provider for URL handling (higher = higher priority).
        Override in subclasses if custom priority is needed.

        Returns:
            int: Priority level (default: 1)
        """
        return 1

    def get_provider_info(self) -> Dict[str, Any]:
        """
        Get information about this provider.

        Returns:
            Dict containing provider metadata
        """
        return {
            "name": self.name,
            "priority": self.priority,
            "supports_search": hasattr(self, "search"),
            "supports_fetch": hasattr(self, "fetch"),
            "type": self.__class__.__name__,
        }

    def validate_url(self, url: str) -> bool:
        """
        Basic URL validation helper.

        Args:
            url: URL to validate

        Returns:
            bool: True if URL appears valid
        """
        return url.startswith(("http://", "https://")) and "." in url

    def sanitize_query(self, query: str) -> str:
        """
        Sanitize search query before processing.

        Args:
            query: Raw search query

        Returns:
            str: Sanitized query
        """
        # Basic sanitization - override in subclasses for provider-specific needs
        return query.strip()[:200]  # Limit query length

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
