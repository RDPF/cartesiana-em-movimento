import os
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import tkinter as tk

try:
    _probe = tk.Tk()
    _probe.withdraw()
    _probe.destroy()
except tk.TclError:
    pytest.skip("DISPLAY/Xvfb necessário", allow_module_level=True)

from cartesiana_v2 import App
from core.cartesian import CartesianEngine


def _button_bounds(root, text):
    found = []

    def walk(widget):
        for child in widget.winfo_children():
            try:
                if child.winfo_class() == "TButton" and child.cget("text") == text:
                    found.append(
                        (
                            child.winfo_rootx() - root.winfo_rootx(),
                            child.winfo_rooty() - root.winfo_rooty(),
                            child.winfo_width(),
                            child.winfo_height(),
                        )
                    )
            except tk.TclError:
                pass
            walk(child)

    walk(root)
    return found


def test_home_7th_grade_keeps_all_four_cards_inside_typical_notebook_height():
    root = tk.Tk()
    app = App(root)
    app.font_scale.set("100%")
    app.apply_scale(save=False)
    app.year.set("7º ano")
    app.cartesian.set_year("7º ano")
    root.geometry("1365x705")
    app.home()
    root.update()

    buttons = _button_bounds(root, "ABRIR")
    assert len(buttons) == 4
    assert all(y >= 0 and y + height <= root.winfo_height() for _x, y, _width, height in buttons)

    tools = _button_bounds(root, "Resumo da sessão") + _button_bounds(root, "Diagnóstico")
    assert len(tools) == 2
    assert all(y + height <= root.winfo_height() for _x, y, _width, height in tools)
    app.close()


def test_home_7th_grade_also_fits_minimum_supported_window_at_100_percent():
    root = tk.Tk()
    app = App(root)
    app.font_scale.set("100%")
    app.apply_scale(save=False)
    app.year.set("7º ano")
    app.cartesian.set_year("7º ano")
    root.geometry("960x620")
    app.home()
    root.update()

    buttons = _button_bounds(root, "ABRIR")
    assert len(buttons) == 4
    assert max(y + height for _x, y, _width, height in buttons) <= root.winfo_height()
    app.close()


def test_path_mouse_correct_answer_advances_automatically_and_changes_target():
    root = tk.Tk()
    app = App(root)
    app.year.set("7º ano")
    app.cartesian.set_year("7º ano")
    app.open_plugin("path")
    app.input.set("Mouse")
    app.input_change()
    root.update()

    plugin = app.plugin
    first_round = app.rounds.state.index
    first_target = app.rounds.state.challenge.target
    plugin.handle_selection(first_target, "mouse")
    assert app.rounds.state.finished
    assert app._auto_job is not None
    assert "próximo desafio" in app.status.get().lower()

    deadline = time.monotonic() + 1.4
    while time.monotonic() < deadline and app.rounds.state.index == first_round:
        root.update()
        time.sleep(0.01)

    assert app.rounds.state.index == first_round + 1
    assert not app.rounds.state.finished
    assert app.rounds.state.challenge.target != first_target
    app.close()


def test_path_sixth_grade_never_generates_negative_pair_coordinates():
    root = tk.Tk()
    app = App(root)
    app.year.set("6º ano")
    app.cartesian.set_year("6º ano")
    app.open_plugin("path")
    plugin = app.plugin
    for _ in range(80):
        app.new_round()
        x, y = app.rounds.state.challenge.target
        assert 0 <= x <= 10
        assert 0 <= y <= 10
    app.close()


def test_negative_y_is_rendered_below_x_axis_in_seventh_grade():
    # This is intentional Cartesian behavior, not the regression reported by the user.
    eng = CartesianEngine("7º ano")
    rect = (60, 60, 500, 500)
    _x0, y_origin = eng.coord_to_px(0, 0, rect)
    _x, y_negative = eng.coord_to_px(7, -1, rect)
    assert y_negative > y_origin


def test_home_large_font_keeps_four_apps_reachable():
    root = tk.Tk()
    app = App(root)
    app.font_scale.set("150%")
    app.apply_scale(save=False)
    app.year.set("7º ano")
    app.cartesian.set_year("7º ano")
    root.geometry("1365x705")
    app.home()
    root.update()

    assert len(_button_bounds(root, "ABRIR")) == 4
    region = [int(float(v)) for v in str(app._home_canvas.cget("scrollregion")).split()]
    assert region[3] > app._home_canvas.winfo_height()
    app._home_canvas.yview_moveto(1.0)
    root.update()

    # After scrolling to the bottom, at least the last-row buttons are visibly
    # inside the canvas viewport rather than permanently clipped by the root.
    canvas_top = app._home_canvas.winfo_rooty() - root.winfo_rooty()
    canvas_bottom = canvas_top + app._home_canvas.winfo_height()
    visible_buttons = [
        (x, y, w, h)
        for x, y, w, h in _button_bounds(root, "ABRIR")
        if y + h > canvas_top and y < canvas_bottom
    ]
    assert len(visible_buttons) >= 2
    app.close()
