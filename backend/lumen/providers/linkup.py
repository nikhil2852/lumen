import os
import uuid
import requests
from typing import List, Dict, Optional, Any
from datetime import datetime
from .base import ContentProvider
from lumen.models import ContentMetadata, ContentType, ContentMood, DifficultyLevel
from lumen.ai_models import ai_manager


class LinkupProvider(ContentProvider):
    """
    Provider for Linkup API - Unified Internet Search.
    Documentation: https://docs.linkup.so/pages/documentation/api-reference
    """

    def __init__(self):
        # Load .env from project root to ensure consistency
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        env_path = os.path.join(project_root, ".env")
        if os.path.exists(env_path):
            from dotenv import load_dotenv

            load_dotenv(env_path)

        self.api_key = os.getenv("LINKUP_API_KEY")
        self.base_url = "https://api.linkup.so/v1/search"
        self.ai = ai_manager

    @property
    def name(self) -> str:
        return "Linkup"

    def can_handle(self, url: str) -> bool:
        """Linkup doesn't handle specific URLs as a primary fetcher in this context yet"""
        return False

    def fetch(self, url: str) -> Optional[ContentMetadata]:
        """Not implemented for direct URL fetch yet"""
        return None

    def search(
        self, query: str, max_results: int = 15, depth: str = "deep"
    ) -> List[ContentMetadata]:
        """
        Search the internet using Linkup.
        """
        if not self.api_key:
            print(
                "⚠️ LINKUP_API_KEY NOT FOUND IN ENVIRONMENT - Please set up your .env file"
            )
            print(
                "💡 Get your API key from: https://docs.linkup.so/pages/documentation/api-reference"
            )
            print("🔧 Run: ./setup.sh to configure your environment")
            # Return fallback mock result to prevent system failure
            return [self._create_fallback_result(query)]

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "q": query,
            "depth": "standard",  # rapid was causing 400
            "outputType": "searchResults",
            "maxResults": min(max_results, 6),
        }

        try:
            # Tight 5s timeout for discovery
            response = requests.post(
                self.base_url, headers=headers, json=payload, timeout=5
            )
            response.raise_for_status()
            raw_items = response.json().get("results", [])

            if not raw_items:
                return []

            # 1. Prepare texts for batch classification
            texts = [
                f"{item.get('name', '')} {item.get('content', '')[:300]}"
                for item in raw_items
            ]

            # 2. Batch Classification for Categories and Moods
            categories = [
                "Technology",
                "Philosophy",
                "Science",
                "Education",
                "Lifestyle",
                "Arts",
                "Finance",
                "Wellness",
            ]
            moods = ["educational", "inspiring", "entertaining", "calming", "intense"]

            cat_results = self.ai.classify_batch(texts, categories)
            mood_results = self.ai.classify_batch(texts, moods)

            # 3. Map results
            results = []
            for i, item in enumerate(raw_items):
                results.append(
                    self._map_to_metadata(item, query, cat_results[i], mood_results[i])
                )

            return results
        except Exception as e:
            print(f"Linkup Search Failed: {e}")
            return []

    def _map_to_metadata(
        self,
        item: Dict[str, Any],
        original_query: str,
        cat_scores: Dict[str, float],
        mood_scores: Dict[str, float],
    ) -> ContentMetadata:
        """Converts Linkup result to Lumen ContentMetadata"""

        url = item.get("url", f"https://linkup.so/results/{uuid.uuid4()}")
        title = item.get("name", "Untitled Academic Insight")
        content = item.get("content", "")

        # 1. Keyword Heuristics for Category (Fast Path)
        category = None
        text_lower = f"{title} {content}".lower()

        heuristics = {
            "Science": [
                "science",
                "physics",
                "biology",
                "research",
                "arxiv",
                "paper",
                "study",
            ],
            "Philosophy": [
                "philosophy",
                "ethics",
                "stoic",
                "meaning",
                "existence",
                "logic",
            ],
            "Finance": [
                "finance",
                "crypto",
                "stock",
                "market",
                "economy",
                "money",
                "invest",
            ],
            "Wellness": [
                "health",
                "meditation",
                "wellness",
                "fitness",
                "sleep",
                "mindfulness",
            ],
            "Education": [
                "learn",
                "tutorial",
                "guide",
                "how to",
                "course",
                "education",
            ],
            "Arts": ["art", "design", "creative", "gallery", "music", "culture"],
        }

        for cat, keywords in heuristics.items():
            if any(k in text_lower for k in keywords):
                category = cat
                break

        if not category:
            if cat_scores:
                best_cat = max(cat_scores.items(), key=lambda x: x[1] or 0)
                category = best_cat[0]
            else:
                category = "Education"

        # 2. Keyword Heuristics for Mood
        mood = None
        mood_heuristics = {
            "intense": ["breaking", "urgent", "extreme", "intense", "danger"],
            "inspiring": ["inspiring", "motivation", "success", "future", "visionary"],
            "calming": ["calm", "relax", "meditate", "peace", "soft"],
            "entertaining": ["fun", "game", "movie", "entertainment", "comedy"],
        }

        for m, keywords in mood_heuristics.items():
            if any(k in text_lower for k in keywords):
                mood = m
                break

        if not mood:
            if mood_scores:
                best_mood = max(mood_scores.items(), key=lambda x: x[1] or 0)
                mood = best_mood[0]
            else:
                mood = "educational"

        # Determine content type
        ctype = ContentType.ARTICLE
        url_lower = url.lower()
        if "substack.com" in url_lower or "medium.com" in url_lower:
            ctype = ContentType.BLOG
        elif "arxiv.org" in url_lower or "researchgate.net" in url_lower:
            ctype = ContentType.ARTICLE

        # Difficulty heuristics
        difficulty = DifficultyLevel.INTERMEDIATE
        if len(content) > 3000 or any(
            x in text_lower
            for x in ["technical", "abstract", "methodology", "mathematical"]
        ):
            difficulty = DifficultyLevel.ADVANCED
        elif len(content) < 500:
            difficulty = DifficultyLevel.BEGINNER

        # Thumbnail fallbacks based on category
        thumb_map = {
            "Technology": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=800",
            "Philosophy": "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=800",
            "Science": "https://images.unsplash.com/photo-1532094349884-543bc11b234d?w=800",
            "Education": "https://images.unsplash.com/photo-1497633762265-9d179a990aa6?w=800",
            "Lifestyle": "https://images.unsplash.com/photo-1499750310107-5fef28a66643?w=800",
            "Arts": "https://images.unsplash.com/photo-1501472312651-726afe119ff1?w=800",
            "Finance": "https://images.unsplash.com/photo-1611974714024-463e26f54c93?w=800",
            "Wellness": "https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=800",
        }

        return ContentMetadata(
            id=str(uuid.uuid5(uuid.NAMESPACE_URL, url)),
            title=title,
            description=content[:300] + "..." if len(content) > 300 else content,
            content_type=ctype,
            duration_minutes=10,  # Default duration
            quality_rating=3.5,  # Default quality
            creator="Linkup Search",  # Default creator
            category=category,
            mood=mood,
            difficulty=difficulty,
            url=url,
            thumbnail_url=thumb_map.get(
                category,
                "https://images.unsplash.com/photo-1432821596592-e2c18b78144f?w=800",
            ),
            source="linkup_search",
            is_synthetic=True,
            engagement_score=0.7,
            cognitive_load=0.6 if difficulty == DifficultyLevel.ADVANCED else 0.4,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

    def _create_fallback_result(self, query: str) -> ContentMetadata:
        """Create a helpful fallback result when API is unavailable"""
        fallback_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"fallback_{query}"))

        return ContentMetadata(
            id=fallback_id,
            title=f"Setup Required: {query}",
            description="⚠️ Internet search requires API key setup. Please run ./setup.sh to configure LINKUP_API_KEY for real search results.",
            content_type=ContentType.ARTICLE,
            duration_minutes=5,
            quality_rating=2.0,
            creator="Lumen Setup Assistant",
            category="Education",
            mood=ContentMood.EDUCATIONAL,
            difficulty=DifficultyLevel.BEGINNER,
            url="https://docs.linkup.so/pages/documentation/api-reference",
            thumbnail_url="https://images.unsplash.com/photo-1497633762265-9d179a990aa6?w=800",
            source="setup_reminder",
            is_synthetic=True,
            engagement_score=0.1,
            cognitive_load=0.2,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
