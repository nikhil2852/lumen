import sys
import os
import asyncio
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

# Add the researcher directory to path so we can import flow
RESEARCHER_DIR = Path(__file__).parent.parent / "multiplatform_deep_researcher"
sys.path.append(str(RESEARCHER_DIR))

try:
    from flow import DeepResearchFlow, SpecialistOutput
except ImportError:
    # Fallback if pathing is weird in some envs
    DeepResearchFlow = None
    SpecialistOutput = None

from lumen.models import ContentMetadata, ContentType, ContentMood, DifficultyLevel
from lumen.ai_models import ai_manager

class ResearcherAdapter:
    """
    Bridges the agentic DeepResearchFlow with Lumen's content system.
    """
    
    def __init__(self):
        self.ai = ai_manager

    async def perform_deep_search(self, query: str) -> List[ContentMetadata]:
        """
        Executes the DeepResearchFlow and converts results to Lumen cards.
        """
        if not DeepResearchFlow:
            print("ResearcherAdapter: DeepResearchFlow not found.")
            return []

        try:
            # 1. Initialize and kickoff the flow
            flow = DeepResearchFlow()
            flow.state.query = query
            
            # 2. Run the asynchronous flow
            await flow.kickoff_async()
            
            # 3. Harvest results from the now-persisted state
            results = []
            for item in flow.state.specialist_results:
                metadata = self.map_specialist_to_metadata(item, query)
                if metadata:
                    results.append(metadata)
            
            return results
            
        except Exception as e:
            print(f"Deep Search Failed: {e}")
            return []

    def map_specialist_to_metadata(self, item: Any, original_query: str) -> Optional[ContentMetadata]:
        """Converts SpecialistOutput to Lumen ContentMetadata"""
        # 1. Map Platform to Type
        type_map = {
            "instagram": ContentType.VIDEO,
            "linkedin": ContentType.BLOG,
            "youtube": ContentType.VIDEO,
            "x": ContentType.ARTICLE,
            "web": ContentType.ARTICLE
        }
        
        ctype = type_map.get(item.platform, ContentType.ARTICLE)
        
        # 2. Synthesize Title & Description (The summary might be long)
        snippet = item.summary[:200] + "..." if len(item.summary) > 200 else item.summary
        title = f"Insight on {original_query} ({item.platform.capitalize()})"
        
        # Try to extract a better title from metadata if available
        if item.metadata and "title" in item.metadata:
            title = item.metadata["title"]

        # 3. Determine Mood & Category (AI-assisted)
        categories = ["Technology", "Philosophy", "Science", "Education", "Lifestyle", "Arts"]
        moods = ["educational", "inspiring", "entertaining", "calming", "intense"]
        
        text_for_ai = f"{title} {snippet}"
        cat_scores = self.ai.classify_content(text_for_ai, categories)
        mood_scores = self.ai.classify_content(text_for_ai, moods)

        # 4. Thumbnail Fallbacks
        thumb_map = {
            "instagram": "https://images.unsplash.com/photo-1611262588024-d12430b98920?w=800",
            "linkedin": "https://images.unsplash.com/photo-1616469829581-73993eb86b02?w=800",
            "x": "https://images.unsplash.com/photo-1611605698335-8b1569810432?w=800",
            "web": "https://images.unsplash.com/photo-1432821596592-e2c18b78144f?w=800"
        }

        return ContentMetadata(
            id=str(uuid.uuid5(uuid.NAMESPACE_URL, item.url)),
            title=title,
            description=snippet,
            content_type=ctype,
            category=max(cat_scores, key=cat_scores.get),
            mood=max(mood_scores, key=mood_scores.get),
            difficulty=DifficultyLevel.INTERMEDIATE,
            url=item.url,
            thumbnail_url=thumb_map.get(item.platform),
            source=f"agentic_{item.platform}",
            is_synthetic=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
