"""Turn raw email bytes into a ParsedEmail.

Safety: this module only reads text. It never fetches a URL, never opens an
attachment and never renders HTML. HTML is read as plain tags with
html.parser to pull out links and visible text.
"""
import re
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from html.parser import HTMLParser

from app.models import Attachment, Link, ParsedEmail

MAX_BYTES = 1_000_000  # 1 MB limit for uploads and pasted text

URL_RE = re.compile(r"""https?://[^\s<>"')\]]+""", re.IGNORECASE)


class InvalidEmail(ValueError):
    """Raised when the input is empty, too big or does not look like an email."""


def domain_of(address: str) -> str:
    """Return the lowercase domain of 'Name <user@Domain.com>' or ''."""
    _, addr = parseaddr(address or "")
    if "@" not in addr:
        return ""
    return addr.rsplit("@", 1)[1].strip().lower().rstrip(">")


class _HtmlReader(HTMLParser):
    """Collects <a href> links with their visible text, plus all visible text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[Link] = []
        self.text_parts: list[str] = []
        self._open: Link | None = None
        self._skip = 0  # inside <script> or <style>

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        elif tag == "a":
            href = dict(attrs).get("href") or ""
            if href.lower().startswith(("http://", "https://")):
                self._open = Link(href=href)
                self.links.append(self._open)

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        elif tag == "a":
            self._open = None

    def handle_data(self, data):
        if self._skip:
            return
        self.text_parts.append(data)
        if self._open is not None:
            self._open.text += data


def validate(raw: bytes) -> None:
    if not raw or not raw.strip():
        raise InvalidEmail("The email is empty.")
    if len(raw) > MAX_BYTES:
        raise InvalidEmail(f"The email is larger than {MAX_BYTES // 1000} KB.")
    if b"\x00" in raw[:2000]:
        raise InvalidEmail("This looks like a binary file, not an email.")
    head = raw[:5000].decode("utf-8", errors="ignore")
    if not re.search(r"^[A-Za-z][A-Za-z0-9-]*:\s", head, re.MULTILINE):
        raise InvalidEmail("No email headers found (expected lines like 'From: ...').")


def parse_email(raw: bytes) -> ParsedEmail:
    validate(raw)
    msg = BytesParser(policy=policy.default).parsebytes(raw)

    email = ParsedEmail()
    email.subject = str(msg.get("Subject", "") or "")
    email.from_address = parseaddr(str(msg.get("From", "") or ""))[1].lower()
    email.from_domain = domain_of(str(msg.get("From", "") or ""))
    email.reply_to_domain = domain_of(str(msg.get("Reply-To", "") or ""))
    email.return_path_domain = domain_of(str(msg.get("Return-Path", "") or ""))
    email.authentication_results = "\n".join(
        str(v) for v in msg.get_all("Authentication-Results", [])
    )
    email.received_spf = "\n".join(str(v) for v in msg.get_all("Received-SPF", []))

    text_parts = [email.subject]
    for part in msg.walk():
        if part.is_multipart():
            continue
        filename = part.get_filename()
        ctype = part.get_content_type()
        if filename:
            email.attachments.append(Attachment(filename=str(filename), content_type=ctype))
            continue  # never read attachment content
        if ctype not in ("text/plain", "text/html"):
            continue
        try:
            content = part.get_content()
        except Exception:
            continue
        if ctype == "text/html":
            reader = _HtmlReader()
            reader.feed(content)
            email.links.extend(reader.links)
            text_parts.append(" ".join(reader.text_parts))
        else:
            text_parts.append(content)
            email.links.extend(Link(href=u) for u in URL_RE.findall(content))

    email.text = "\n".join(text_parts)
    return email
