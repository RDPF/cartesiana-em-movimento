import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from plugins import PLUGINS


def test_four_remaining_plugins_are_distinct_classes():
    assert set(PLUGINS) == {"path", "robot", "air", "line1d"}
    assert len({cls.__module__ for cls in PLUGINS.values()}) == 4


def test_removed_games_are_not_shipped_as_plugins():
    assert not (ROOT / "plugins" / "battle.py").exists()
    assert not (ROOT / "plugins" / "treasure.py").exists()
    assert not (ROOT / "plugins" / "race.py").exists()


def test_plugin_descriptions_are_student_facing():
    for cls in PLUGINS.values():
        assert len(getattr(cls, "description", "")) >= 20


def test_path_source_contains_all_four_geometry_modes():
    text = (ROOT / "plugins" / "path.py").read_text(encoding="utf8")
    for mode in ("Polígonos × inteiro", "Simetria", "Translação", "Rotação"):
        assert mode in text
    for code in ("EF07MA19", "EF07MA20", "EF07MA21"):
        assert code in text
