import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.models import Challenge
from core.rounds import RoundManager
from core.scoring import ScoreManager


def test_fifty_rounds_do_not_leak_attempts_or_finished_state():
    rounds = RoundManager()
    score = ScoreManager()
    for i in range(50):
        rounds.start(Challenge(f"r{i}", i))
        assert rounds.state.index == i + 1
        assert rounds.state.attempts == []
        assert not rounds.state.finished
        rounds.submit(-1, False, "test")
        score.register(False)
        rounds.submit(i, True, "test")
        score.register(True)
        assert rounds.state.finished
        assert len(rounds.state.attempts) == 2
    assert score.attempts == 100
    assert score.correct == 50
