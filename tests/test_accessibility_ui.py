import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import tkinter as tk
try:
    _probe=tk.Tk(); _probe.withdraw(); _probe.destroy()
except tk.TclError:
    pytest.skip("DISPLAY/Xvfb necessário", allow_module_level=True)

from cartesiana_v2 import App


def test_gesture_success_schedules_auto_advance():
    root=tk.Tk(); root.withdraw(); app=App(root)
    app.open_plugin('air'); root.update_idletasks()
    app.gesture.mode='Gestos'
    target=app.rounds.state.challenge.target
    app.plugin.handle_selection(target,'gesture')
    assert app.rounds.state.finished
    assert app._auto_job is not None
    app.close()


def test_mouse_success_does_not_schedule_auto_advance():
    root=tk.Tk(); root.withdraw(); app=App(root)
    app.open_plugin('air'); root.update_idletasks()
    app.gesture.mode='Mouse'
    target=app.rounds.state.challenge.target
    app.plugin.handle_selection(target,'mouse')
    assert app.rounds.state.finished
    assert app._auto_job is None
    app.close()
