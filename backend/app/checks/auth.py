"""SPF, DKIM and DMARC results, read from headers the receiving server added."""
import re

from app.models import Finding, ParsedEmail

# (rule name, points when it fails, what the protocol does)
PROTOCOLS = {
    "spf": (20, "SPF checks that the sending server is allowed to send for the domain."),
    "dkim": (15, "DKIM checks that the message was signed by the domain and not changed."),
    "dmarc": (20, "DMARC tells receivers what to do when SPF and DKIM do not match the From domain."),
}


def _result(headers: str, name: str) -> str:
    m = re.search(rf"\b{name}\s*=\s*([a-z]+)", headers, re.IGNORECASE)
    return m.group(1).lower() if m else ""


def check(email: ParsedEmail) -> list[Finding]:
    findings: list[Finding] = []
    results = {name: _result(email.authentication_results, name) for name in PROTOCOLS}
    if not results["spf"] and email.received_spf:
        results["spf"] = email.received_spf.split()[0].lower()

    if not any(results.values()):
        return [Finding(
            "no_auth_results", "No SPF/DKIM/DMARC results in headers",
            "The headers have no Authentication-Results or Received-SPF line.",
            "Without these results we cannot tell if the sender is real. "
            "Saved or forwarded emails often lose them.", 5)]

    for name, (points, explain) in PROTOCOLS.items():
        value = results[name]
        if value in ("fail", "permerror", "temperror"):
            findings.append(Finding(
                f"{name}_fail", f"{name.upper()} failed",
                f"{name.upper()} result is '{value}'.",
                f"{explain} A failure means the sender may be pretending to be someone else.",
                points))
        elif value in ("softfail", "none", "neutral") and name != "dkim":
            findings.append(Finding(
                f"{name}_weak", f"{name.upper()} is not a pass",
                f"{name.upper()} result is '{value}'.",
                f"{explain} A non-pass result gives weak proof that the sender is real.",
                points // 2))
    return findings
