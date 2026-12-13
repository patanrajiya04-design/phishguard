"""Lookalike domains: names that imitate a well-known brand (paypa1, secure-paypal)."""
from app.defang import host_of
from app.models import Finding, ParsedEmail

# brand name -> its real domain. A small demo list, easy to extend.
BRANDS = {
    "paypal": "paypal.com", "microsoft": "microsoft.com", "google": "google.com",
    "amazon": "amazon.com", "apple": "apple.com", "netflix": "netflix.com",
    "facebook": "facebook.com", "linkedin": "linkedin.com", "dropbox": "dropbox.com",
    "docusign": "docusign.com", "instagram": "instagram.com", "outlook": "outlook.com",
}

# Characters attackers swap in: 0 for o, 1 for l, rn for m ...
LOOKALIKES = [("rn", "m"), ("vv", "w"), ("0", "o"), ("1", "l"), ("3", "e"), ("5", "s")]


def normalise(label: str) -> str:
    for fake, real in LOOKALIKES:
        label = label.replace(fake, real)
    return label


def distance(a: str, b: str) -> int:
    """Edit distance (insert, delete, change one letter)."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def imitated_brand(domain: str) -> str:
    """Return the brand this domain imitates, or '' if it looks fine."""
    for brand, real in BRANDS.items():
        if domain == real or domain.endswith("." + real):
            return ""  # this IS the real brand
    labels = domain.split(".")[:-1]  # drop the TLD
    pieces = [p for label in labels for p in [label, *label.split("-")]]
    for brand in BRANDS:
        for piece in pieces:
            fixed = normalise(piece)
            if fixed == brand and piece != brand:
                return brand                      # paypa1, micr0soft
            if piece == brand:
                return brand                      # paypal.example.net
            if len(brand) >= 5 and distance(fixed, brand) == 1:
                return brand                      # paypall, gooogle
    return ""


def check(email: ParsedEmail) -> list[Finding]:
    findings: list[Finding] = []
    brand = imitated_brand(email.from_domain)
    if brand:
        findings.append(Finding(
            "lookalike_sender", "Sender domain imitates a known brand",
            f"{email.from_domain} looks like {BRANDS[brand]}.",
            "Phishers register names that look like real brands so a quick glance is fooled.", 30))
    hosts = {host_of(link.href) for link in email.links}
    for host in sorted(h for h in hosts if h):
        brand = imitated_brand(host)
        if brand:
            findings.append(Finding(
                "lookalike_link", "Link domain imitates a known brand",
                f"A link goes to a host that looks like {BRANDS[brand]}.",
                "Fake login pages usually live on lookalike domains.", 20))
            break  # one finding is enough
    return findings
