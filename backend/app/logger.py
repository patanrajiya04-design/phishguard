"""Append one JSON line per analysis. The email body is never written."""
import json
import os
from pathlib import Path

# On Vercel the project folder is read-only, only /tmp can be written (and it is temporary).
DEFAULT_DIR = Path("/tmp") if os.environ.get("VERCEL") else Path(__file__).resolve().parents[2] / "logs"


def log_path() -> Path:
    return Path(os.environ.get("PHISHGUARD_LOG_DIR", DEFAULT_DIR)) / "phishguard.jsonl"


def write_log(report: dict) -> None:
    line = {
        "timestamp": report["timestamp"],
        "analysis_id": report["analysis_id"],
        "verdict": report["verdict"],
        "score": report["score"],
        "sender_domain": report["sender_domain"],
        "triggered_rules": list(dict.fromkeys(f["rule_id"] for f in report["findings"])),
    }
    try:
        path = log_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(line) + "\n")
    except OSError:
        pass  # logging must never break an analysis
