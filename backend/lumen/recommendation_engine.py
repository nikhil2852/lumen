
import asyncio
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from lumen.database import UserInteraction, User
from lumen.internet_search import InternetSearchEngine
from lumen.chroma_manager import ChromaDBManager
from lumen.reality_tuner import RealityTuner
from lumen.models import ContentMetadata

class RecommendationEngine:
    """
    Proactive Recommendation Engine
    -------------------------------
    Synthesizes a personalized feed based on:
    1. Interaction History (Searches, Clicks, Completes)
    2. Explicit Preferences (Categories, Goals)
    3. Cognitive State (Fatigue, Focus, Dopamine)
    4. Reality Tuner Weights (Serendipity vs Precision)
    """

    def __init__(self, search_engine: InternetSearchEngine, chroma: ChromaDBManager, tuner: RealityTuner):
        self.search = search_engine
        self.chroma = chroma
        self.tuner = tuner

    def log_interaction(self, db: Session, user_id: str, interaction_type: str, content_id: Optional[str] = None, query: Optional[str] = None, metadata: Dict[str, Any] = None):
        """Persist a user interaction to the database for future learning."""
        try:
            interaction = UserInteraction(
                user_id=user_id,
                interaction_type=interaction_type,
                content_id=content_id,
                query=query,
                metadata_json=metadata or {}
            )
            db.add(interaction)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"Failed to log interaction: {e}")

    async def get_personalized_recommendations(self, db: Session, user_id: str, twin_state: Dict[str, Any], limit: int = 15) -> List[Dict[str, Any]]:
        """
        Synthesize the 'Infinite Feed' for the user.
        """
        # 1. Analyze Interests from History
        top_queries = self._get_recent_top_queries(db, user_id, limit=3)
        top_categories = self._get_recent_top_categories(db, user_id, limit=2)
        
        # 2. Collect Candidate Pool (High Speed Mode)
        candidate_tasks = []
        
        # Only one internet search source per request to keep it snappy
        if top_queries:
            # We only use Linkup for speed, YouTube is too slow for real-time discovery
            candidate_tasks.append(self.search._fetch_web_results(top_queries[0], max_res=6))
        elif top_categories:
            candidate_tasks.append(self.search._fetch_web_results(top_categories[0], max_res=5))
            
        # C) Local Chroma content based on top category (fastest)
        local_candidates = []
        if top_categories:
            local_candidates.extend(self.chroma.search_by_filters(category=top_categories[0], limit=5))
            
        # 3. Resolve Internet Search Tasks
        results_groups = await asyncio.gather(*candidate_tasks)
        
        # 4. Flatten and Merge
        all_candidates = []
        for group in results_groups:
            all_candidates.extend([res.model_dump() for res in group])
        
        all_candidates.extend([res.model_dump() for res in local_candidates])
        
        # 5. Deduplicate
        seen_urls = set()
        unique_candidates = []
        for item in all_candidates:
            if item['url'] not in seen_urls:
                unique_candidates.append(item)
                seen_urls.add(item['url'])
                
        # Fetch user weights if available
        user = db.query(User).filter(User.id == user_id).first()
        user_weights = user.weights if user else None

        # 6. Rank via RealityTuner (Fast Heuristic Path)
        # Skip AI Cross-Encoding for the initial discovery feed to stay sub-5s
        # RealityTuner will still filter by cognitive load, but skip semantic pairs
        ranked_results = self.tuner.rank_content_fast(
            content_list=unique_candidates,
            twin_state=twin_state,
            weights=user_weights
        )
        
        return ranked_results[:limit]

    def _get_recent_top_queries(self, db: Session, user_id: str, limit: int = 3) -> List[str]:
        """Extract most frequent search terms from history."""
        results = (
            db.query(UserInteraction.query)
            .filter(UserInteraction.user_id == user_id, UserInteraction.interaction_type == "search")
            .filter(UserInteraction.query != None)
            .group_by(UserInteraction.query)
            .order_by(func.count(UserInteraction.id).desc())
            .limit(limit)
            .all()
        )
        return [r[0] for r in results]

    def _get_recent_top_categories(self, db: Session, user_id: str, limit: int = 2) -> List[str]:
        """Extract most interacted categories from clicked content."""
        # This requires metadata to be stored in UserInteraction or to join with Chroma
        # For simplicity, let's assume metadata_json has it or fallback to user preferences
        user = db.query(User).filter(User.id == user_id).first()
        if user and user.preferred_categories:
            return user.preferred_categories[:limit]
        return ["Technology", "Science"] # Fallback
