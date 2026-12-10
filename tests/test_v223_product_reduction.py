import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from plugins import PLUGINS


def test_only_four_requested_applications_are_registered():
    assert list(PLUGINS) == ["path", "robot", "air", "line1d"]


def test_all_remaining_applications_support_both_years():
    for cls in PLUGINS.values():
        assert set(cls.years) == {"6º ano", "7º ano"}, cls.id


def test_removed_game_modules_are_absent_from_package():
    for name in ("battle.py", "treasure.py", "race.py"):
        assert not (ROOT / "plugins" / name).exists()


def test_sixth_grade_line_generates_only_nonnegative_targets():
    import tkinter as tk
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("DISPLAY/Xvfb necessário")
    from cartesiana_v2 import App
    app = App(root)
    app.year.set("6º ano")
    app.cartesian.set_year("6º ano")
    app.open_plugin("line1d")
    plugin = app.plugin
    assert plugin._bounds() == (0, 10)
    for mode in plugin._mode_values():
        plugin.mode.set(mode)
        for _ in range(60):
            app.new_round()
            target = app.rounds.state.challenge.target
            assert 0 <= target <= 10
            if plugin.start_value is not None:
                assert 0 <= plugin.start_value <= 10
    app.close()


def test_home_exposes_same_four_apps_in_both_years():
    import tkinter as tk
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("DISPLAY/Xvfb necessário")
    from cartesiana_v2 import App

    def button_count(widget):
        total = 0
        for child in widget.winfo_children():
            if child.winfo_class() == "TButton" and str(child.cget("text")) == "ABRIR":
                total += 1
            total += button_count(child)
        return total

    app = App(root)
    for year in ("6º ano", "7º ano"):
        app.year.set(year)
        app.cartesian.set_year(year)
        app.home()
        root.update_idletasks()
        assert button_count(root) == 4
    app.close()
