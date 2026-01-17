
from fastapi import FastAPI, HTTPException, Body, Depends
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import List, Optional, Dict
import sys
import datetime
from sqlalchemy.orm import Session

# Import Core Engines
from lumen.content_sync import ContentSyncPipeline
from lumen.biosensor import BioSensorEngine
from lumen.digital_twin import DigitalTwin
from lumen.reality_tuner import RealityTuner
from lumen.chameleon_ui import ChameleonUI
from lumen.internet_search import InternetSearchEngine
from lumen.narrative_engine import NarrativeEngine
from lumen.recommendation_engine import RecommendationEngine
from lumen.database import get_db, init_db, User, CognitiveState as CognitiveStateDB, UserInteraction
from lumen.auth import create_access_token

from lumen.models import VideoRequest
from lumen.models import ChannelRequest
from lumen.models import SearchRequest
from lumen.models import TelemetryBatch
from lumen.models import ContentFeedback
from lumen.models import ArcGenerationRequest
from lumen.models import ContentRequest
from lumen.models import UserProfile
from lumen.models import CognitiveState
from lumen.models import UserBehaviorSignal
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
    narrative: Optional[NarrativeEngine] = None
    recommender: Optional[RecommendationEngine] = None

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
        
        # 3. DB Narrative & Recommendation Engines
        engines.narrative = NarrativeEngine(next(get_db()))
        engines.recommender = RecommendationEngine(
            engines.search, 
            engines.pipeline.chroma, 
            engines.tuner
        )
        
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
    scroll_acceleration: Optional[float] = 0.0
    click_delay: float
    click_latency_variance: Optional[float] = 0.0
    scroll_depth: Optional[float] = 0.0

class ThemeRequest(BaseModel):
    user_id: str
    content_id: str

class AuthRequest(BaseModel):
    username: str

class UpdatePreferencesRequest(BaseModel):
    user_id: str
    preferred_categories: Optional[List[str]] = None
    learning_goals: Optional[List[str]] = None
    onboarded: Optional[bool] = None
    weights: Optional[Dict[str, float]] = None

    learning_goals: List[str]

class NarrativeArcCreate(BaseModel):
    user_id: str
    title: str
    description: str

class NarrativeStepCreate(BaseModel):
    arc_id: str
    content_id: str
    title: str
    dependencies: List[str] = []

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

