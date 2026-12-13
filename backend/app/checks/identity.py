"""Compare the From, Reply-To and Return-Path domains."""
from app.models import Finding, ParsedEmail


def _related(a: str, b: str) -> bool:
    """Same domain, or one is a subdomain of the other."""
    return a == b or a.endswith("." + b) or b.endswith("." + a)


def check(email: ParsedEmail) -> list[Finding]:
    findings: list[Finding] = []
    sender = email.from_domain
    if not sender:
        return [Finding("no_from_domain", "No valid From address",
                        "The From header is missing or has no domain.",
                        "Real mail always says who it is from.", 10)]
    if email.reply_to_domain and not _related(sender, email.reply_to_domain):
        findings.append(Finding(
            "reply_to_mismatch", "Reply-To goes to a different domain",
            f"From is {sender} but replies go to {email.reply_to_domain}.",
            "Attackers show a trusted From address but collect replies elsewhere.", 15))
    if email.return_path_domain and not _related(sender, email.return_path_domain):
        findings.append(Finding(
            "return_path_mismatch", "Return-Path differs from From",
            f"From is {sender} but bounces go to {email.return_path_domain}.",
            "A different envelope sender can mean the From address was forged. "
            "Mail services also do this legitimately, so the points are small.", 10))
    return findings
