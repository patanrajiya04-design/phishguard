"""Run every check, add up the points and pick a verdict."""
import uuid
from datetime import datetime, timezone

from app.checks import attachments, auth, domains, identity, language, urls
from app.defang import defang
from app.models import Finding, ParsedEmail

CHECKS = [auth, identity, domains, urls, language, attachments]

# Score ranges. The README table is copied from these numbers.
SUSPICIOUS_FROM = 25
MALICIOUS_FROM = 60


def verdict_for(score: int) -> str:
    if score >= MALICIOUS_FROM:
        return "Malicious"
    if score >= SUSPICIOUS_FROM:
        return "Suspicious"
    return "Safe"


def analyze(email: ParsedEmail) -> dict:
    findings: list[Finding] = []
    for module in CHECKS:
        findings.extend(module.check(email))
    findings.sort(key=lambda f: f.points, reverse=True)

    score = min(100, sum(f.points for f in findings))
    return {
        "analysis_id": uuid.uuid4().hex[:12],
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "verdict": verdict_for(score),
        "score": score,
        "sender_domain": email.from_domain,
        "subject": email.subject,
        "findings": [f.__dict__ for f in findings],
        "urls": sorted({defang(link.href) for link in email.links}),
        "attachments": [a.filename for a in email.attachments],
    }
