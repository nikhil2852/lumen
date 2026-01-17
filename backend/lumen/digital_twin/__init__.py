from collections import deque
from lumen.models import UserBehaviorSignal

class DigitalTwin:
    """
    Digital Twin Core
    ------------------
    Maintains a live cognitive model of the user, including fatigue,
    focus, knowledge growth, and dopamine load.
    Includes state stabilization to prevent rapid UI flickering.
    """

    def __init__(self):
        # Buffer for stabilization (Smoothing over time)
        self.history_fatigue = deque(maxlen=20) 
        self.history_focus = deque(maxlen=20)
        
        # Instantaneous State
        self.fatigue = 0.0
        self.focus = 1.0
        
        self.knowledge = 0.0
        self.dopamine = 0.5  # baseline
        self.interaction_count = 0

    def process_signal(self, signal: UserBehaviorSignal, sensor_state: dict = None):
        """
        Processes high-frequency behavioral signals to evolve cognitive state.
        """
        self.interaction_count += 1
        
        # 1. Update Fatigue based on sensor state if provided, else heuristic
        if sensor_state:
            self.fatigue = sensor_state.get("fatigue", self.fatigue)
            self.focus = sensor_state.get("focus", self.focus)
            # You could also store 'scattered' if we add it to the state model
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
        Update the twin state based on new Bio-Sensor results.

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
        if not self.history_fatigue: return self.fatigue
        return sum(self.history_fatigue) / len(self.history_fatigue)

    def _get_avg_focus(self):
        if not self.history_focus: return self.focus
        return sum(self.history_focus) / len(self.history_focus)

    def snapshot(self) -> dict:
        """Return a snapshot of the user's cognitive state."""
        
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
            "fatigue": avg_fatigue, # Return smoothed values to UI
            "focus": avg_focus,
            "knowledge": self.knowledge,
            "dopamine": self.dopamine,
            "mode": mode
        }
