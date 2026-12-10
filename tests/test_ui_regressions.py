import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import tkinter as tk
try:
    _probe = tk.Tk()
    _probe.withdraw()
    _probe.destroy()
except tk.TclError:
    pytest.skip("testes Tk requerem DISPLAY/Xvfb funcional", allow_module_level=True)

from cartesiana_v2 import App


def make_app():
    root = tk.Tk()
    root.withdraw()
    app = App(root)
    root.update_idletasks()
    return root, app


def test_tick_survives_plugin_exception():
    root, app = make_app()
    class Broken:
        id = "broken"
        def tick(self):
            raise RuntimeError("boom")
        def close(self):
            pass
    app.plugin = Broken()
    app.tick()
    assert app._tick_job is not None
    assert "continua ativo" in app.status.get()
    app.close()


def test_grid_click_outside_does_not_submit():
    root, app = make_app()
    app.open_plugin("air")
    root.update_idletasks()
    plugin = app.plugin
    app.input.set("Mouse")
    app.input_change()
    before = len(app.rounds.state.attempts)
    plugin.mouse_click(SimpleNamespace(x=1, y=1))
    assert len(app.rounds.state.attempts) == before
    app.close()


def test_line_click_ignored_in_keyboard_mode():
    root, app = make_app()
    app.year.set("7º ano")
    app.cartesian.set_year("7º ano")
    app.open_plugin("line1d")
    root.update_idletasks()
    app.input.set("Teclado")
    app.input_change()
    before = len(app.rounds.state.attempts)
    app.plugin.mouse_click(SimpleNamespace(x=200, y=200))
    assert len(app.rounds.state.attempts) == before
    app.close()
