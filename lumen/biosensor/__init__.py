class BioSensorEngine:
    def detect_state(self, scroll_speed, click_delay):
        fatigue = min(scroll_speed / 1500, 1)
        focus = max(1 - fatigue, 0)
        return {"fatigue": fatigue, "focus": focus}
