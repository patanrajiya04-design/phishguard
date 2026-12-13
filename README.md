# PhishGuard

A small phishing email analyzer. Upload an `.eml` file or paste raw email text and PhishGuard gives you a risk score from 0 to 100, a verdict (Safe, Suspicious or Malicious) and a list of findings that explain the score.

**Live demo:** https://phishguard-scan-virid.vercel.app

It is a student portfolio project. The code is kept simple on purpose so it is easy to read and explain.

## The problem

Phishing emails pretend to be a trusted sender to steal passwords or install malware. The warning signs are hidden in the email headers, the links and the attachment names. Most people never look there. PhishGuard looks for those signs and explains each one in plain words.

## Features

- Upload an `.eml` file (drag and drop or file picker) or paste raw email text
- Reads SPF, DKIM and DMARC results from the headers
- Compares the From, Reply-To and Return-Path domains
- Spots lookalike domains such as `paypa1` or `secure-paypal` (against a small built-in brand list)
- Flags suspicious URLs: raw IP address, `@` trick, punycode, link shorteners, unusual TLDs, plain `http`, and link text that shows a different site than the real target
- Flags urgent or pressuring wording
- Flags risky attachment types and double extensions like `invoice.pdf.exe`
- Every finding shows what was found, why it matters and how many points it added
- Export the report as JSON
- Each result is appended as one line to `logs/phishguard.jsonl`
- Six fake sample emails in the Sample Library

## Architecture

```mermaid
flowchart LR
    U[User] -->|.eml file or pasted text| UI[React UI]
    UI -->|POST /api/analyze| API[FastAPI]
    API --> P[parser.py<br/>read headers, links, attachment names]
    P --> C[checks/<br/>auth, identity, domains, urls, language, attachments]
    C --> S[scoring.py<br/>add points, pick verdict]
    S --> L[logger.py<br/>one JSON line, no body]
    S -->|report JSON, URLs defanged| UI
```

## Safety rules the code follows

- Links are never opened or fetched. Attachments are never opened. Email HTML is never rendered (it is only read as text to find links).
- URLs in reports are defanged, for example `hxxp://example[.]com`.
- Input is limited to 1 MB and checked before parsing.
- The email body is not stored. The log line has only: timestamp, analysis id, verdict, score, sender domain and triggered rule names.
- Sample emails are fake and use only `example.com`, `example.net` and `example.org`.
- No API keys or secrets are used anywhere.

## Setup and run

You need Python 3.10 or newer and Node.js (22 was used while building).

One command (installs everything on first run, then starts the app):

```bash
./run.sh
```

Open http://127.0.0.1:8000. Set `PORT=9000` to use another port.

### Development mode (hot reload)

```bash
# terminal 1: API
cd backend && python3 -m venv ../.venv && ../.venv/bin/pip install -r requirements-dev.txt
../.venv/bin/uvicorn app.main:app --reload

# terminal 2: frontend (proxies /api to port 8000)
cd frontend && npm install && npm run dev
```

### Tests

```bash
cd backend && ../.venv/bin/pytest
```

The tests cover the parser, every check, the API (input limits, defanging, log line shape) and the verdict of every sample email.

## Usage

1. Open **Analyze**. Drop an `.eml` file, or paste the raw email (headers included) and press **Analyze text**.
2. Wait for the scan animation. The **Results** screen shows the score gauge, the verdict and each finding.
3. Press **Export JSON** to download the report.
4. Open **Samples** and press **Run analysis** on any sample to see how the verdicts look.

API (if you want to call it directly):

```bash
curl -F "file=@samples/04-lookalike-login.eml" http://127.0.0.1:8000/api/analyze
curl -F "text=$(cat samples/01-clean-meeting.eml)" http://127.0.0.1:8000/api/analyze
```

## Scoring

Points from all findings are added and capped at 100.

| Score | Verdict |
|---|---|
| 0 to 24 | Safe |
| 25 to 59 | Suspicious |
| 60 to 100 | Malicious |

| Rule | Points |
|---|---|
| SPF fail / DKIM fail / DMARC fail | 20 / 15 / 20 |
| SPF or DMARC is softfail, none or neutral | 10 each |
| No SPF/DKIM/DMARC results at all | 5 |
| Missing From domain | 10 |
| Reply-To domain differs from From | 15 |
| Return-Path domain differs from From | 10 |
| Sender domain imitates a known brand | 30 |
| Link domain imitates a known brand | 20 |
| URL: `@` trick / IP address / text-vs-target mismatch | 20 each |
| URL: punycode | 15 |
| URL: shortener / unusual TLD | 10 each |
| URL: plain `http` | 5 |
| Urgent wording: 1 to 2 phrases / 3 or more | 10 / 20 |
| Attachment: program or script (`.exe`, `.js`, ...) | 30 |
| Attachment: double extension (`.pdf.exe`) | 25 extra |
| Attachment: macro Office file / archive | 15 / 10 |

A URL rule counts once per email, even if several links match. Attachment rules count once per file.

## Sample emails and expected verdicts

| Sample | Expected |
|---|---|
| Team meeting notes | Safe |
| Weekly newsletter | Safe |
| Parcel tracking (borderline) | Suspicious |
| Boss asks for gift cards | Suspicious |
| Fake account-locked notice | Malicious |
| Invoice with .pdf.exe | Malicious |

A test fails if any sample gives a different verdict than the one in `samples/manifest.json`.

## Docker and free hosting

Build and run locally (needs Docker running):

```bash
docker build -t phishguard .
docker run --rm -p 8000:8000 phishguard
```

The live demo runs on Vercel (`index.py` and `vercel.json` are the only files it needs). To host it somewhere else for free, these steps should work. Free plans change often, so check each provider's current terms first.

- **Render**: create a new *Web Service* from your GitHub repo, choose *Docker* as the runtime and the free instance type. Render sets the `PORT` variable and the Dockerfile already reads it.
- **Hugging Face Spaces**: create a *Docker* Space and push the repo. Add `app_port: 7860` to the README front matter of the Space and set the environment variable `PORT=7860`.
- **Fly.io**: run `fly launch` in the repo, accept the Dockerfile, then `fly deploy`.

On these hosts (and on Vercel) the disk is temporary, so `logs/phishguard.jsonl` is lost when the app restarts.

## Limitations

- It is a rule-based demo, not a security product. A clean result does not prove an email is safe, and a bad result can be a false alarm.
- SPF, DKIM and DMARC are read from headers as written. PhishGuard does not repeat the DNS checks and it trusts the `Authentication-Results` header. A forged email could include a fake one. Saved or forwarded emails often have no results at all.
- The brand list for lookalike detection is small (12 names) and the "registered domain" logic is simple.
- The urgent-language check is a fixed English phrase list.
- No URL reputation lookups, no attachment scanning, no sandbox. Those would need opening or contacting things, which this project avoids on purpose.
- The Return-Path rule can fire on honest mail sent through mailing services, so it adds only a few points.
- Only emails up to 1 MB are accepted. The tool has no login or rate limit, so do not expose it publicly without adding them.
