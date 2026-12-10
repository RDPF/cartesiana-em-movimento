import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.cartesian import CartesianEngine
from core.gesture import GestureEngine


def test_click_outside_rect_is_rejected():
    e = CartesianEngine('7º ano')
    rect = (70, 40, 500, 470)
    assert e.px_to_coord(5, 5, rect, strict=True) is None
    assert e.px_to_coord(70, 40, rect, strict=True) is not None


def test_hand_swap_reset_stays_blocked_until_open():
    g = GestureEngine(min_confirm_frames=1)
    g.feed_observation((0.4, 0.5), False, 1.0)
    g.set_pointer_hand('Esquerda')
    assert g._confirm_latched
    g.feed_observation((0.4, 0.5), True, 1.1)
    assert not g.consume_confirm()
    g.feed_observation((0.4, 0.5), False, 1.2)
    g.feed_observation((0.4, 0.5), True, 1.3)
    assert g.consume_confirm()
