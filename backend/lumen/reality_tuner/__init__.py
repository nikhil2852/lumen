
from typing import List, Dict, Any
from lumen.ai_models import ai_manager

class RealityTuner:
    """
    Reality Tuner
    --------------
    Uses AI Cross-Encoders to re-rank content based on User Cognitive State.
    """

    def __init__(self, serendipity: float = 0.2):
        self.serendipity = serendipity

    def _construct_intent_query(self, twin_state: dict) -> str:
        """
        Convert cognitive state into a semantic query string.
        """
        fatigue = twin_state.get("fatigue", 0.0)
        focus = twin_state.get("focus", 0.5)
        
        # Heuristic mapping of state -> natural language intent
        if fatigue > 0.7:
            return "relaxing, low cognitive load, soothing, simple, entertainment"
        elif focus > 0.7:
            return "highly technical, educational, dense, complex, detailed, learning"
        elif focus < 0.3:
            return "short, easy to digest, stimulating, engaging, high energy"
        else:
            return "balanced, general interest, intermediate difficulty"

    def rank_content(self, content_list: List[Dict[str, Any]], twin_state: dict) -> List[Dict[str, Any]]:
        """
        re-rank content using AI Cross-Encoder.
        
        Args:
            content_list: List of content dicts (must have 'title', 'description')
            twin_state: Digital Twin snapshot
            
        Returns:
            Re-ranked list
        """
        if not content_list:
            return []
            
        # 1. Generate Intent Query regarding current state
        state_query = self._construct_intent_query(twin_state)
        
        # 2. Prepare pairs for Cross-Encoder: (Intent, Content Representation)
        pairs = []
        for item in content_list:
            # Combine title and description for best context
            content_text = f"{item.get('title', '')} {item.get('description', '')[:200]}"
            pairs.append([state_query, content_text])
            
        # 3. Get Scores
        try:
            scores = ai_manager.rank_pairs(pairs)
        except Exception as e:
            print(f"Warning: AI Ranking failed ({e}), falling back to simple sort")
            # Fallback based on simple difficulty matching
            return content_list 
            
        # 4. Attach scores and sort
        ranked_items = []
        for item, score in zip(content_list, scores):
            # Boost score with serendipity (random noise/novelty could be added here)
            # For now, just use the raw relevance to the state
            ranked_items.append((score, item))
            
        # Sort descending by score
        ranked_items.sort(key=lambda x: x[0], reverse=True)
        
        # Return just the items
        return [item for score, item in ranked_items]

