import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.storage import EventLogger


def test_summary_and_csv_export(tmp_path):
    logger = EventLogger(tmp_path / "logs", max_files=5)
    logger.log("attempt", plugin="path", round=1, correct=True, value=(1, 2))
    logger.log("attempt", plugin="path", round=2, correct=False, value=(3, 4))
    logger.log("attempt", plugin="air", round=1, correct=True, value=(0, 0))
    summary = logger.summary_by_plugin()
    assert summary["path"]["attempts"] == 2
    assert summary["path"]["correct"] == 1
    assert summary["path"]["rounds"] == 2
    out = logger.export_csv(tmp_path / "session.csv")
    assert out.exists()
    text = out.read_text(encoding="utf-8-sig")
    assert "plugin" in text and "path" in text
