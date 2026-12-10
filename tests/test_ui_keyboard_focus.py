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


def _walk(widget):
    yield widget
    for child in widget.winfo_children():
        yield from _walk(child)


def test_space_on_new_round_button_does_not_submit_zero_zero():
    root=tk.Tk(); app=App(root); app.open_plugin('air'); root.update()
    app.input.set('Teclado'); app.input_change(); root.update()
    button=next(w for w in _walk(root) if w.winfo_class() == 'TButton' and str(w.cget('text')) == 'Novo desafio')
    old_index=app.rounds.state.index
    button.focus_force(); root.update()
    button.event_generate('<KeyPress-space>'); button.event_generate('<KeyRelease-space>'); root.update()
    assert app.rounds.state.index in (old_index, old_index + 1)
    assert len(app.rounds.state.attempts) == 0
    app.close()


def test_input_change_returns_focus_to_canvas():
    root=tk.Tk(); app=App(root); app.open_plugin('air'); root.update()
    app.input.set('Teclado'); app.input_change(); root.update()
    assert root.focus_get() == app.plugin.canvas
    app.close()
