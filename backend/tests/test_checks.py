from app.checks import attachments, auth, domains, identity, language, urls
from app.defang import defang, host_of
from app.models import Attachment, Link, ParsedEmail


def ids(findings):
    return {f.rule_id for f in findings}


def test_defang():
    assert defang("http://example.com/a.b") == "hxxp://example[.]com/a.b"
    assert defang("https://a.example.org:8080/x?y=1.2") == "hxxps://a[.]example[.]org:8080/x?y=1.2"
    assert host_of("http://user@Evil.Example.net:80/p") == "evil.example.net"


def test_auth_pass_is_clean():
    e = ParsedEmail(authentication_results="spf=pass; dkim=pass; dmarc=pass")
    assert auth.check(e) == []


def test_auth_failures():
    e = ParsedEmail(authentication_results="spf=fail; dkim=fail; dmarc=fail")
    assert ids(auth.check(e)) == {"spf_fail", "dkim_fail", "dmarc_fail"}


def test_auth_softfail_and_received_spf():
    e = ParsedEmail(received_spf="softfail (example.com: not designated)")
    assert ids(auth.check(e)) == {"spf_weak"}


def test_auth_missing():
    assert ids(auth.check(ParsedEmail())) == {"no_auth_results"}


def test_identity_mismatch():
    e = ParsedEmail(from_domain="example.com", reply_to_domain="example.net",
                    return_path_domain="mail.example.com")
    assert ids(identity.check(e)) == {"reply_to_mismatch"}  # subdomain is fine


def test_identity_return_path():
    e = ParsedEmail(from_domain="example.com", return_path_domain="example.org")
    assert ids(identity.check(e)) == {"return_path_mismatch"}


def test_lookalike_detection():
    for d in ["paypa1.example.net", "secure-paypal.example.net", "micr0soft.example.com",
              "gooogle.example.org", "paypal.example.net"]:
        assert domains.imitated_brand(d), d
    for d in ["paypal.com", "www.paypal.com", "example.com", "applesauce-recipes.example.org"]:
        assert not domains.imitated_brand(d), d


def test_lookalike_sender_and_link():
    e = ParsedEmail(from_domain="paypa1.example.net",
                    links=[Link("http://netfl1x.example.net/login")])
    assert ids(domains.check(e)) == {"lookalike_sender", "lookalike_link"}


def test_url_rules():
    e = ParsedEmail(links=[
        Link("http://192.0.2.10/login"),
        Link("http://bit.ly/abc"),
        Link("https://xn--pypal-4ve.example.net/"),
        Link("https://paypal.com@evil.example.net/"),
        Link("https://offers.example.top/"),
        Link("https://evil.example.net/x", text="https://www.example.com"),
    ])
    assert ids(urls.check(e)) == {
        "url_ip_host", "url_no_tls", "url_shortener", "url_punycode",
        "url_userinfo", "url_risky_tld", "url_text_mismatch"}


def test_url_findings_are_defanged():
    f = urls.check(ParsedEmail(links=[Link("http://192.0.2.10/x")]))
    assert all("http://" not in x.what and "hxxp://" in x.what for x in f)


def test_url_clean():
    e = ParsedEmail(links=[Link("https://www.example.com/a", text="example.com")])
    assert urls.check(e) == []


def test_language():
    assert language.check(ParsedEmail(text="Lunch at noon?")) == []
    f = language.check(ParsedEmail(text="URGENT: verify your account immediately"))
    assert f[0].points == 20


def test_attachments():
    e = ParsedEmail(attachments=[
        Attachment("invoice.pdf.exe", "application/x-msdownload"),
        Attachment("macro.docm", "application/msword"),
        Attachment("files.zip", "application/zip"),
        Attachment("photo.jpg", "image/jpeg"),
    ])
    assert ids(attachments.check(e)) == {
        "attachment_double_ext", "attachment_executable", "attachment_macro", "attachment_archive"}
