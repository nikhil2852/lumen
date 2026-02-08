import time
from datetime import datetime
from typing import Dict, Optional
import math


class BioSensorEngine:
    """
    Enhanced Bio-Sensor Engine
    -------------------------
    Interprets user interaction patterns (scroll speed, click delay, etc.)
    to estimate cognitive load states such as fatigue and focus.

    Enhanced features:
    - Time-of-day fatigue weighting
    - Click latency variance analysis
    - Advanced fuzzy logic for cognitive states
    - "Scattered" state detection
    - Session duration tracking
    """

    def __init__(self):
        self.session_start = time.time()
        self.interaction_history = []

    def _get_time_of_day_factor(self) -> float:
        """Calculate time-of-day fatigue factor (circadian rhythm simulation)"""
        current_hour = datetime.now().hour

        # Normal high-focus hours: 9-11, 14-16
        if 9 <= current_hour <= 11 or 14 <= current_hour <= 16:
            return 0.0  # No additional fatigue
        # Post-lunch dip: 13-14
        elif 13 <= current_hour <= 14:
            return 0.2  # Mild fatigue
        # Evening wind-down: 18-22
        elif 18 <= current_hour <= 22:
            return 0.3  # Moderate fatigue
        # Late night: 23-6
        elif current_hour >= 23 or current_hour <= 6:
            return 0.5  # High fatigue
        else:
            return 0.1  # Default mild factor

    def _calculate_session_fatigue(self) -> float:
        """Calculate fatigue based on session duration"""
        session_minutes = (time.time() - self.session_start) / 60
        # 0-30 min: 0%, 30-60 min: 0.2, 60+ min: 0.4
        if session_minutes < 30:
            return 0.0
        elif session_minutes < 60:
            return 0.2
        else:
            return min(0.4 + (session_minutes - 60) / 120, 0.6)

    def _analyze_click_pattern(self, click_latency_variance: float) -> Dict[str, float]:
        """Advanced analysis of click patterns using fuzzy logic"""
        # Normalize variance to 0-1 range
        normalized_variance = min(click_latency_variance / 1000, 1.0)

        # Fuzzy logic thresholds
        very_stable = 0.1
        somewhat_stable = 0.3
        somewhat_erratic = 0.6
        very_erratic = 0.8

        if normalized_variance <= very_stable:
            return {
                "focused": 0.9,
                "methodical": 0.7,
                "distracted": 0.1,
                "erratic": 0.05,
            }
        elif normalized_variance <= somewhat_stable:
            return {
                "focused": 0.6,
                "methodical": 0.8,
                "distracted": 0.2,
                "erratic": 0.1,
            }
        elif normalized_variance <= somewhat_erratic:
            return {
                "focused": 0.3,
                "methodical": 0.4,
                "distracted": 0.6,
                "erratic": 0.5,
            }
        elif normalized_variance <= very_erratic:
            return {
                "focused": 0.1,
                "methodical": 0.2,
                "distracted": 0.8,
                "erratic": 0.7,
            }
        else:
            return {
                "focused": 0.05,
                "methodical": 0.1,
                "distracted": 0.9,
                "erratic": 0.9,
            }

    def detect_state(
        self,
        scroll_speed: float,
        click_delay: float,
        scroll_acceleration: float = 0.0,
        click_latency_variance: float = 0.0,
    ) -> dict:
        """
        Enhanced cognitive state detection with multiple factors.

        Args:
            scroll_speed (float): Pixels per second
            click_delay (float): Milliseconds
            scroll_acceleration (float): Change in pixels per second squared
            click_latency_variance (float): Stability of click intervals

        Returns:
            dict: Enhanced state with fatigue, focus, scattered, engagement, comprehension
        """
        # 1. Base fatigue from interaction intensity
        base_fatigue = min(scroll_speed / 2000, 0.8)

        # 2. Acceleration impact (erratic movement = higher fatigue)
        accel_impact = min(abs(scroll_acceleration) / 500, 0.2)

        # 3. Time-of-day fatigue weighting
        time_factor = self._get_time_of_day_factor()

        # 4. Session duration fatigue
        session_fatigue = self._calculate_session_fatigue()

        # 5. Advanced click pattern analysis
        click_patterns = self._analyze_click_pattern(click_latency_variance)

        # 6. Combined fatigue calculation
        fatigue = min(
            base_fatigue * 0.4  # Base interaction fatigue
            + accel_impact * 0.2  # Erratic movement
            + time_factor * 0.2  # Time of day
            + session_fatigue * 0.2,  # Session duration
            1.0,
        )

        # 7. Focus calculation (inverse of fatigue + click patterns)
        focus_score = max(
            (1.0 - fatigue) * 0.6  # Fatigue inverse
            + click_patterns["focused"] * 0.3  # Click stability
            + click_patterns["methodical"] * 0.1,  # Methodical clicking
            0.0,
        )

        # 8. Scattered/Distracted state
        scattered = max(
            click_patterns["distracted"] * 0.7,  # Click distraction
            click_patterns["erratic"] * 0.3,  # Erratic behavior
            0.0,
        )

        # 9. Engagement level (inverse of fatigue, modulated by click patterns)
        engagement = max(
            (1.0 - fatigue) * 0.5  # Energy level
            + focus_score * 0.3  # Mental clarity
            + (1.0 - scattered) * 0.2,  # Lack of distraction
            0.0,
        )

        # 10. Comprehension estimate (based on focus and engagement)
        comprehension = min(
            focus_score * 0.6  # Mental clarity
            + engagement * 0.4,  # Active participation
            1.0,
        )

        return {
            "fatigue": round(fatigue, 3),
            "focus": round(focus_score, 3),
            "scattered": round(scattered, 3),
            "engagement": round(engagement, 3),
            "comprehension": round(comprehension, 3),
            "session_duration_minutes": round(
                (time.time() - self.session_start) / 60, 1
            ),
            "time_of_day_factor": round(time_factor, 3),
            "click_analysis": click_patterns,
        }

    def log_interaction(self, interaction_data: Dict) -> None:
        """Log interaction data for pattern analysis"""
        self.interaction_history.append({**interaction_data, "timestamp": time.time()})

        # Keep only last 100 interactions to prevent memory issues
        if len(self.interaction_history) > 100:
            self.interaction_history = self.interaction_history[-100:]

    def get_session_summary(self) -> Dict:
        """Get summary of current session"""
        if not self.interaction_history:
            return {"message": "No interactions logged yet"}

        duration = time.time() - self.session_start
        avg_scroll_speed = sum(
            i.get("scroll_speed", 0) for i in self.interaction_history
        ) / len(self.interaction_history)
        avg_click_delay = sum(
            i.get("click_delay", 0) for i in self.interaction_history
        ) / len(self.interaction_history)

        return {
            "session_duration_minutes": round(duration / 60, 1),
            "total_interactions": len(self.interaction_history),
            "avg_scroll_speed": round(avg_scroll_speed, 2),
            "avg_click_delay": round(avg_click_delay, 2),
            "interaction_rate": round(
                len(self.interaction_history) / (duration / 60), 2
            ),  # interactions per minute
        }
