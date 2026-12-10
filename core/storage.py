import csv
import json
import time
from collections import defaultdict
from pathlib import Path


class Persistence:
    def __init__(self, directory=None):
        self.dir = Path(directory) if directory else Path.home() / ".cartesiana_em_movimento"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / "config_v2.json"

    def load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf8"))
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    def save(self, data):
        if not isinstance(data, dict):
            raise TypeError("configuração deve ser um dicionário")
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
        tmp.replace(self.path)


class EventLogger:
    def __init__(self, directory=None, max_files=30):
        base = Path(directory) if directory else Path.home() / ".cartesiana_em_movimento" / "logs"
        base.mkdir(parents=True, exist_ok=True)
        self.dir = base
        self.max_files = max(3, int(max_files))
        stamp = time.strftime("%Y%m%d_%H%M%S")
        self.path = base / f"session_{stamp}_{time.time_ns() % 1_000_000:06d}.jsonl"
        self._rows = []
        self._rotate()

    def _rotate(self):
        files = sorted(self.dir.glob("session_*.jsonl"), key=lambda p: p.stat().st_mtime)
        for old in files[: max(0, len(files) - self.max_files + 1)]:
            try:
                old.unlink()
            except OSError:
                pass

    def log(self, event, **data):
        row = {"ts": time.time(), "event": event, **data}
        self._rows.append(row)
        try:
            with self.path.open("a", encoding="utf8") as file:
                file.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        except OSError:
            # Logging nunca deve derrubar uma atividade em sala.
            pass

    def rows(self):
        return tuple(dict(row) for row in self._rows)

    def summary_by_plugin(self):
        result = defaultdict(lambda: {"attempts": 0, "correct": 0, "rounds": set()})
        for row in self._rows:
            if row.get("event") != "attempt":
                continue
            plugin = row.get("plugin", "?")
            item = result[plugin]
            item["attempts"] += 1
            item["correct"] += int(bool(row.get("correct")))
            if row.get("round") is not None:
                item["rounds"].add((row.get("session_id", 0), row.get("round")))
        final = {}
        for plugin, item in result.items():
            attempts = item["attempts"]
            final[plugin] = {
                "attempts": attempts,
                "correct": item["correct"],
                "rounds": len(item["rounds"]),
                "accuracy": item["correct"] / attempts if attempts else 0.0,
            }
        return final

    def export_csv(self, path):
        path = Path(path)
        fields = []
        for row in self._rows:
            for key in row:
                if key not in fields:
                    fields.append(key)
        with path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=fields or ["ts", "event"])
            writer.writeheader()
            for row in self._rows:
                writer.writerow({k: row.get(k) for k in fields})
        return path
