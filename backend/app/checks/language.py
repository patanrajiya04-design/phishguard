"""Urgent or pressuring language in the subject and body."""
from app.models import Finding, ParsedEmail

PHRASES = [
    "urgent", "immediately", "act now", "within 24 hours", "within 48 hours",
    "account suspended", "account will be closed", "account has been locked",
    "verify your account", "verify your identity", "confirm your password",
    "final notice", "last warning", "unusual activity", "unauthorized login",
    "gift card", "wire transfer", "click here", "payment failed", "avoid suspension",
]


def check(email: ParsedEmail) -> list[Finding]:
    text = email.text.lower()
    hits = [p for p in PHRASES if p in text]
    if not hits:
        return []
    points = 20 if len(hits) >= 3 else 10
    return [Finding(
        "urgent_language", "Urgent or pressuring language",
        f"Found {len(hits)} phrase(s): " + ", ".join(f"'{h}'" for h in hits[:6]) + ".",
        "Phishing tries to make you act before you think. Real companies rarely threaten a deadline by email.",
        points)]
