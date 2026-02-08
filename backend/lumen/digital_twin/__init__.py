from collections import deque
import json
import pickle
from pathlib import Path
from typing import Dict, Optional, Any
from datetime import datetime
from lumen.models import UserBehaviorSignal


class DigitalTwin:
    """
    Enhanced Persistent Digital Twin
    -------------------------------
    Maintains a live cognitive model of user, including fatigue,
    focus, knowledge growth, and dopamine load.
    Includes state stabilization to prevent rapid UI flickering.

    Enhanced features:
    - Database persistence for long-term state
    - Learning patterns and preference tracking
    - Cross-session state continuity
    - Advanced cognitive modeling
    """

    def __init__(
        self, user_id: Optional[str] = None, persist_dir: Optional[Path] = None
    ):
        # Buffer for stabilization (Smoothing over time)
        self.history_fatigue = deque(maxlen=50)  # Increased buffer
        self.history_focus = deque(maxlen=50)

        # User identification
        self.user_id = user_id or "default_user"

        # Persistence configuration
        self.persist_dir = persist_dir or Path.home() / ".lumen" / "digital_twins"
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.persist_dir / f"{self.user_id}_twin.pkl"

        # Instantaneous State
        self.fatigue = 0.0
        self.focus = 1.0
        self.knowledge = 0.0
        self.dopamine = 0.5  # baseline
        self.interaction_count = 0

        # Enhanced tracking
        self.session_start = datetime.now()
        self.total_sessions = 0
        self.last_session_time = None

        # Learning patterns
        self.preferred_content_types = {}
        self.peak_performance_hours = []
        self.knowledge_areas = {}
        self.engagement_patterns = {}

        # Load existing state if available
        self.load_state()

    def process_signal(self, signal: UserBehaviorSignal, sensor_state: dict = None):
        """
        Processes high-frequency behavioral signals to evolve cognitive state.
        """
        self.interaction_count += 1

        # 1. Update Fatigue based on sensor state if provided, else heuristic
        if sensor_state:
            self.fatigue = sensor_state.get("fatigue", self.fatigue)
            self.focus = sensor_state.get("focus", self.focus)
        else:
            # Fallback heuristic
            if signal.scroll_velocity > 1000:
                self.fatigue = min(1.0, self.fatigue + 0.05)
            if signal.scroll_acceleration > 500:
                self.fatigue = min(1.0, self.fatigue + 0.03)

        # 2. Update Focus based on dwell time
        if signal.interaction_type == "view":
            if signal.dwell_time_seconds > 5:
                self.focus = min(1.0, self.focus + 0.03)
                self.dopamine = min(1.0, self.dopamine + 0.02)
            elif signal.dwell_time_seconds < 1:
                self.focus = max(0.0, self.focus - 0.02)

        # 3. Handle External Clicks (Dopamine hit/Context switch)
        if signal.is_external_click:
            self.dopamine = min(1.0, self.dopamine + 0.1)
            self.fatigue = min(1.0, self.fatigue + 0.02)

        # 4. Handle Scroll Depth (Curiosity reward)
        if signal.scroll_depth_percent > 80:
            self.dopamine = min(1.0, self.dopamine + 0.05)

        # Update buffers
        self.update({"fatigue": self.fatigue, "focus": self.focus})

    def update(self, state: dict):
        """
        Update twin state based on new Bio-Sensor results.

        Args:
            state (dict): { "fatigue": float, "focus": float }
        """
        self.fatigue = state.get("fatigue", self.fatigue)
        self.focus = state.get("focus", self.focus)

        # Add to history buffer
        self.history_fatigue.append(self.fatigue)
        self.history_focus.append(self.focus)

        # knowledge grows more when focus is high
        # We use smoothed values for long-term stats
        avg_focus = self._get_avg_focus()
        avg_fatigue = self._get_avg_fatigue()

        self.knowledge += max(0, avg_focus - avg_fatigue) * 0.1

        # Dopamine Logic (Flow State)
        if avg_focus > 0.7 and avg_fatigue < 0.4:
            self.dopamine = min(1.0, self.dopamine + 0.05)
        else:
            self.dopamine = max(0.0, self.dopamine - avg_fatigue * 0.02)

    def _get_avg_fatigue(self):
        if not self.history_fatigue:
            return self.fatigue
        return sum(self.history_fatigue) / len(self.history_fatigue)

    def _get_avg_focus(self):
        if not self.history_focus:
            return self.focus
        return sum(self.history_focus) / len(self.history_focus)

    def snapshot(self) -> dict:
        """Return a snapshot of user's cognitive state."""

        # Use Smoothed Averages for Mode Switching to prevent flickering
        avg_fatigue = self._get_avg_fatigue()
        avg_focus = self._get_avg_focus()

        # Determine Mode based on state rules
        mode = "default"
        if avg_fatigue > 0.7:
            mode = "rest"
        elif avg_focus > 0.8 and self.dopamine > 0.7:
            mode = "immersion"
        elif avg_focus > 0.6 and avg_fatigue < 0.5:
            mode = "focus"

        return {
            "fatigue": avg_fatigue,  # Return smoothed values to UI
            "focus": avg_focus,
            "knowledge": self.knowledge,
            "dopamine": self.dopamine,
            "mode": mode,
            "session_info": {
                "current_session_duration": (
                    datetime.now() - self.session_start
                ).total_seconds()
                / 60,
                "total_sessions": self.total_sessions,
                "interaction_count": self.interaction_count,
            },
            "learning_insights": {
                "preferred_content_types": dict(
                    sorted(
                        self.preferred_content_types.items(),
                        key=lambda x: x[1],
                        reverse=True,
                    )[:5]
                ),
                "knowledge_areas": dict(
                    sorted(
                        self.knowledge_areas.items(), key=lambda x: x[1], reverse=True
                    )[:5]
                ),
            },
        }

    def save_state(self) -> bool:
        """Persist current twin state to disk"""
        try:
            state_data = {
                "user_id": self.user_id,
                "fatigue": self.fatigue,
                "focus": self.focus,
                "knowledge": self.knowledge,
                "dopamine": self.dopamine,
                "interaction_count": self.interaction_count,
                "total_sessions": self.total_sessions,
                "last_session_time": self.last_session_time,
                "preferred_content_types": self.preferred_content_types,
                "peak_performance_hours": self.peak_performance_hours,
                "knowledge_areas": self.knowledge_areas,
                "engagement_patterns": self.engagement_patterns,
                "history_fatigue": list(self.history_fatigue),
                "history_focus": list(self.history_focus),
            }

            with open(self.state_file, "wb") as f:
                pickle.dump(state_data, f)

            print(f"✅ Digital Twin state saved for user {self.user_id}")
            return True

        except Exception as e:
            print(f"❌ Failed to save Digital Twin state: {e}")
            return False

    def load_state(self) -> bool:
        """Load previously saved twin state from disk"""
        try:
            if not self.state_file.exists():
                print(
                    f"🆕 No existing state found for user {self.user_id}, starting fresh"
                )
                return False

            with open(self.state_file, "rb") as f:
                state_data = pickle.load(f)

            # Restore state
            self.fatigue = state_data.get("fatigue", 0.0)
            self.focus = state_data.get("focus", 1.0)
            self.knowledge = state_data.get("knowledge", 0.0)
            self.dopamine = state_data.get("dopamine", 0.5)
            self.interaction_count = state_data.get("interaction_count", 0)
            self.total_sessions = state_data.get("total_sessions", 0)
            self.last_session_time = state_data.get("last_session_time")
            self.preferred_content_types = state_data.get("preferred_content_types", {})
            self.peak_performance_hours = state_data.get("peak_performance_hours", [])
            self.knowledge_areas = state_data.get("knowledge_areas", {})
            self.engagement_patterns = state_data.get("engagement_patterns", {})

            # Restore history buffers (limit size)
            self.history_fatigue = deque(
                state_data.get("history_fatigue", [])[-50:], maxlen=50
            )
            self.history_focus = deque(
                state_data.get("history_focus", [])[-50:], maxlen=50
            )

            # Update session tracking
            self.total_sessions += 1
            self.last_session_time = datetime.now()
            self.session_start = datetime.now()

            print(
                f"✅ Digital Twin state loaded for user {self.user_id} (Session #{self.total_sessions})"
            )
            return True

        except Exception as e:
            print(f"❌ Failed to load Digital Twin state: {e}")
            return False

    def track_content_preference(
        self, content_type: str, engagement_score: float
    ) -> None:
        """Track user preferences for different content types"""
        if content_type not in self.preferred_content_types:
            self.preferred_content_types[content_type] = []

        self.preferred_content_types[content_type].append(engagement_score)

        # Keep only last 20 scores per content type
        if len(self.preferred_content_types[content_type]) > 20:
            self.preferred_content_types[content_type] = self.preferred_content_types[
                content_type
            ][-20:]

    def track_knowledge_area(self, area: str, learning_gain: float) -> None:
        """Track knowledge growth in different areas"""
        if area not in self.knowledge_areas:
            self.knowledge_areas[area] = 0.0

        self.knowledge_areas[area] += learning_gain

    def track_performance_hour(self, performance_score: float) -> None:
        """Track performance by hour of day"""
        current_hour = datetime.now().hour

        # Store as (hour, score) tuples
        self.peak_performance_hours.append((current_hour, performance_score))

        # Keep only last 100 entries
        if len(self.peak_performance_hours) > 100:
            self.peak_performance_hours = self.peak_performance_hours[-100:]

    def get_analytics(self) -> Dict[str, Any]:
        """Get comprehensive analytics about user patterns"""
        # Calculate average performance by hour
        hour_performance = {}
        for hour, score in self.peak_performance_hours:
            if hour not in hour_performance:
                hour_performance[hour] = []
            hour_performance[hour].append(score)

        avg_hour_performance = (
            {
                hour: sum(scores) / len(scores)
                for hour, scores in hour_performance.items()
            }
            if hour_performance
            else {}
        )

        # Calculate average preference scores
        avg_preferences = (
            {
                content_type: sum(scores) / len(scores)
                for content_type, scores in self.preferred_content_types.items()
                if scores
            }
            if self.preferred_content_types
            else {}
        )

        return {
            "total_sessions": self.total_sessions,
            "total_interactions": self.interaction_count,
            "knowledge_level": self.knowledge,
            "top_knowledge_areas": dict(
                sorted(self.knowledge_areas.items(), key=lambda x: x[1], reverse=True)[
                    :5
                ]
            ),
            "preferred_content": dict(
                sorted(avg_preferences.items(), key=lambda x: x[1], reverse=True)[:3]
            ),
            "best_performance_hours": dict(
                sorted(avg_hour_performance.items(), key=lambda x: x[1], reverse=True)[
                    :3
                ]
            ),
            "session_duration_days": (datetime.now() - self.session_start).days
            if self.total_sessions > 1
            else 0,
        }

    def reset_session(self) -> None:
        """Reset session-specific state while preserving learning"""
        self.save_state()
        self.session_start = datetime.now()
        self.total_sessions += 1
        self.fatigue = 0.0
        self.focus = 1.0
        self.dopamine = 0.5

        # Clear recent history buffers
        self.history_fatigue.clear()
        self.history_focus.clear()

        print(f"🔄 Session reset completed for user {self.user_id}")
