"""Make URLs safe to show: hxxp://example[.]com. A defanged URL cannot be clicked."""
import re


def defang(url: str) -> str:
    url = re.sub(r"^http", "hxxp", url.strip(), flags=re.IGNORECASE)
    m = re.match(r"^(hxxps?://)([^/?#]*)(.*)$", url, flags=re.IGNORECASE | re.DOTALL)
    if not m:
        return url.replace(".", "[.]")
    scheme, host, rest = m.groups()
    return scheme + host.replace(".", "[.]") + rest


def host_of(url: str) -> str:
    """Host part of a URL, lowercase, without port or user info."""
    m = re.match(r"^[a-z]+://([^/?#]*)", url.strip(), flags=re.IGNORECASE)
    if not m:
        return ""
    netloc = m.group(1).rsplit("@", 1)[-1]
    return netloc.split(":")[0].lower()
