import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.gesture import GestureEngine


def test_default_gesture_confirmation_requires_four_frames():
    g = GestureEngine()
    g.feed_observation((0.5, 0.5), False, 1.0)
    for i in range(3):
        g.feed_observation((0.5, 0.5), True, 1.1 + i * 0.1)
        assert not g.consume_confirm()
    g.feed_observation((0.5, 0.5), True, 1.5)
    assert g.consume_confirm()
