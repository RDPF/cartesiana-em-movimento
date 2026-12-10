import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.confirm import ConfirmStateMachine
from core.gesture import GestureEngine


def test_confirm_requires_consecutive_frames():
    sm = ConfirmStateMachine(min_closed_frames=3)
    sm.update(False, True)  # rearma após reset inicial
    assert not sm.update(True, True)
    assert not sm.update(True, True)
    assert sm.update(True, True)
    assert not sm.update(True, True)


def test_no_ghost_confirm_when_pointer_missing():
    sm = ConfirmStateMachine(min_closed_frames=2)
    sm.update(False, True)
    assert not sm.update(True, False)
    assert not sm.update(True, True)
    assert not sm.update(False, True)
    assert not sm.update(True, True)
    assert sm.update(True, True)


def test_reset_requires_open_before_new_confirm():
    sm = ConfirmStateMachine(min_closed_frames=2)
    sm.update(False, True)
    assert not sm.update(True, True)
    sm.reset()
    assert not sm.update(True, True)
    assert not sm.update(True, True)
    sm.update(False, True)
    assert not sm.update(True, True)
    assert sm.update(True, True)


def test_engine_feed_observation_no_pending_confirm():
    g = GestureEngine(min_confirm_frames=2)
    g.feed_observation((0.2, 0.2), False, 1.0)
    g.feed_observation(None, True, 1.1)
    g.feed_observation((0.8, 0.8), True, 1.2)
    assert not g.consume_confirm()
    g.feed_observation((0.8, 0.8), False, 1.3)
    g.feed_observation((0.8, 0.8), True, 1.4)
    g.feed_observation((0.8, 0.8), True, 1.5)
    assert g.consume_confirm()
