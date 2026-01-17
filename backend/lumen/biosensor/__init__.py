class BioSensorEngine:
    """
    Bio-Sensor Engine
    ------------------
    Interprets user interaction patterns (scroll speed, click delay, etc.)
    to estimate cognitive load states such as fatigue and focus.
    """

    def detect_state(self, scroll_speed: float, click_delay: float, scroll_acceleration: float = 0.0, click_latency_variance: float = 0.0) -> dict:
        """
        Compute fatigue and focus scores based on interaction patterns.

        Args:
            scroll_speed (float): Pixels per second
            click_delay (float): Milliseconds (simulated input)
            scroll_acceleration (float): Change in pixels per second squared
            click_latency_variance (float): Stability of click intervals

        Returns:
            dict: { "fatigue": float, "focus": float, "scattered": float }
        """
        # 1. Fatigue heuristic: Base speed + session intensity
        base_fatigue = min(scroll_speed / 2000, 0.8)
        
        # 2. Acceleration boost (Erratic movement = Fatigue)
        accel_impact = min(abs(scroll_acceleration) / 500, 0.2)
        
        # 3. Focus vs Scattered: Click latency stability
        # High variance in clicks suggests distraction/scattering
        scattered = min(click_latency_variance / 500, 1.0)
        
        # Final combined fatigue
        fatigue = min(base_fatigue + accel_impact, 1.0)
        
        # Focus is inversely proportional to fatigue and scattering
        focus = max(1.0 - (fatigue * 0.7 + scattered * 0.3), 0.0)

        return {
            "fatigue": fatigue,
            "focus": focus,
            "scattered": scattered
        }
