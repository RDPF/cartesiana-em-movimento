"""Smoke test estrutural: importa todas as aplicações sem câmera/GUI ativa."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from plugins import PLUGINS
assert {"path", "robot", "air", "line1d"} == set(PLUGINS)
for pid, cls in PLUGINS.items():
    assert cls.id == pid
    assert callable(getattr(cls, "build", None))
    assert callable(getattr(cls, "new_round", None))
print("OK: 4 aplicações registradas e contrato mínimo presente.")
