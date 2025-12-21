class NarrativeEngine:
    """
    Narrative Mode
    --------------
    Builds structured, DAG-based content sequences (learning arcs).
    """

    def __init__(self):
        self.arcs = {}

    def add_arc(self, name: str, steps: list):
        """
        Register a learning arc.

        Args:
            name (str): Name of the narrative (e.g. 'Python Basics')
            steps (list): Ordered list of module names
        """
        self.arcs[name] = steps

    def next_step(self, name: str, current_step: str) -> str:
        """Return the next step in the arc, or None."""
        if name not in self.arcs:
            return None
        steps = self.arcs[name]
        if current_step not in steps:
            return steps[0]  # start
        index = steps.index(current_step)
        return steps[index + 1] if index + 1 < len(steps) else None
