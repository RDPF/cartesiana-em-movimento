import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.gesture import GestureEngine


class FakeHands:
    def close(self):
        self.closed = True


class FakeCap:
    def __init__(self, mode="fail_read"):
        self.mode = mode
        self.read_count = 0
        self.released = False
    def isOpened(self):
        return self.mode != "not_open"
    def set(self, *_args):
        return True
    def read(self):
        self.read_count += 1
        if self.mode == "raise":
            raise RuntimeError("capture failed")
        return False, None
    def release(self):
        self.released = True


def install_fakes(monkeypatch, cap):
    fake_cv2 = SimpleNamespace(
        VideoCapture=lambda _idx: cap,
        CAP_PROP_FOURCC=0,
        CAP_PROP_FRAME_WIDTH=1,
        CAP_PROP_FRAME_HEIGHT=2,
        CAP_PROP_BUFFERSIZE=3,
        VideoWriter_fourcc=lambda *_args: 0,
    )
    fake_hands_api = SimpleNamespace(Hands=lambda **_kwargs: FakeHands(), HAND_CONNECTIONS=())
    fake_mp = SimpleNamespace(solutions=SimpleNamespace(hands=fake_hands_api, drawing_utils=SimpleNamespace(draw_landmarks=lambda *_a, **_k: None)))
    monkeypatch.setitem(sys.modules, "cv2", fake_cv2)
    monkeypatch.setitem(sys.modules, "mediapipe", fake_mp)


def test_failed_reads_sleep_instead_of_busy_loop(monkeypatch):
    cap = FakeCap("fail_read")
    install_fakes(monkeypatch, cap)
    g = GestureEngine()
    g.start_camera()
    time.sleep(0.12)
    assert g.stop_camera(timeout=1.0)
    assert cap.read_count < 12
    assert cap.released


def test_capture_exception_still_releases_device(monkeypatch):
    cap = FakeCap("raise")
    install_fakes(monkeypatch, cap)
    g = GestureEngine()
    g.start_camera()
    time.sleep(0.05)
    g.stop_camera(timeout=1.0)
    assert cap.released
    assert "Erro de câmera" in g.status or g.status == "Câmera desligada"


def test_not_opened_camera_releases_and_exits(monkeypatch):
    cap = FakeCap("not_open")
    install_fakes(monkeypatch, cap)
    g = GestureEngine()
    g.start_camera()
    time.sleep(0.05)
    assert g.stop_camera(timeout=1.0)
    assert cap.read_count == 0
    assert cap.released
