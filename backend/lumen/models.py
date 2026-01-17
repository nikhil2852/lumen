"""
Pydantic models for Lumen - content metadata and cognitive state management.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


# ============================================================================
# CONTENT MODELS
# ============================================================================

class ContentType(str, Enum):
    """Content type enumeration"""
    VIDEO = "video"
    MOVIE = "movie"
    ARTICLE = "article"
    BLOG = "blog"
    TUTORIAL = "tutorial"
    PODCAST = "podcast"
    BOOK = "book"
    AUDIO = "audio"


class ContentMood(str, Enum):
    """Emotional tone of content"""
    EDUCATIONAL = "educational"
    INSPIRING = "inspiring"
    ENTERTAINING = "entertaining"
    CALMING = "calming"
    INTENSE = "intense"
    HUMOROUS = "humorous"


class DifficultyLevel(str, Enum):
    """Content complexity level"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class ContentMetadata(BaseModel):
    """Core content metadata structure"""
    
    id: str = Field(..., description="Unique content identifier")
    title: str = Field(..., description="Content title")
    description: str = Field(..., description="Brief description")
    
    content_type: ContentType = Field(..., description="Type of content")
    category: str = Field(..., description="Primary category (e.g., 'Python', 'ML', 'Philosophy')")
    subcategories: List[str] = Field(default_factory=list, description="Related topics")
    
    mood: ContentMood = Field(..., description="Emotional tone")
    difficulty: DifficultyLevel = Field(default=DifficultyLevel.INTERMEDIATE)
    
    duration_minutes: Optional[int] = Field(None, description="Duration in minutes for video/movie")
    url: str = Field(..., description="Source URL")
    thumbnail_url: Optional[str] = Field(None, description="Thumbnail image URL")
    
    tags: List[str] = Field(default_factory=list, description="Search tags")
    learning_objectives: List[str] = Field(default_factory=list, description="What user learns")
    
    engagement_score: float = Field(default=0.5, ge=0.0, le=1.0, description="Expected engagement (0-1)")
    cognitive_load: float = Field(default=0.5, ge=0.0, le=1.0, description="Cognitive demand (0-1)")
    
    quality_rating: Optional[float] = Field(None, ge=0.0, le=5.0, description="User/expert rating")
    creator: Optional[str] = Field(None, description="Creator/author name")
    
    # New Search Engine Fields
    source: str = Field(default="internal", description="Origin engine (internal, search, ai)")
    is_synthetic: bool = Field(default=False, description="Whether metadata was AI-generated")
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional custom fields")


# ============================================================================
# DIGITAL TWIN MODELS
# ============================================================================

class CognitiveState(BaseModel):
    """Real-time cognitive state of the user"""
    
    fatigue_level: float = Field(default=0.3, ge=0.0, le=1.0, description="Fatigue (0=fresh, 1=exhausted)")
    focus_level: float = Field(default=0.7, ge=0.0, le=1.0, description="Focus (0=distracted, 1=hyperfocused)")
    dopamine_load: float = Field(default=0.4, ge=0.0, le=1.0, description="Dopamine saturation")
    attention_stability: float = Field(default=0.6, ge=0.0, le=1.0, description="Attention consistency")
    
    # Learning state
    learning_momentum: float = Field(default=0.5, ge=0.0, le=1.0, description="Growth trajectory")
    knowledge_growth: float = Field(default=0.0, ge=0.0, le=1.0, description="Cumulative learning progress")


class UserBehaviorSignal(BaseModel):
    """Behavioral input from user interactions"""
    
    scroll_velocity: float = Field(default=0.0, description="Pixels per second")
    scroll_acceleration: float = Field(default=0.0, description="Pixels per second squared")
    click_delay: float = Field(default=0.0, description="Milliseconds between clicks")
    click_latency_variance: float = Field(default=0.0, description="Variance in click timing")
    session_duration: int = Field(default=0, description="Seconds in current session")
    
    # New Precision Metrics
    dwell_time_seconds: float = Field(default=0.0, description="Seconds spent viewing content")
    scroll_depth_percent: float = Field(default=0.0, description="Maximum scroll depth reached")
    is_external_click: bool = Field(default=False, description="Whether user left toward the source")
    
    time_of_day: int = Field(default=12, ge=0, le=23, description="Hour (0-23)")
    day_of_week: int = Field(default=0, ge=0, le=6, description="0=Monday, 6=Sunday")
    
    interaction_type: str = Field(default="view", description="click, view, skip, complete, etc.")
    content_id: str = Field(..., description="ID of interacted content")
    
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class UserProfile(BaseModel):
    """User profile and preferences"""
    
    user_id: str = Field(..., description="Unique user identifier")
    name: Optional[str] = Field(None)
    
    # Preferences
    preferred_categories: List[str] = Field(default_factory=list)
    serendipity_level: float = Field(default=0.5, ge=0.0, le=1.0, description="Desire for discovery")
    complexity_preference: float = Field(default=0.5, ge=0.0, le=1.0, description="Preferred difficulty")
    
    # Learning goals
    learning_goals: List[str] = Field(default_factory=list, description="User stated goals")
    
    # Digital Twin State
    cognitive_state: CognitiveState = Field(default_factory=CognitiveState)
    
    # History
    interaction_history: List[UserBehaviorSignal] = Field(default_factory=list)
    viewed_content_ids: List[str] = Field(default_factory=list)
    total_interactions: int = Field(default=0)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_active: datetime = Field(default_factory=datetime.utcnow)


