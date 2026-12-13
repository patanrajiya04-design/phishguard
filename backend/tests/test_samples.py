"""Every sample email must give the verdict written in samples/manifest.json."""
import json
from pathlib import Path

import pytest

from app.parser import parse_email
from app.scoring import analyze

SAMPLES = Path(__file__).resolve().parents[2] / "samples"
MANIFEST = json.loads((SAMPLES / "manifest.json").read_text())


@pytest.mark.parametrize("entry", MANIFEST, ids=lambda e: e["id"])
def test_sample_verdict(entry):
    report = analyze(parse_email((SAMPLES / entry["file"]).read_bytes()))
    assert report["verdict"] == entry["expected_verdict"], report


def test_samples_only_use_example_domains():
    import re
    allowed = ("example.com", "example.net", "example.org")
    for entry in MANIFEST:
        text = (SAMPLES / entry["file"]).read_text()
        for domain in re.findall(r"@([A-Za-z0-9.-]+)", text):
            assert domain.endswith(allowed), (entry["id"], domain)
