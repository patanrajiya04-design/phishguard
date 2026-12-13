"""PhishGuard API. Run with: uvicorn app.main:app"""
import json
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles

from app.logger import write_log
from app.parser import MAX_BYTES, InvalidEmail, parse_email
from app.scoring import analyze

ROOT = Path(__file__).resolve().parents[2]
SAMPLES_DIR = ROOT / "samples"
FRONTEND_DIST = ROOT / "frontend" / "dist"

app = FastAPI(title="PhishGuard", version="0.1.0")


def _run(raw: bytes) -> dict:
    try:
        report = analyze(parse_email(raw))
    except InvalidEmail as err:
        raise HTTPException(status_code=422, detail=str(err))
    write_log(report)
    return report


def _manifest() -> list[dict]:
    path = SAMPLES_DIR / "manifest.json"
    return json.loads(path.read_text()) if path.exists() else []


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze_email(file: UploadFile | None = File(None), text: str | None = Form(None)) -> dict:
    """Send either an .eml file or pasted raw text."""
    if file is not None:
        raw = await file.read(MAX_BYTES + 1)  # read one byte extra to detect "too big"
    elif text is not None:
        raw = text.encode("utf-8")
    else:
        raise HTTPException(status_code=422, detail="Send a file or pasted text.")
    return _run(raw)


@app.get("/api/samples")
def list_samples() -> list[dict]:
    return _manifest()


@app.post("/api/samples/{sample_id}/analyze")
def analyze_sample(sample_id: str) -> dict:
    # Only ids listed in the manifest are allowed, so no path can be injected.
    entry = next((s for s in _manifest() if s["id"] == sample_id), None)
    if entry is None:
        raise HTTPException(status_code=404, detail="Unknown sample.")
    return _run((SAMPLES_DIR / entry["file"]).read_bytes())


# Serve the built React app from the same server, so one command runs everything.
# This is added last so the /api routes above win.
if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
