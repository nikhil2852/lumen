
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import List, Optional, Dict
import sys

# Import Core Engines
from lumen.content_sync import ContentSyncPipeline
from lumen.biosensor import BioSensorEngine
from lumen.digital_twin import DigitalTwin
from lumen.reality_tuner import RealityTuner
from lumen.chameleon_ui import ChameleonUI

from lumen.models import (
    VideoRequest, 
    ChannelRequest, 
    SearchRequest, 
    ContentRequest
)
from pydantic import BaseModel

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
        
        sys.stderr.write("✅ All Engines Online\n")
    except Exception as e:
        sys.stderr.write(f"❌ Failed to initialize engines: {e}\n")
        import traceback
        traceback.print_exc(file=sys.stderr)

# ============================================================================
# MODELS
# ============================================================================

class TelemetryRequest(BaseModel):
    scroll_speed: float
    click_delay: float

class ThemeRequest(BaseModel):
    content_id: str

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

# --- 1. Bio-Sensor & Digital Twin ---

@app.post("/user/telemetry")
def update_telemetry(data: TelemetryRequest):
    """Receive real-time bio-sensor data and update Digital Twin"""
    if not engines.sensor or not engines.twin:
        raise HTTPException(503, "Cognitive engines not ready")
    
    # 1. Interpret raw signals
    current_state = engines.sensor.detect_state(data.scroll_speed, data.click_delay)
    
    # 2. Update Digital Twin
    engines.twin.update(current_state)
    
    return engines.twin.snapshot()

@app.get("/user/state")
def get_user_state():
    """Get current Digital Twin snapshot"""
    if not engines.twin:
        raise HTTPException(503, "Digital Twin not ready")
    return engines.twin.snapshot()

# --- 2. Content & Reality Tuner ---

@app.get("/content/search")
def search_content(
    query: str, 
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    limit: int = 20
):
    """Smart search utilizing Reality Tuner rankings"""
    if not engines.pipeline or not engines.tuner or not engines.twin:
        raise HTTPException(503, "Engines not ready")
    
    # 1. Get raw search results
    # Backend now uses 'search_with_filters' instead of 'search_hybrid'
    raw_results = engines.pipeline.search_with_filters(
        query=query,
        category=None if category == "All" else category,
        difficulty=None if difficulty == "All" else difficulty,
        limit=limit
    )
    
    # 2. Get User State
    user_state = engines.twin.snapshot()
    
    # 3. Apply Reality Tuner Ranking
    # Extract just the content dicts for the tuner, but keep metadata
    content_list = [r['content'].model_dump() for r in raw_results]
    
    # Tuner currently takes dicts, simplistic implementation
    # In a full version, we'd pass the objects or map back
    # For now, let's just return the raw results enriched with twin context
    # as the Tuner.rank_content signature expects a list of dicts 
    # and returns a list of dicts.
    
    ranked_content = engines.tuner.rank_content(content_list, user_state)
    
    return {
        "results": ranked_content,
        "user_state_used": user_state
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
