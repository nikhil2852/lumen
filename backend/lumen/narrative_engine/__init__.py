import uuid
from typing import List, Dict, Set, Optional
from sqlalchemy.orm import Session
from lumen.database import NarrativeArc, NarrativeStep
from lumen.models import NarrativeArc as NarrativeArcModel, NarrativeStep as NarrativeStepModel

class LearningDAG:
    """Directed Acyclic Graph utility for managing content dependencies."""
    
    @staticmethod
    def get_available_steps(steps: List[NarrativeStep]) -> List[NarrativeStep]:
        """Find steps where all dependencies are completed."""
        completed_ids = {s.id for s in steps if s.status == "completed"}
        available = []
        for step in steps:
            if step.status != "completed":
                # Check if all dependencies are in the completed set
                deps = step.dependencies if step.dependencies else []
                if all(dep_id in completed_ids for dep_id in deps):
                    available.append(step)
        return available

    @staticmethod
    def resolve_status_updates(steps: List[NarrativeStep]) -> List[NarrativeStep]:
        """Update locked/available status based on current completions."""
        completed_ids = {s.id for s in steps if s.status == "completed"}
        for step in steps:
            if step.status == "completed":
                continue
            
            deps = step.dependencies if step.dependencies else []
            if all(dep_id in completed_ids for dep_id in deps):
                step.status = "available"
            else:
                step.status = "locked"
        return steps

class NarrativeEngine:
    """
    Narrative Mode
    --------------
    Orchestrates building and progressing structured learning trajectories (Narrative Arcs).
    """

    def __init__(self, db: Session):
        self.db = db

    def create_learning_arc(self, user_id: str, title: str, description: str) -> NarrativeArc:
        """Initialize a new narrative arc for a user."""
        arc_id = str(uuid.uuid4())
        db_arc = NarrativeArc(
            id=arc_id,
            user_id=user_id,
            title=title,
            description=description,
            status="active"
        )
        self.db.add(db_arc)
        self.db.commit()
        self.db.refresh(db_arc)
        return db_arc

    def add_step(self, arc_id: str, content_id: str, title: str, dependencies: List[str] = None) -> NarrativeStep:
        """Add a learning step with optional dependencies to an arc."""
        step_id = str(uuid.uuid4())
        db_step = NarrativeStep(
            id=step_id,
            arc_id=arc_id,
            content_id=content_id,
            title=title,
            dependencies=dependencies or [],
            status="locked" # Initial state
        )
        self.db.add(db_step)
        self.db.commit()
        self.db.refresh(db_step)
        
        # Self-correct status if it has no dependencies
        if not dependencies:
            db_step.status = "available"
            self.db.commit()
            
        return db_step

    def get_user_arcs(self, user_id: str) -> List[NarrativeArc]:
        """Fetch all arcs for a specific user."""
        return self.db.query(NarrativeArc).filter(NarrativeArc.user_id == user_id).all()

    def get_arc_details(self, arc_id: str) -> Optional[NarrativeArc]:
        """Get full details of an arc including steps."""
        return self.db.query(NarrativeArc).filter(NarrativeArc.id == arc_id).first()

    def complete_step(self, step_id: str) -> bool:
        """Mark a step as completed and unlock dependent steps."""
        step = self.db.query(NarrativeStep).filter(NarrativeStep.id == step_id).first()
        if not step:
            return False
            
        step.status = "completed"
        self.db.commit()
        
        # Trigger ripple update for the entire arc
        arc = self.get_arc_details(step.arc_id)
        if arc:
            LearningDAG.resolve_status_updates(arc.steps)
            self.db.commit()
            
        return True
