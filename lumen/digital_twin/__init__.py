class DigitalTwin:
    def __init__(self):
        self.fatigue = 0
        self.knowledge = 0

    def update(self, state):
        self.fatigue = state["fatigue"]
        self.knowledge += (1 - self.fatigue) * 0.15
