"""Plain data classes shared by the parser, the checks and the API."""
from dataclasses import dataclass, field


@dataclass
class Link:
    """A URL found in the email. `text` is what the reader sees (may be empty)."""
    href: str
    text: str = ""


@dataclass
class Attachment:
    """Only the name and type are read. The file itself is never opened."""
    filename: str
    content_type: str


@dataclass
class ParsedEmail:
    subject: str = ""
    from_address: str = ""
    from_domain: str = ""
    reply_to_domain: str = ""
    return_path_domain: str = ""
    authentication_results: str = ""   # Authentication-Results header(s)
    received_spf: str = ""             # Received-SPF header
    links: list[Link] = field(default_factory=list)
    attachments: list[Attachment] = field(default_factory=list)
    text: str = ""                     # subject + body text, used only for language check


@dataclass
class Finding:
    rule_id: str   # short stable name, e.g. "spf_fail"
    title: str     # what was found (short)
    what: str      # details about this email
    why: str       # why it matters
    points: int    # points added to the risk score
