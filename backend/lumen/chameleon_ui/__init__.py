class ChameleonUI:
    """
    Chameleon Interface
    -------------------
    Generates dynamic UI themes based on content metadata and user state.
    """

    def get_theme(self, content: dict, twin_state: dict) -> dict:
        """
        Determine UI theme properties.

        Args:
            content (dict): A content item (metadata)
            twin_state (dict): Cognitive state snapshot

        Returns:
            dict: {"background": str, "text_color": str, "accent": str }
        """
        if twin_state["fatigue"] > 0.7:
            return {
                "background": "#F3F4F6",
                "text_color": "#374151",
                "accent": "#9CA3AF",
                "mode": "rest",
            }

        if content.get("type") == "educational":
            return {
                "background": "#FFFFFF",
                "text_color": "#1E3A8A",
                "accent": "#3B82F6",
                "mode": "focus",
            }

        return {
            "background": "#1F2937",
            "text_color": "#F9FAFB",
            "accent": "#4B5563",
            "mode": "immersion",
        }
