import pytest

from app.parser import MAX_BYTES, InvalidEmail, domain_of, parse_email

SIMPLE = b"""From: "Support" <help@Example.com>
Reply-To: other@example.net
Return-Path: <bounce@example.org>
Subject: Hello
Authentication-Results: mx.example.com; spf=pass; dkim=pass; dmarc=pass
Content-Type: text/plain

Visit http://example.com/a now.
"""

HTML = b"""From: a@example.com
Subject: Hi
MIME-Version: 1.0
Content-Type: multipart/mixed; boundary="b"

--b
Content-Type: text/html

<html><body><a href="http://evil.example.net/x">http://good.example.com</a>
<script>var x = 1;</script>Click</body></html>
--b
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="invoice.pdf.exe"

AAAA
--b--
"""


def test_domain_of():
    assert domain_of('"A" <x@Example.COM>') == "example.com"
    assert domain_of("nonsense") == ""


def test_headers_and_links():
    e = parse_email(SIMPLE)
    assert e.from_domain == "example.com"
    assert e.reply_to_domain == "example.net"
    assert e.return_path_domain == "example.org"
    assert "spf=pass" in e.authentication_results
    assert [l.href for l in e.links] == ["http://example.com/a"]


def test_html_link_text_and_attachment():
    e = parse_email(HTML)
    assert e.links[0].href == "http://evil.example.net/x"
    assert e.links[0].text == "http://good.example.com"
    assert "var x" not in e.text            # script is ignored
    assert e.attachments[0].filename == "invoice.pdf.exe"


@pytest.mark.parametrize("raw", [b"", b"   \n", b"just some words", b"\x00\x01\x02" * 50])
def test_rejects_bad_input(raw):
    with pytest.raises(InvalidEmail):
        parse_email(raw)


def test_rejects_too_big():
    with pytest.raises(InvalidEmail):
        parse_email(b"From: a@example.com\n\n" + b"x" * MAX_BYTES)
