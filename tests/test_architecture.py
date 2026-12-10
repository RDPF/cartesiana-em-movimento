import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def test_plugins_do_not_receive_or_access_app():
    for path in (ROOT / "plugins").glob("*.py"):
        text = path.read_text(encoding="utf8")
        assert "ctx.app" not in text, path


def test_no_bind_all_in_plugins():
    for path in (ROOT / "plugins").glob("*.py"):
        text = path.read_text(encoding="utf8")
        assert "bind_all(" not in text, path
