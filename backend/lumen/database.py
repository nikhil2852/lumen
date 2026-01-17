from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, JSON, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./lumen.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    preferred_categories = Column(JSON, default=[])
    learning_goals = Column(JSON, default=[])
    onboarded = Column(Boolean, default=False)
    weights = Column(JSON, default={"serendipity": 0.2, "precision": 0.8, "complexity": 0.5})
    total_interactions = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationship to cognitive state
    cognitive_states = relationship("CognitiveState", back_populates="user")

class CognitiveState(Base):
    __tablename__ = "cognitive_states"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"))
    fatigue = Column(Float, default=0.0)
    focus = Column(Float, default=1.0)
    knowledge = Column(Float, default=0.0)
    dopamine = Column(Float, default=0.5)
    mode = Column(String, default="default")
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="cognitive_states")

class NarrativeArc(Base):
    __tablename__ = "narrative_arcs"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"))
    title = Column(String)
    description = Column(String)
    status = Column(String, default="active") # active, completed, abandoned
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    steps = relationship("NarrativeStep", back_populates="arc", cascade="all, delete-orphan")

class NarrativeStep(Base):
    __tablename__ = "narrative_steps"

    id = Column(String, primary_key=True, index=True)
    arc_id = Column(String, ForeignKey("narrative_arcs.id"))
    content_id = Column(String) # Link to ContentMetadata (though ContentMetadata might be in Chroma, we store the ID here)
    title = Column(String)
    order = Column(Integer, default=0)
    dependencies = Column(JSON, default=[]) # List of NarrativeStep IDs
    status = Column(String, default="locked") # locked, available, completed
    
    arc = relationship("NarrativeArc", back_populates="steps")

class UserInteraction(Base):
    __tablename__ = "user_interactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"))
    interaction_type = Column(String) # "search", "click", "complete", "dwell"
    content_id = Column(String, nullable=True)
    query = Column(String, nullable=True) # For search interactions
    feedback = Column(String, nullable=True) # "like", "dislike", null
    metadata_json = Column(JSON, default={})
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User")

class UserContentSummary(Base):
    __tablename__ = "user_content_summaries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"))
    content_id = Column(String, index=True)
    summary = Column(String)
    key_takeaways = Column(JSON, default=[])
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User")

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
