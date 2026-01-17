
import sys
from typing import List, Dict, Any, Union
import functools

try:
    from transformers import pipeline
    from sentence_transformers import CrossEncoder
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False
    print("Example: transformers or sentence-transformers not installed.")

class AIModelManager:
    """
    Centralized manager for loading and serving AI models.
    Lazy loads models to avoid startup bottlenecks.
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AIModelManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self._classifier = None
        self._cross_encoder = None
        self._initialized = True
        
    @property
    def classifier(self):
        """Lazy load Zero-Shot Classifier for tagging/mood detection"""
        if not HF_AVAILABLE: return None
        if self._classifier is None:
            sys.stderr.write("🚀 Loading AI Classification Model (this may take a moment)...\n")
            # reduced model for speed, or "facebook/bart-large-mnli" for quality
            # "valhalla/distilbart-mnli-12-1" is faster
            self._classifier = pipeline(
                "zero-shot-classification", 
                model="valhalla/distilbart-mnli-12-1",
                device=-1 # CPU
            )
            sys.stderr.write("✅ AI Model Loaded\n")
        return self._classifier

    @property
    def cross_encoder(self):
        """Lazy load Cross-Encoder for search re-ranking"""
        if not HF_AVAILABLE: return None
        if self._cross_encoder is None:
            # Good balance of speed/performance
            self._cross_encoder = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
        return self._cross_encoder

    def classify_content(self, text: str, candidate_labels: List[str]) -> Dict[str, float]:
        """Classify text into given labels"""
        if not self.classifier:
            return {label: 1.0/len(candidate_labels) for label in candidate_labels}
            
        result = self.classifier(text, candidate_labels)
        return dict(zip(result['labels'], result['scores']))

    def classify_batch(self, texts: List[str], candidate_labels: List[str]) -> List[Dict[str, float]]:
        """Classify multiple texts into given labels in batch"""
        if not self.classifier or not texts:
            return [{label: 1.0/len(candidate_labels) for label in candidate_labels} for _ in texts]
            
        results = self.classifier(texts, candidate_labels)
        # If texts is a single string, results is a dict. If it's a list, it's a list of dicts.
        if isinstance(results, dict):
            results = [results]
            
        return [dict(zip(r['labels'], r['scores'])) for r in results]

    def rank_pairs(self, pairs: List[List[str]]) -> List[float]:
        """
        Score (query, doc) pairs.
        Returns list of float scores.
        """
        if not self.cross_encoder:
            return [0.0] * len(pairs)
        return self.cross_encoder.predict(pairs).tolist()

# Global instance
ai_manager = AIModelManager()
