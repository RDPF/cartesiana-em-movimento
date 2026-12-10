from dataclasses import dataclass
from typing import Callable


@dataclass
class UIBridge:
    """Interface mínima oferecida aos plugins, sem expor o objeto App."""

    update_status: Callable[[], None]
    schedule: Callable[[int, Callable], object]
    sound: Callable[[bool], None]
    round_finished: Callable[[str, int], None]
    palette: Callable[[], dict]
    new_round: Callable[[], None]
    font: Callable[[str], object]
    scale: Callable[[float], int]


@dataclass
class AppContext:
    cartesian: object
    gesture: object
    rounds: object
    score: object
    persistence: object
    logger: object
    ui: UIBridge

    def submit(self, plugin_id, value, correct, source, *, target=None, finish=None, **extra):
        attempt = self.rounds.submit(value, correct, source, finish=finish)
        if attempt is None:
            return None
        self.score.register(bool(correct))
        state = self.rounds.state
        self.logger.log(
            "attempt",
            session_id=self.rounds.session_id,
            plugin=plugin_id,
            round=state.index,
            value=value,
            target=state.challenge.target if target is None and state.challenge else target,
            correct=bool(correct),
            source=source,
            **extra,
        )
        self.ui.sound(bool(correct))
        self.ui.update_status()
        if state.finished:
            self.ui.round_finished(plugin_id, state.index)
        return attempt
