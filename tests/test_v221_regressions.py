import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.gesture import GestureEngine
from core.storage import EventLogger


def test_confirm_event_is_discarded_if_pointer_disappears_before_consumption():
    g = GestureEngine(min_confirm_frames=1)
    g.feed_observation((0.2, 0.2), False, 1.0)  # open: arm
    g.feed_observation((0.2, 0.2), True, 1.1)   # event created
    assert g.confirm
    g.feed_observation(None, True, 1.2)         # pointer disappears before Tk tick
    assert not g.consume_confirm()
    g.feed_observation((0.8, 0.8), True, 1.3)
    assert not g.consume_confirm()


def test_session_summary_distinguishes_same_round_index_across_sessions(tmp_path):
    logger = EventLogger(tmp_path / "logs")
    logger.log("attempt", session_id=1, plugin="path", round=1, correct=True)
    logger.log("attempt", session_id=2, plugin="path", round=1, correct=False)
    summary = logger.summary_by_plugin()
    assert summary["path"]["rounds"] == 2


def test_requirements_do_not_install_two_opencv_distributions():
    text = (ROOT / "requirements.txt").read_text(encoding="utf8")
    assert "mediapipe==0.10.21" in text
    assert "opencv-python" not in "\n".join(
        line for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")
    )


def test_only_integer_line_assigns_ef07ma03():
    for path in (ROOT / "plugins").glob("*.py"):
        if path.name in {"line.py", "common.py"}:
            continue
        assert "EF07MA03" not in path.read_text(encoding="utf8"), path


def test_plugins_do_not_mutate_challenge_prompt_directly():
    for path in (ROOT / "plugins").glob("*.py"):
        assert "state.challenge.prompt =" not in path.read_text(encoding="utf8"), path


def test_all_canvas_text_calls_specify_fill():
    import ast

    for path in (ROOT / "plugins").glob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr != "create_text":
                continue
            keywords = {kw.arg for kw in node.keywords if kw.arg}
            assert "fill" in keywords, f"create_text sem fill explícito em {path.name}:{node.lineno}"


def test_plugins_do_not_hardcode_hex_canvas_colors():
    import re

    pattern = re.compile(r"#[0-9a-fA-F]{3,6}")
    for path in (ROOT / "plugins").glob("*.py"):
        matches = pattern.findall(path.read_text(encoding="utf8"))
        assert matches == [], f"cores fixas em {path.name}: {matches}"


class _FakeHands:
    def close(self):
        pass


class _SlowStopCap:
    def __init__(self, delay=0.08, opened=True):
        self.delay = delay
        self.opened = opened
        self.released = False
        self.reads = 0

    def isOpened(self):
        return self.opened

    def set(self, *_args):
        return True

    def read(self):
        self.reads += 1
        time.sleep(self.delay)
        return False, None

    def release(self):
        self.released = True


def test_camera_restart_is_deferred_until_old_thread_releases(monkeypatch):
    caps = [_SlowStopCap(delay=0.08, opened=True), _SlowStopCap(delay=0.0, opened=False)]
    calls = []

    def make_cap(_idx):
        cap = caps[min(len(calls), len(caps) - 1)]
        calls.append(cap)
        return cap

    fake_cv2 = SimpleNamespace(
        VideoCapture=make_cap,
        CAP_PROP_FOURCC=0,
        CAP_PROP_FRAME_WIDTH=1,
        CAP_PROP_FRAME_HEIGHT=2,
        CAP_PROP_BUFFERSIZE=3,
        VideoWriter_fourcc=lambda *_args: 0,
    )
    fake_hands_api = SimpleNamespace(Hands=lambda **_kwargs: _FakeHands(), HAND_CONNECTIONS=())
    fake_mp = SimpleNamespace(
        solutions=SimpleNamespace(
            hands=fake_hands_api,
            drawing_utils=SimpleNamespace(draw_landmarks=lambda *_a, **_k: None),
        )
    )
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)
    monkeypatch.setitem(sys.modules, "mediapipe", fake_mp)

    g = GestureEngine()
    g.mode = "Gestos"
    assert g.start_camera()
    time.sleep(0.01)
    assert not g.stop_camera(timeout=0.001)
    # A intenção de reiniciar não é perdida enquanto a thread velha termina.
    assert g.start_camera()
    assert g._restart_pending
    time.sleep(0.16)
    # O primeiro dispositivo foi liberado e houve uma segunda tentativa de abertura.
    assert caps[0].released
    assert len(calls) >= 2
    g.stop_camera(timeout=0.2)
