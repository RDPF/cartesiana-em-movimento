import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import tkinter as tk
try:
    _probe = tk.Tk(); _probe.withdraw(); _probe.destroy()
except tk.TclError:
    pytest.skip("DISPLAY/Xvfb necessário", allow_module_level=True)

from cartesiana_v2 import App


def test_all_plugins_build_and_start_round():
    root = tk.Tk(); root.withdraw(); app = App(root)
    for year in ("6º ano", "7º ano"):
        app.year.set(year); app.cartesian.set_year(year)
        for pid, cls in list(__import__('plugins').PLUGINS.items()):
            if year not in cls.years:
                continue
            app.open_plugin(pid)
            root.update_idletasks()
            assert app.rounds.state.challenge is not None
            assert app.plugin.id == pid
    app.close()


def test_path_geometry_modes_are_reachable_and_generate_polygons():
    root = tk.Tk(); root.withdraw(); app = App(root)
    app.year.set("7º ano"); app.cartesian.set_year("7º ano")
    app.open_plugin("path"); root.update_idletasks()
    plugin = app.plugin
    for mode, bncc in (("Polígonos × inteiro", "EF07MA19"), ("Simetria", "EF07MA20"), ("Translação", "EF07MA21"), ("Rotação", "EF07MA21")):
        plugin.mode.set(mode)
        plugin.new_round()
        challenge = app.rounds.state.challenge
        assert challenge.meta["bncc"] == bncc
        assert len(challenge.meta["vertices"]) == 3
        assert len(challenge.meta["target_vertices"]) == 3
    app.close()
