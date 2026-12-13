"""Append one JSON line per analysis. The email body is never written."""
import json
import os
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parents[2] / "logs"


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
    path = log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(line) + "\n")
