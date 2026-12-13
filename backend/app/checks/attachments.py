"""Risky attachment types. Only the file name is read, the file is never opened."""
from app.models import Finding, ParsedEmail

DANGEROUS = {"exe", "scr", "js", "vbs", "bat", "cmd", "jar", "ps1", "lnk", "hta", "msi", "iso", "com", "pif"}
MACRO = {"docm", "xlsm", "pptm"}
ARCHIVE = {"zip", "rar", "7z", "gz"}
DOCUMENT_LIKE = {"pdf", "doc", "docx", "xls", "xlsx", "txt", "jpg", "png", "html", "htm"}


def check(email: ParsedEmail) -> list[Finding]:
    findings: list[Finding] = []
    for att in email.attachments:
        name = att.filename.lower()
        parts = name.split(".")
        ext = parts[-1] if len(parts) > 1 else ""
        second = parts[-2] if len(parts) > 2 else ""
        if second in DOCUMENT_LIKE and ext in DANGEROUS:
            findings.append(Finding(
                "attachment_double_ext", "Attachment has a double extension",
                f"'{att.filename}' looks like a {second} file but ends in .{ext}.",
                "The fake first extension tricks you into thinking the file is harmless.", 25))
        if ext in DANGEROUS:
            findings.append(Finding(
                "attachment_executable", "Attachment can run code",
                f"'{att.filename}' is a .{ext} file.",
                "Programs and scripts are the most common way to install malware from email.", 30))
        elif ext in MACRO:
            findings.append(Finding(
                "attachment_macro", "Attachment is a macro-enabled Office file",
                f"'{att.filename}' is a .{ext} file.",
                "Macros can run code when the file is opened.", 15))
        elif ext in ARCHIVE:
            findings.append(Finding(
                "attachment_archive", "Attachment is a compressed archive",
                f"'{att.filename}' is a .{ext} file.",
                "Archives can hide dangerous files from simple scanners.", 10))
    return findings
