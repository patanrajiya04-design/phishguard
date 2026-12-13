"""Suspicious URLs. The URLs are only looked at as text, never opened."""
import re

from app.defang import defang, host_of
from app.models import Finding, ParsedEmail

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly", "rb.gy"}
RISKY_TLDS = {"zip", "mov", "top", "xyz", "click", "country", "gq", "tk", "ml", "cf", "work", "support"}
IP_RE = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def _text_host(text: str) -> str:
    """If the visible link text itself looks like a URL or domain, return its host."""
    t = text.strip().lower()
    if t.startswith(("http://", "https://")):
        return host_of(t)
    m = re.fullmatch(r"(?:www\.)?([a-z0-9-]+(?:\.[a-z0-9-]+)+)(?:/.*)?", t)
    return m.group(1) if m else ""


def _same_site(a: str, b: str) -> bool:
    a, b = a.removeprefix("www."), b.removeprefix("www.")
    return a == b or a.endswith("." + b) or b.endswith("." + a)


def check(email: ParsedEmail) -> list[Finding]:
    found: dict[str, tuple[Finding, list[str]]] = {}

    def add(rule, title, why, points, url):
        if rule not in found:
            found[rule] = (Finding(rule, title, "", why, points), [])
        found[rule][1].append(defang(url))

    for link in email.links:
        url, host = link.href, host_of(link.href)
        if not host:
            continue
        if "@" in url.split("//", 1)[-1].split("/")[0]:
            add("url_userinfo", "URL hides its real host behind '@'",
                "Everything before '@' is ignored by browsers, so the text before it can fake a trusted name.", 20, url)
        if IP_RE.match(host):
            add("url_ip_host", "URL uses a raw IP address",
                "Real companies use domain names. An IP address often means a throwaway server.", 20, url)
        if host.startswith("xn--") or ".xn--" in host:
            add("url_punycode", "URL uses punycode (xn--)",
                "Punycode can draw foreign letters that look like Latin ones, e.g. a Cyrillic 'a'.", 15, url)
        if host in SHORTENERS:
            add("url_shortener", "URL uses a link shortener",
                "A short link hides the real destination.", 10, url)
        if host.rsplit(".", 1)[-1] in RISKY_TLDS:
            add("url_risky_tld", "URL uses a TLD often abused",
                "Some cheap TLDs are used far more often for scams than others.", 10, url)
        if url.lower().startswith("http://"):
            add("url_no_tls", "Link is not encrypted (http)",
                "Login or payment pages should always use https.", 5, url)
        shown = _text_host(link.text)
        if shown and not _same_site(shown, host):
            add("url_text_mismatch", "Link text shows a different site than the real target",
                "The reader sees one address but the click goes to another. A classic phishing trick.", 20, url)

    findings = []
    for finding, urls in found.values():
        finding.what = f"{len(urls)} link(s), for example {urls[0]}"
        findings.append(finding)
    return findings