# ============================================================================
# RECOMMENDATION MODELS
# ============================================================================

class ContentRecommendation(BaseModel):
    """A ranked content recommendation"""
    
    content: ContentMetadata
    
    relevance_score: float = Field(ge=0.0, le=1.0, description="Goal alignment")
    serendipity_score: float = Field(ge=0.0, le=1.0, description="Discovery novelty")
    cognitive_fit_score: float = Field(ge=0.0, le=1.0, description="Cognitive state match")
    
    final_rank_score: float = Field(ge=0.0, le=1.0, description="Final ranking score")
    
    reasoning: Optional[str] = Field(None, description="Why this content was recommended")


class RecommendationSet(BaseModel):
    """A set of ranked recommendations"""
    
    user_id: str
    recommendations: List[ContentRecommendation] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    
    serendipity_weight: float = Field(default=0.2, ge=0.0, le=1.0)
    complexity_weight: float = Field(default=0.5, ge=0.0, le=1.0)


# ============================================================================
# NARRATIVE/LEARNING ARC MODELS
# ============================================================================

class NarrativeStep(BaseModel):
    """A single node/step in a narrative arc"""
    id: str
    arc_id: str
    content_id: str
    title: str
    dependencies: List[str] = Field(default_factory=list)
    status: str = "locked" # locked, available, completed
    order: int = 0

class NarrativeArc(BaseModel):
    """Directed acyclic graph for structured learning trajectories"""
    id: str
    user_id: str
    title: str
    description: str
    status: str = "active"
    steps: List[NarrativeStep] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============================================================================
# CHAMELEON UI MODELS
# ============================================================================

class ThemeMode(str, Enum):
    """UI theme modes"""
    FOCUS = "focus"      # High contrast, minimal
    IMMERSION = "immersion"  # Dark, cinematic
    REST = "rest"        # Soft, slow-paced


class ChameleonTheme(BaseModel):
    """Dynamic UI theme based on cognitive state"""
    
    mode: ThemeMode
    background_color: str = Field(description="HEX color")
    text_color: str = Field(description="HEX color")
    accent_color: str = Field(description="HEX color")
    
    animation_speed: str = Field(default="normal", description="slow, normal, fast")
    contrast_level: float = Field(default=0.5, ge=0.0, le=1.0, description="Contrast intensity")
    
    css_rules: Dict[str, str] = Field(default_factory=dict, description="Custom CSS overrides")


# ============================================================================
# API MODELS
# ============================================================================

class VideoRequest(BaseModel):
    """Request model for adding a single video"""
    url: str = Field(..., description="YouTube video URL or ID")

class ChannelRequest(BaseModel):
    """Request model for syncing a channel"""
    url: str = Field(..., description="YouTube channel URL")
    max_videos: int = Field(50, description="Maximum number of videos to fetch")

class SearchRequest(BaseModel):
    """Request model for YouTube search"""
    query: str = Field(..., description="Search query")
    max_results: int = Field(20, description="Maximum number of results to fetch")

class ContentRequest(BaseModel):
    """Generic request model for adding content"""
    url: str = Field(..., description="URL of content to add")

class ArcGenerationRequest(BaseModel):
    user_id: str
    topic: str

class TelemetryBatch(BaseModel):
    user_id: str
    interactions: List[Dict[str, Any]] # List of click/search events
    sensor_data: Dict[str, float] # avg_scroll_speed, etc.

class ContentFeedback(BaseModel):
    user_id: str
    content_id: str
    feedback: str # "like", "dislike"
    metadata: Optional[Dict[str, Any]] = {}
