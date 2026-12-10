import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.storage import Persistence


def test_corrupt_non_dict_config_returns_empty_dict(tmp_path):
    p = Persistence(tmp_path)
    p.path.write_text(json.dumps(["not", "a", "dict"]), encoding="utf8")
    assert p.load() == {}


def test_atomic_save_and_load(tmp_path):
    p = Persistence(tmp_path)
    p.save({"year": "7º ano"})
    assert p.load()["year"] == "7º ano"
    assert not p.path.with_suffix(".tmp").exists()
