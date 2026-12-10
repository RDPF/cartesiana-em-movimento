from .models import Attempt, RoundState


class RoundManager:
    def __init__(self):
        self.state = RoundState()
        self._last_target = None
        self.session_id = 0

    @property
    def last_target(self):
        return self._last_target

    def start(self, challenge):
        if challenge is None:
            raise ValueError("challenge não pode ser None")
        self.state = RoundState(index=self.state.index + 1, challenge=challenge)
        self._last_target = challenge.target
        return self.state

    def update_prompt(self, prompt):
        if not self.state.challenge:
            raise RuntimeError("não há rodada ativa")
        self.state.challenge.prompt = str(prompt)
        return self.state.challenge.prompt

    def submit(self, value, correct, source, *, finish=None):
        if not self.state.challenge:
            raise RuntimeError("não há rodada ativa")
        if self.state.finished:
            return None
        attempt = Attempt(value, bool(correct), source)
        self.state.attempts.append(attempt)
        should_finish = bool(correct) if finish is None else bool(finish)
        if should_finish:
            self.state.finished = True
        return attempt

    def reset(self, keep_index=False):
        index = self.state.index if keep_index else 0
        self.state = RoundState(index=index)
        self._last_target = None
        self.session_id += 1

    @property
    def active(self):
        return self.state.challenge is not None and not self.state.finished
