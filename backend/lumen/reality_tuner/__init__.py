from typing import List, Dict, Any
from lumen.ai_models import ai_manager
import random

class RealityTuner:
    """
    Reality Tuner
    --------------
    Uses AI Cross-Encoders to re-rank content based on User Cognitive State and Custom Weights.
    """

    def __init__(self, serendipity: float = 0.2):
        self.serendipity = serendipity

    def _construct_intent_query(self, twin_state: dict, preferences: dict = None) -> str:
        """
        Convert complex cognitive state and preferences into a multidimensional semantic query.
        """
        fatigue = twin_state.get("fatigue", 0.0)
        focus = twin_state.get("focus", 0.5)
        momentum = twin_state.get("learning_momentum", 0.5)
        
        # Base state intent
        if fatigue > 0.8:
            state_intent = "passive, relaxing, simple, soothing, entertainment"
        elif focus > 0.8:
            state_intent = "intense, technical, deep dive, academic, dense, professional"
        elif momentum > 0.7:
            state_intent = "progressive, challenging, next-level, advanced, ambitious"
        elif focus < 0.4:
            state_intent = "dynamic, short-form, engaging, surprising, energetic"
        else:
            state_intent = "informative, balanced, accessible"

        # Integrate preferences
        pref_intent = ""
        if preferences:
            categories = preferences.get("preferred_categories", [])
            goals = preferences.get("learning_goals", [])
            if categories:
                pref_intent += f" centered on {', '.join(categories)}"
            if goals:
                pref_intent += f" helping with {', '.join(goals)}"

        return f"{state_intent} {pref_intent}".strip()

    def rank_content(self, content_list: List[Dict[str, Any]], twin_state: dict, weights: dict = None) -> List[Dict[str, Any]]:
        """
        Re-rank content using AI Cross-Encoder and deep cognitive mapping.
        """
        if not content_list:
            return []
            
        weights = weights or {"serendipity": 0.2, "precision": 0.8, "complexity": 0.5}
        
        # 1. State-Aware Intent
        state_query = self._construct_intent_query(twin_state)
        
        # 2. Semantic Relevance
        pairs = []
        for item in content_list:
            # Enhanced content snippet for better semantic match
            snippet = item.get('description', '')[:400]
            title = item.get('title', '')
            cat = item.get('category', 'General')
            content_text = f"[{cat}] {title}: {snippet}"
            pairs.append([state_query, content_text])
            
        try:
            semantic_scores = ai_manager.rank_pairs(pairs)
        except Exception:
            semantic_scores = [0.5] * len(content_list)
            
        return self._apply_cognitive_weights(content_list, semantic_scores, twin_state, weights)

    def rank_content_fast(self, content_list: List[Dict[str, Any]], twin_state: dict, weights: dict = None) -> List[Dict[str, Any]]:
        """
        High-speed re-ranking without AI Cross-Encoder.
        Uses basic keyword matching and cognitive load filtering.
        """
        if not content_list:
            return []
            
        weights = weights or {"serendipity": 0.2, "precision": 0.8, "complexity": 0.5}
        
        # Simple heuristic semantic score based on raw keyword overlap
        state_query = self._construct_intent_query(twin_state).lower()
        query_words = set(state_query.split())
        
        heuristic_scores = []
        for item in content_list:
            content_text = f"{item.get('title', '')} {item.get('description', '')} {item.get('category', '')}".lower()
            overlap = len(query_words.intersection(set(content_text.split())))
            # Normalize score
            score = min(1.0, overlap / max(1.0, len(query_words)))
            heuristic_scores.append(score)
            
        return self._apply_cognitive_weights(content_list, heuristic_scores, twin_state, weights)

    def _apply_cognitive_weights(self, content_list: List[Dict[str, Any]], base_scores: List[float], twin_state: dict, weights: dict) -> List[Dict[str, Any]]:
        """Shared logic for cognitive weight application"""
        ranked_items = []
        
        p_w = weights.get("precision", 0.8)
        s_w = weights.get("serendipity", 0.2)
        c_w = weights.get("complexity", 0.5)
        
        dopamine = twin_state.get("dopamine", 0.5)
        momentum = twin_state.get("learning_momentum", 0.5)
        
        for item, b_score in zip(content_list, base_scores):
            # A) Base (Semantic or Heuristic)
            score = b_score * p_w
            
            # B) Dynamic Serendipity
            novelty_bias = (1.0 - dopamine) * s_w
            score += (random.random() * novelty_bias)
            
            # C) Complexity Alignment
            item_complexity = item.get("cognitive_load", 0.5)
            complexity_delta = 1.0 - abs(item_complexity - momentum)
            score += (complexity_delta * c_w * 0.3)
            
            # D) Narrative Bonus
            if item.get("source") == "linkup_search":
                score += 0.05
            
            ranked_items.append((score, item))
            
        ranked_items.sort(key=lambda x: x[0], reverse=True)
        return [item for score, item in ranked_items]
