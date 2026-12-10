import sys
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


def _move_robot_program_to_goal(plugin):
    guard = 0
    while plugin.planned_position() != plugin.goal and guard < 100:
        x, y = plugin.planned_position()
        gx, gy = plugin.goal
        if x != gx:
            plugin.keymove(1 if gx > x else -1, 0)
        else:
            plugin.keymove(0, 1 if gy > y else -1)
        guard += 1
    assert plugin.planned_position() == plugin.goal


def test_robot_is_complete_with_keyboard_only():
    root = tk.Tk()
    app = App(root)
    app.open_plugin("robot")
    app.input.set("Teclado")
    app.input_change()
    root.update()
    plugin = app.plugin
    _move_robot_program_to_goal(plugin)
    plugin.commit_cursor("keyboard")
    assert app.rounds.state.finished
    assert app.rounds.state.attempts[-1].source == "keyboard"
    app.close()


def test_robot_is_complete_with_gesture_semantics_only():
    root = tk.Tk()
    app = App(root)
    app.open_plugin("robot")
    app.gesture.mode = "Gestos"
    plugin = app.plugin
    guard = 0
    while plugin.planned_position() != plugin.goal and guard < 100:
        plugin.cursor = plugin.goal
        plugin.commit_cursor("gesture")
        guard += 1
    assert plugin.planned_position() == plugin.goal
    plugin.cursor = plugin.planned_position()
    plugin.commit_cursor("gesture")
    assert app.rounds.state.finished
    assert app.rounds.state.attempts[-1].source == "gesture"
    app.close()


def test_path_mode_change_uses_app_round_lifecycle_and_restores_focus():
    root = tk.Tk()
    app = App(root)
    app.year.set("7º ano")
    app.cartesian.set_year("7º ano")
    app.open_plugin("path")
    root.update()
    plugin = app.plugin
    before = app.rounds.state.index
    count_before = sum(1 for row in app.logger.rows() if row.get("event") == "round_start")
    plugin.mode.set("Simetria")
    plugin.mode_box.event_generate("<<ComboboxSelected>>")
    root.update()
    count_after = sum(1 for row in app.logger.rows() if row.get("event") == "round_start")
    assert app.rounds.state.index == before + 1
    assert count_after == count_before + 1
    assert root.focus_get() == plugin.canvas
    app.close()


def test_line_mode_change_uses_app_round_lifecycle_and_restores_focus():
    root = tk.Tk()
    app = App(root)
    app.year.set("7º ano")
    app.cartesian.set_year("7º ano")
    app.open_plugin("line1d")
    root.update()
    plugin = app.plugin
    before = app.rounds.state.index
    # Locate plugin activity combobox and generate the actual UI event.
    combos = [w for w in plugin.frame.winfo_children() if w.winfo_class() == "TFrame"]
    activity_box = None
    for frame in combos:
        for child in frame.winfo_children():
            if child.winfo_class() == "TCombobox":
                activity_box = child
                break
    assert activity_box is not None
    plugin.mode.set("Adição e subtração")
    activity_box.event_generate("<<ComboboxSelected>>")
    root.update()
    assert app.rounds.state.index == before + 1
    assert root.focus_get() == plugin.canvas
    app.close()


def test_high_contrast_uses_palette_for_canvas_text_and_ttk_labels():
    root = tk.Tk()
    app = App(root)
    app.high_contrast.set(True)
    app.contrast_change()
    assert app.theme.style.lookup("TLabel", "foreground") == "#ffffff"
    for pid in ("path", "robot", "air", "line1d"):
        app.open_plugin(pid)
        root.update_idletasks()
        app.plugin.draw()
        root.update_idletasks()
        canvas = app.plugin.canvas
        for item in canvas.find_all():
            if canvas.type(item) == "text":
                fill = canvas.itemcget(item, "fill")
                assert fill, (pid, item)
    app.close()


def test_font_scale_changes_named_fonts_and_canvas_scale_immediately():
    root = tk.Tk()
    app = App(root)
    app.open_plugin("path")
    app.font_scale.set("100%")
    app.apply_scale(save=False)
    root.update_idletasks()
    base_font = abs(int(app.theme.font("title").actual("size")))
    base_px = app.ctx.ui.scale(12)
    app.font_scale.set("150%")
    app.apply_scale(save=False)
    root.update_idletasks()
    assert abs(int(app.theme.font("title").actual("size"))) > base_font
    assert app.ctx.ui.scale(12) > base_px
    app.close()


def test_air_prompt_requires_calculation_and_does_not_print_answer():
    root = tk.Tk()
    app = App(root)
    for year in ("6º ano", "7º ano"):
        app.year.set(year)
        app.cartesian.set_year(year)
        app.open_plugin("air")
        root.update_idletasks()
        challenge = app.rounds.state.challenge
        assert str(challenge.target) not in challenge.prompt
        assert "destino" not in challenge.prompt.lower() or str(challenge.target) not in challenge.prompt
    app.close()


def test_bncc_metadata_for_7th_grade_cartesian_games_is_not_ef07ma03():
    root = tk.Tk()
    app = App(root)
    app.year.set("7º ano")
    app.cartesian.set_year("7º ano")
    for pid in ("path", "robot", "air"):
        app.open_plugin(pid)
        root.update_idletasks()
        assert app.rounds.state.challenge.meta.get("bncc") != "EF07MA03", pid
    app.open_plugin("line1d")
    assert app.rounds.state.challenge.meta.get("bncc") == "EF07MA03"
    app.close()



def test_line_is_available_in_both_school_years():
    root = tk.Tk()
    app = App(root)
    for year in ("6º ano", "7º ano"):
        app.year.set(year)
        app.cartesian.set_year(year)
        app.open_plugin("line1d")
        assert year in app.plugin.years
    app.close()
