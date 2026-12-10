class ScoreManager:
    def __init__(self):
        self.reset()

    def reset(self):
        self.correct = 0
        self.attempts = 0
        self.streak = 0
        self.points = 0

    def register(self, correct):
        self.attempts += 1
        if correct:
            self.correct += 1
            self.streak += 1
            self.points += 100 + 10 * min(self.streak, 10)
        else:
            self.streak = 0

    @property
    def accuracy(self):
        return self.correct / self.attempts if self.attempts else 0.0