@app.get("/recommendations")
async def get_recommendations(
    user_id: str,
    limit: int = 15,
    db: Session = Depends(get_db)
):
    """Personalized discovery feed without an explicit query"""
    if not engines.recommender or not engines.twin:
         raise HTTPException(503, "Engines not ready")
    
    user_state = engines.twin.snapshot()
    results = await engines.recommender.get_personalized_recommendations(
        db=db,
        user_id=user_id,
        twin_state=user_state,
        limit=limit
    )
    
    return {
        "results": results,
        "user_state": user_state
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

@app.post("/user/auth")
def authenticate_user(request: AuthRequest, db: Session = Depends(get_db)):
    """Simple username-based identity with JWT"""
    user = db.query(User).filter(User.name == request.username).first()
    
    if not user:
        # Create new user
        uid = str(uuid.uuid4())
        user = User(
            id=uid,
            name=request.username
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
    # Create JWT
    access_token = create_access_token(data={"sub": user.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "user_id": user.id,
            "name": user.name,
            "preferred_categories": user.preferred_categories,
            "learning_goals": user.learning_goals,
            "onboarded": user.onboarded,
            "weights": user.weights
        }
    }

@app.get("/user/profile/{user_id}")
def get_profile(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    
    return {
        "user_id": user.id,
        "name": user.name,
        "preferred_categories": user.preferred_categories,
        "learning_goals": user.learning_goals,
        "onboarded": user.onboarded,
        "weights": user.weights
    }

@app.post("/user/preferences")
def update_preferences(data: UpdatePreferencesRequest, db: Session = Depends(get_db)):
    print(f"DEBUG: Updating preferences for {data.user_id}: categories={data.preferred_categories}, goals={data.learning_goals}, onboarded={data.onboarded}")
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if data.preferred_categories is not None:
        user.preferred_categories = data.preferred_categories
    if data.learning_goals is not None:
        user.learning_goals = data.learning_goals
    
    if data.onboarded is not None:
        user.onboarded = data.onboarded
    
    if data.weights is not None:
        user.weights = data.weights
    
    db.commit()
    db.refresh(user)
    
    return {
        "user_id": user.id,
        "name": user.name,
        "preferred_categories": user.preferred_categories,
        "learning_goals": user.learning_goals,
        "onboarded": user.onboarded,
        "weights": user.weights
    }

@app.post("/user/interaction")
def log_interaction(signal: UserBehaviorSignal, db: Session = Depends(get_db)):
    """Log high-frequency user interactions and update engagement"""
    # Simple console log for verification
    print(f"B-Telemetry: Content {signal.content_id} - Dwell: {signal.dwell_time_seconds}s - External: {signal.is_external_click}")
    
    # Persistent Logging
    if engines.recommender:
        engines.recommender.log_interaction(
            db=db,
            user_id="unknown_user", # In a real app we'd get this from auth
            interaction_type="dwell" if signal.dwell_time_seconds > 0 else "click",
            content_id=signal.content_id,
            metadata={
                "dwell_time": signal.dwell_time_seconds,
                "is_external": signal.is_external_click
            }
        )
    return {"status": "logged"}

# --- 1. Bio-Sensor & Digital Twin ---

@app.post("/user/telemetry/batch")
def update_telemetry_batch(batch: TelemetryBatch, db: Session = Depends(get_db)):
    """Receive batched bio-sensor data and interactions"""
    if not engines.sensor or not engines.twin or not engines.recommender:
        raise HTTPException(503, "Cognitive engines not ready")
    
    # 1. Process Interactions
    for interaction in batch.interactions:
        engines.recommender.log_interaction(
            db=db,
            user_id=batch.user_id,
            interaction_type=interaction.get("type", "unknown"),
            content_id=interaction.get("content_id"),
            query=interaction.get("query"),
            metadata=interaction.get("metadata", {})
        )

    # 2. Process Sensor Data for Digital Twin
    # Create Signal
    sensor_data = batch.sensor_data
    signal = UserBehaviorSignal(
        content_id="session_heartbeat",
        scroll_velocity=sensor_data.get("scroll_speed", 0.0),
        scroll_acceleration=sensor_data.get("scroll_acceleration", 0.0),
        click_delay=sensor_data.get("click_delay", 0.0),
        click_latency_variance=sensor_data.get("click_latency_variance", 0.0),
        scroll_depth_percent=sensor_data.get("scroll_depth", 0.0),
        interaction_type="heartbeat"
    )
    
    # Interpret State
    sensor_state = engines.sensor.detect_state(
        scroll_speed=sensor_data.get("scroll_speed", 0.0),
        click_delay=sensor_data.get("click_delay", 0.0),
        scroll_acceleration=sensor_data.get("scroll_acceleration", 0.0),
        click_latency_variance=sensor_data.get("click_latency_variance", 0.0)
    )
    
    # Update Twin
    engines.twin.process_signal(signal, sensor_state=sensor_state)
    state = engines.twin.snapshot()
    
    # Persist Twin State
    user = db.query(User).filter(User.id == batch.user_id).first()
    if user:
        user.total_interactions += len(batch.interactions) + 1
        db_state = CognitiveStateDB(
            user_id=user.id,
            fatigue=state["fatigue"],
            focus=state["focus"],
            knowledge=state["knowledge"],
            dopamine=state["dopamine"],
            mode=state["mode"]
        )
        db.add(db_state)
        db.commit()

    return state

@app.post("/user/feedback")
def log_feedback(feedback: ContentFeedback, db: Session = Depends(get_db)):
    """Log user feedback (like/dislike)"""
    # Log interaction
    if engines.recommender:
        engines.recommender.log_interaction(
            db=db,
            user_id=feedback.user_id,
            interaction_type="feedback",
            content_id=feedback.content_id,
            metadata={"feedback": feedback.feedback, **feedback.metadata}
        )
        
    # Update Interaction Record directly if needed
    interaction = db.query(UserInteraction).filter(
        UserInteraction.user_id == feedback.user_id,
        UserInteraction.content_id == feedback.content_id
    ).order_by(UserInteraction.timestamp.desc()).first()
    
    if interaction:
        interaction.feedback = feedback.feedback
        db.commit()
        
    return {"status": "recorded"}

@app.get("/user/history/{user_id}")
def get_user_history(user_id: str, db: Session = Depends(get_db)):
    """Get summarized interaction history"""
    interactions = db.query(UserInteraction).filter(
        UserInteraction.user_id == user_id,
        UserInteraction.content_id.isnot(None)
    ).order_by(UserInteraction.timestamp.desc()).limit(50).all()
    
    history = []
    seen = set()
    for i in interactions:
        if i.content_id in seen: continue
        seen.add(i.content_id)
        
        # Get content details (mock fetch if not in DB directly yet)
        # In real app, we verify content existence
        history.append({
            "content_id": i.content_id,
            "interaction": i.interaction_type,
            "feedback": i.feedback,
            "timestamp": i.timestamp,
            "metadata": i.metadata_json
        })
        
    return history

@app.get("/user/state")
def get_user_state(user_id: Optional[str] = None, db: Session = Depends(get_db)):
    """Get current Digital Twin snapshot (latest from DB or live)"""
    if not engines.twin:
        raise HTTPException(503, "Digital Twin not ready")
    
    if user_id:
        latest_state = db.query(CognitiveStateDB).filter(CognitiveStateDB.user_id == user_id).order_by(CognitiveStateDB.timestamp.desc()).first()
        if latest_state:
            # Sync twin if needed (optional optimization)
            return {
                "fatigue": latest_state.fatigue,
                "focus": latest_state.focus,
                "knowledge": latest_state.knowledge,
                "dopamine": latest_state.dopamine,
                "mode": latest_state.mode
            }
            
    return engines.twin.snapshot()

# --- 2. Content & Reality Tuner ---

@app.get("/content/search")
async def search_content(
    query: str, 
    user_id: Optional[str] = None,
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    deep_research: bool = False,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Smart search utilizing Reality Tuner rankings & Live Internet Results"""
    if not engines.pipeline or not engines.tuner or not engines.twin or not engines.search:
        raise HTTPException(503, "Engines not ready")
    
    # 1. Get User Profile if provided
    user_profile = None
    if user_id:
        db_user = db.query(User).filter(User.id == user_id).first()
        if db_user:
            user_profile = {
                "user_id": db_user.id,
                "name": db_user.name,
                "preferred_categories": db_user.preferred_categories,
                "learning_goals": db_user.learning_goals,
                "weights": db_user.weights
            }
    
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
    if query:
        try:
            internet_results = await engines.search.search(query, limit=10, deep_research=deep_research)
            internet_content = [res.model_dump() for res in internet_results]
        except Exception as e:
            print(f"Internet Search Failed: {e}")

    # 4.5 Log Search Interaction
    if user_id and engines.recommender:
        engines.recommender.log_interaction(
            db=db,
            user_id=user_id,
            interaction_type="search",
            query=query
        )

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
        weights=user_profile.get("weights") if user_profile else None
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

# --- 5. Narrative Engine ---

@app.post("/narrative/arc")
def create_arc(request: NarrativeArcCreate, db: Session = Depends(get_db)):
    """Create a new narrative arc for a user"""
    if not engines.narrative:
         raise HTTPException(503, "Narrative engine not ready")
    
    # Re-init engine with current DB session to be safe with threading
    engine = NarrativeEngine(db)
    arc = engine.create_learning_arc(request.user_id, request.title, request.description)
    return arc

@app.get("/narrative/arcs/{user_id}")
def list_arcs(user_id: str, db: Session = Depends(get_db)):
    """List all arcs for a user"""
    if not engines.narrative:
         raise HTTPException(503, "Narrative engine not ready")
    
    engine = NarrativeEngine(db)
    return engine.get_user_arcs(user_id)

@app.get("/narrative/arc/{arc_id}")
def get_arc(arc_id: str, db: Session = Depends(get_db)):
    """Get arc details and steps"""
    if not engines.narrative:
         raise HTTPException(503, "Narrative engine not ready")
    
    engine = NarrativeEngine(db)
    arc = engine.get_arc_details(arc_id)
    if not arc:
        raise HTTPException(404, "Arc not found")
    return arc

@app.post("/narrative/step")
def add_step(request: NarrativeStepCreate, db: Session = Depends(get_db)):
    """Add a step to an arc"""
    if not engines.narrative:
         raise HTTPException(503, "Narrative engine not ready")
    
    engine = NarrativeEngine(db)
    step = engine.add_step(request.arc_id, request.content_id, request.title, request.dependencies)
    return step

@app.post("/narrative/step/{step_id}/complete")
def complete_step(step_id: str, db: Session = Depends(get_db)):
    """Complete a step and unlock next ones"""
    if not engines.narrative:
         raise HTTPException(503, "Narrative engine not ready")
    
    engine = NarrativeEngine(db)
    success = engine.complete_step(step_id)
    if not success:
        raise HTTPException(404, "Step not found")
    return {"status": "success"}

@app.post("/narrative/arc/generate")
async def generate_arc(
    user_id: str = Body(...),
    topic: str = Body(...),
    db: Session = Depends(get_db)
):
    """Automatically discover content and build a learning DAG using Linkup"""
    if not engines.narrative or not engines.search:
         raise HTTPException(503, "Engines not ready")
    
    # 1. Search for content
    results = await engines.search.search(topic, limit=8)
    if not results:
        raise HTTPException(404, "No content found for this topic")
    
    # 2. Create Arc
    engine = NarrativeEngine(db)
    arc = engine.create_learning_arc(user_id, f"Deep Dive: {topic}", f"A guided learning journey through {topic} discovered via Linkup.")
    
    # 3. Build a simple linear DAG for now, but we can make it smarter later
    last_step_id = None
    for res in results:
        step = engine.add_step(
            arc_id=arc.id,
            content_id=res.id,
            title=res.title,
            dependencies=[last_step_id] if last_step_id else []
        )
        last_step_id = step.id
        
    return engine.get_arc_details(arc.id)

# --- 5. Content Ingestion (Legacy/Admin) ---

@app.post("/content/add")
def add_content(request: ContentRequest):
    if not engines.pipeline: raise HTTPException(503, "Pipeline offline")
    success = engines.pipeline.fetch_and_sync_url(request.url)
    return {"success": success}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
