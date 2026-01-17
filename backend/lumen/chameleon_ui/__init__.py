class ChameleonUI:
    """
    Chameleon Interface
    -------------------
    Generates dynamic UI themes based on content metadata and user state.
    """

    def get_theme(self, content: dict, twin_state: dict) -> dict:
        """
        Determine UI theme properties with generative CSS.
        """
        fatigue = twin_state.get("fatigue", 0.0)
        focus = twin_state.get("focus", 1.0)
        mood = content.get("mood", "educational")
        
        theme = {
            "mode": "default",
            "background": "#1F2937",
            "text": "#F9FAFB",
            "accent": "#6366F1",
            "glass_opacity": "0.1",
            "blur": "10px",
            "css_variables": {}
        }

        # 1. Base Mode Logic
        if fatigue > 0.7:
            theme.update({
                "mode": "rest",
                "background": "#0F172A", 
                "text": "#94A3B8",
                "accent": "#38BDF8",
                "blur": "20px"
            })
        elif focus > 0.8:
            theme.update({
                "mode": "focus",
                "background": "#FFFFFF",
                "text": "#0F172A",
                "accent": "#4F46E5",
                "glass_opacity": "0.05"
            })

        # 2. Emotional Resonance (Mood-based accents)
        mood_accents = {
            "inspiring": "#F59E0B", # Amber
            "calming": "#10B981",   # Emerald
            "intense": "#EF4444",   # Red
            "educational": "#3B82F6", # Blue
            "entertaining": "#EC4899" # Pink
        }
        
        if mood in mood_accents:
            theme["accent"] = mood_accents[mood]

        # 3. Generative CSS logic (e.g., custom gradient based on state)
        primary = theme["background"]
        secondary = theme["accent"]
        
        theme["css_variables"] = {
            "--lumen-bg": primary,
            "--lumen-text": theme["text"],
            "--lumen-accent": secondary,
            "--lumen-glass": f"rgba(255, 255, 255, {theme['glass_opacity']})",
            "--lumen-gradient": f"linear-gradient(135deg, {primary} 0%, {secondary}44 100%)",
            "--lumen-glow": f"0 0 20px {secondary}33"
        }

        return theme
