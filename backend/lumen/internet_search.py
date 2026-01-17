import asyncio
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from lumen.models import ContentMetadata, ContentType, ContentMood, DifficultyLevel
from lumen.ai_models import ai_manager

class InternetSearchEngine:
    """
    Engine for fetching and synthesizing live internet results.
    Bridges live web data with Lumen's cognitive architecture.
    """
    
    def __init__(self):
        self.ai = ai_manager
        from lumen.researcher_adapter import ResearcherAdapter
        from lumen.providers.linkup import LinkupProvider
        from lumen.providers.youtube import YouTubeProvider
        
        self.researcher = ResearcherAdapter()
        self.linkup = LinkupProvider()
        self.yt = YouTubeProvider()

    async def search(self, query: str, limit: int = 15, deep_research: bool = False) -> List[ContentMetadata]:
        """
        Perform a live internet search and synthesize cognitive metadata.
        Orchestrates YouTube fetching, Linkup web discovery, and optionally Agentic Deep Research.
        """
        # 1. Prepare parallel search tasks
        tasks = [
            self._fetch_yt_results(query, limit // 3),  # Fewer YT results for speed
            self._fetch_web_results(query, limit)
        ]
        
        # 2. Add Deep Research only if requested
        if deep_research:
            tasks.append(self.researcher.perform_deep_search(query))
        
        results_groups = await asyncio.gather(*tasks)
        
        # 3. Harvest results
        yt_results = results_groups[0]
        web_results = results_groups[1]
        agentic_results = results_groups[2] if len(results_groups) > 2 else []
        
        # 4. Merge and interleave for variety
        # Prioritize agentic results if available, then interleave YT and Web
        all_results = agentic_results
        
        # Simple interleaving
        max_len = max(len(yt_results), len(web_results))
        for i in range(max_len):
            if i < len(web_results):
                all_results.append(web_results[i])
            if i < len(yt_results):
                all_results.append(yt_results[i])
        
        # 5. Deduplicate by URL
        unique_results = []
        seen_urls = set()
        for res in all_results:
            if res.url not in seen_urls:
                unique_results.append(res)
                seen_urls.add(res.url)

        return unique_results[:limit]

    async def _fetch_yt_results(self, query: str, max_res: int) -> List[ContentMetadata]:
        """Helper to fetch and label YT results"""
        try:
            yt_results = self.yt.search(query, max_results=max_res)
            for res in yt_results:
                res.source = "internet_search_youtube"
            return yt_results
        except Exception as e:
            print(f"YouTube Search Failed: {e}")
            return []

    async def _fetch_web_results(self, query: str, max_res: int) -> List[ContentMetadata]:
        """Helper to fetch and label Linkup web results"""
        try:
            # We run this in a thread since requests is synchronous
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(None, self.linkup.search, query, max_res)
            return results
        except Exception as e:
            print(f"Linkup Search Failed: {e}")
            return []
