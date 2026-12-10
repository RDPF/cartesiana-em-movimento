import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from plugins.line import IntegerLinePlugin


def test_line_name_is_curricularly_specific_by_year():
    assert IntegerLinePlugin.title_for_year("6º ano") == "Reta Numérica"
    assert IntegerLinePlugin.title_for_year("7º ano") == "Reta dos Inteiros"


def test_line_description_is_specific_by_year():
    assert "naturais" in IntegerLinePlugin.description_for_year("6º ano").lower()
    assert "inteiros" in IntegerLinePlugin.description_for_year("7º ano").lower()


def test_home_and_activity_title_follow_selected_year():
    import tkinter as tk
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("DISPLAY/Xvfb necessário")

    from cartesiana_v2 import App

    def texts(widget):
        values = []
        for child in widget.winfo_children():
            try:
                value = child.cget("text")
            except (tk.TclError, KeyError):
                value = ""
            if value:
                values.append(str(value))
            values.extend(texts(child))
        return values

    app = App(root)
    for year, expected, forbidden in (
        ("6º ano", "Reta Numérica", "Reta dos Inteiros"),
        ("7º ano", "Reta dos Inteiros", "Reta Numérica"),
    ):
        app.year.set(year)
        app.cartesian.set_year(year)
        app.home()
        root.update_idletasks()
        visible = texts(root)
        assert expected in visible
        assert forbidden not in visible

        app.open_plugin("line1d")
        root.update_idletasks()
        assert expected in texts(root)

    app.close()
