
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import List, Optional, Dict
import sys
import datetime

# Import Core Engines
from lumen.content_sync import ContentSyncPipeline
from lumen.biosensor import BioSensorEngine
from lumen.digital_twin import DigitalTwin
from lumen.reality_tuner import RealityTuner
from lumen.chameleon_ui import ChameleonUI

from lumen.internet_search import InternetSearchEngine

from lumen.models import (
    VideoRequest, 
    ChannelRequest, 
    SearchRequest, 
    ContentRequest,
    UserProfile,
    CognitiveState,
    UserBehaviorSignal
)
from pydantic import BaseModel, Field
import uuid
import json

# ============================================================================
# APP INITIALIZATION
# ============================================================================

app = FastAPI(
    title="Lumen API",
    description="Cognitive-Adaptive Content Operating System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Engine Instances
class EngineContext:
    pipeline: Optional[ContentSyncPipeline] = None
    sensor: Optional[BioSensorEngine] = None
    twin: Optional[DigitalTwin] = None
    tuner: Optional[RealityTuner] = None
    chameleon: Optional[ChameleonUI] = None
    search: Optional[InternetSearchEngine] = None

engines = EngineContext()

@app.on_event("startup")
async def startup_event():
    """Initialize all Lumen engines"""
    sys.stderr.write("🚀 Initializing Lumen Core Engines...\n")
    try:
        # 1. Content Pipeline
        chroma_dir = Path(__file__).parent / "chroma_db"
        engines.pipeline = ContentSyncPipeline(chroma_persist_dir=chroma_dir)
        
        # 2. Cognitive Engines
        engines.sensor = BioSensorEngine()
        engines.twin = DigitalTwin()
        engines.tuner = RealityTuner()
        engines.chameleon = ChameleonUI()
        engines.search = InternetSearchEngine()
        
        sys.stderr.write("✅ All Engines Online\n")
    except Exception as e:
        sys.stderr.write(f"❌ Failed to initialize engines: {e}\n")
        import traceback
        traceback.print_exc(file=sys.stderr)

# ============================================================================
# MODELS
# ============================================================================

class TelemetryRequest(BaseModel):
    user_id: str
    scroll_speed: float
    click_delay: float
    scroll_depth: Optional[float] = 0.0

class ThemeRequest(BaseModel):
    user_id: str
    content_id: str

class AuthRequest(BaseModel):
    username: str

class PreferenceUpdate(BaseModel):
    user_id: str
    preferred_categories: List[str]
    learning_goals: List[str]

# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/health")
def health_check():
    return {
        "status": "online", 
        "pipeline": engines.pipeline is not None,
        "digital_twin": engines.twin is not None
    }

@app.get("/stats")
def get_stats():
    if not engines.pipeline:
        raise HTTPException(503, "Pipeline not ready")
    
    count = engines.pipeline.chroma.content_collection.count()
    return {
        "total_items": count,
        "categories": engines.pipeline.chroma.list_categories()
    }

# --- User Management & Auth ---

# Simple In-Memory User Store (To be replaced by DB later)
USER_DB: Dict[str, UserProfile] = {}

@app.post("/user/auth")
def authenticate_user(request: AuthRequest):
    """Simple username-based identity"""
    # Check if user exists
    user_id = None
    for uid, profile in USER_DB.items():
        if profile.name == request.username:
            user_id = uid
            break
    
    if not user_id:
        # Create new user
        uid = str(uuid.uuid4())
        USER_DB[uid] = UserProfile(
            user_id=uid,
            name=request.username
        )
        user_id = uid
        
    return USER_DB[user_id]

@app.get("/user/profile/{user_id}")
def get_profile(user_id: str):
    if user_id not in USER_DB:
        raise HTTPException(404, "User not found")
    return USER_DB[user_id]

@app.post("/user/preferences")
def update_preferences(prefs: PreferenceUpdate):
    if prefs.user_id not in USER_DB:
        raise HTTPException(404, "User not found")
    
    user = USER_DB[prefs.user_id]
    user.preferred_categories = prefs.preferred_categories
    user.learning_goals = prefs.learning_goals
    user.updated_at = datetime.datetime.now(datetime.timezone.utc)
    
    return user

@app.post("/user/interaction")
def log_interaction(signal: UserBehaviorSignal):
    """Log high-frequency user interactions for search refinement"""
    # Simple console log for verification
    print(f"B-Telemetry: Content {signal.content_id} - Dwell: {signal.dwell_time_seconds}s - External: {signal.is_external_click}")
    return {"status": "logged"}

# --- 1. Bio-Sensor & Digital Twin ---

@app.post("/user/telemetry")
def update_telemetry(data: TelemetryRequest):
    """Receive real-time bio-sensor data and update Digital Twin"""
    if not engines.sensor or not engines.twin:
        raise HTTPException(503, "Cognitive engines not ready")
    
    # Create Signal for Digital Twin
    signal = UserBehaviorSignal(
        content_id="session_heartbeat",
        scroll_velocity=data.scroll_speed,
        click_delay=data.click_delay,
        scroll_depth_percent=data.scroll_depth or 0.0,
        interaction_type="heartbeat"
    )
    
    # 1. Update Digital Twin via Signal Processing
    engines.twin.process_signal(signal)
    
    # 2. Get New State
    state = engines.twin.snapshot()
    
    # Update interaction count in DB if user exists
    if data.user_id in USER_DB:
        USER_DB[data.user_id].total_interactions += 1

    return state

@app.get("/user/state")
def get_user_state():
    """Get current Digital Twin snapshot"""
    if not engines.twin:
        raise HTTPException(503, "Digital Twin not ready")
    return engines.twin.snapshot()

# --- 2. Content & Reality Tuner ---

@app.get("/content/search")
async def search_content(
    query: str, 
    user_id: Optional[str] = None,
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    limit: int = 20
):
    """Smart search utilizing Reality Tuner rankings & Live Internet Results"""
    if not engines.pipeline or not engines.tuner or not engines.twin or not engines.search:
        raise HTTPException(503, "Engines not ready")
    
    # 1. Get User Profile if provided
    user_profile = USER_DB.get(user_id) if user_id else None
    
    # 2. Refine search parameters
    search_category = category if category and category != "All" else None

    # 3. Get local search results
    local_results = engines.pipeline.search_with_filters(
        query=query,
        category=search_category,
        difficulty=None if difficulty == "All" else difficulty,
        limit=limit // 2
    )
    
    local_content = [r['content'].model_dump() for r in local_results]

    # 4. Fetch Live Internet Results if query is non-empty
    internet_content = []
    if query and len(query) > 2:
        try:
            internet_results = await engines.search.search(query, limit=10)
            internet_content = [res.model_dump() for res in internet_results]
        except Exception as e:
            print(f"Internet Search Failed: {e}")

    # 5. Merge and Deduplicate
    all_content = local_content + internet_content
    seen_titles = set()
    merged = []
    for item in all_content:
        if item['title'].lower() not in seen_titles:
            merged.append(item)
            seen_titles.add(item['title'].lower())

    # 6. Apply Reality Tuner Ranking (Cognitive Re-Ranking)
    user_state = engines.twin.snapshot()
    ranked_content = engines.tuner.rank_content(
        merged, 
        user_state,
        preferences=user_profile.model_dump() if user_profile else None
    )
    
    return {
        "results": ranked_content,
        "user_state_used": user_state,
        "personalized": user_profile is not None,
        "source_mix": {
            "local": len(local_content),
            "internet": len(internet_content)
        }
    }

# --- 3. Chameleon UI ---

@app.post("/ui/theme")
def get_dynamic_theme(request: ThemeRequest):
    """Get theme based on specific content and user state"""
    if not engines.chameleon or not engines.pipeline or not engines.twin:
         raise HTTPException(503, "Engines not ready")
         
    # Fetch content metadata (simplified, assuming we have it in cache or similar)
    # Ideally search by ID. For now mock or use cache if available.
    content = engines.pipeline.chroma.metadata_cache.get(request.content_id)
    if not content:
        raise HTTPException(404, "Content not found")
        
    theme = engines.chameleon.get_theme(content.model_dump(), engines.twin.snapshot())
    return theme

# --- 4. Content Ingestion (Legacy/Admin) ---

@app.post("/content/add")
def add_content(request: ContentRequest):
    if not engines.pipeline: raise HTTPException(503, "Pipeline offline")
    success = engines.pipeline.fetch_and_sync_url(request.url)
    return {"success": success}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
