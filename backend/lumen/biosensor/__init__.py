class BioSensorEngine:
    """
    Bio-Sensor Engine
    ------------------
    Interprets user interaction patterns (scroll speed, click delay, etc.)
    to estimate cognitive load states such as fatigue and focus.
    """

    def detect_state(self, scroll_speed: float, click_delay: float) -> dict:
        """
        Compute fatigue and focus scores based on interaction patterns.

        Args:
            scroll_speed (float): Pixels per second (simulated input)
            click_delay (float): Milliseconds (simulated input)

        Returns:
            dict: { "fatigue": float, "focus": float }
        """
        fatigue = min(scroll_speed / 1500, 1)  # normalize
        focus = max(1 - fatigue, 0)

        return {
            "fatigue": fatigue,
            "focus": focus,
        }
