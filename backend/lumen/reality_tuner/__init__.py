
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

    def _construct_intent_query(self, twin_state: dict, preferences: dict = None) -> str:
        """
        Convert cognitive state and preferences into a multidimensional semantic query.
        """
        fatigue = twin_state.get("fatigue", 0.0)
        focus = twin_state.get("focus", 0.5)
        
        # 1. State-based Intent
        state_intent = ""
        if fatigue > 0.7:
            state_intent = "relaxing, low cognitive load, soothing, simple, entertainment"
        elif focus > 0.7:
            state_intent = "highly technical, educational, dense, complex, detailed, learning"
        elif focus < 0.3:
            state_intent = "short, easy to digest, stimulating, engaging, high energy"
        else:
            state_intent = "balanced, general interest, intermediate difficulty"

        # 2. Preference-based Intent
        pref_intent = ""
        if preferences:
            categories = ", ".join(preferences.get("preferred_categories", []))
            goals = ", ".join(preferences.get("learning_goals", []))
            if categories:
                pref_intent += f" about {categories}"
            if goals:
                pref_intent += f" focusing on {goals}"

        return f"{state_intent} {pref_intent}".strip()

    def rank_content(self, content_list: List[Dict[str, Any]], twin_state: dict, preferences: dict = None) -> List[Dict[str, Any]]:
        """
        re-rank content using AI Cross-Encoder.
        
        Args:
            content_list: List of content dicts (must have 'title', 'description')
            twin_state: Digital Twin snapshot
            preferences: User profile preferences (optional)
            
        Returns:
            Re-ranked list
        """
        if not content_list:
            return []
            
        # 1. Generate Intent Query regarding current state AND preferences
        state_query = self._construct_intent_query(twin_state, preferences)
        
        # 2. Prepare pairs for Cross-Encoder: (Intent, Content Representation)
        pairs = []
        for item in content_list:
            # Combine title and description for best context
            content_text = f"{item.get('title', '')} {item.get('description', '')[:300]}"
            # We also add the category to the content text to help the cross-encoder match preferences
            if item.get('category'):
                content_text = f"[{item['category']}] {content_text}"
            pairs.append([state_query, content_text])
            
        # 3. Get Scores
        try:
            scores = ai_manager.rank_pairs(pairs)
        except Exception as e:
            print(f"Warning: AI Ranking failed ({e}), falling back to simple sort")
            # Fallback based on difficulty matching if possible
            return content_list 
            
        # 4. Attach scores and sort
        ranked_items = []
        for item, score in zip(content_list, scores):
            # Boost score with serendipity (could add random weight here)
            ranked_items.append((score, item))
            
        # Sort descending by score
        ranked_items.sort(key=lambda x: x[0], reverse=True)
        
        # Return just the items
        return [item for score, item in ranked_items]

