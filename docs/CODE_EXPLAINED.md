# PhishGuard code explained

This file explains every file in the project in simple English, then shows how data moves, then gives 15 interview questions with answers. It only describes code that exists in this repo.

## How data flows

1. The user drops an `.eml` file or pastes text in the React app (`UploadScreen`).
2. `api.ts` sends it to `POST /api/analyze` as form data.
3. `main.py` reads the bytes (at most 1 MB + 1 byte) and calls `parse_email` in `parser.py`.
4. `parser.py` checks the input, then fills a `ParsedEmail` object: header domains, authentication headers, links, attachment names and the text.
5. `scoring.analyze` runs every check module. Each returns a list of `Finding` objects. The points are added (maximum 100) and a verdict is picked.
6. The report (with defanged URLs) is written as one line to `logs/phishguard.jsonl` by `logger.py`, then returned as JSON.
7. React shows the Results screen: gauge, findings one by one, URLs, attachment names and an Export JSON button.

The email body only lives in memory during steps 3 to 5. It is never written to disk and it is not part of the report.

## Backend (`backend/app/`)

### `main.py`
The FastAPI app.
- `_run(raw)`: parses and scores the bytes, turns an `InvalidEmail` error into HTTP 422, writes the log line. Both upload and sample routes use it, so the rules are the same everywhere.
- `analyze_email(file, text)`: `POST /api/analyze`. Accepts a file or pasted text. Reads at most `MAX_BYTES + 1` bytes, so an oversized file is detected without loading all of it.
- `list_samples()`: `GET /api/samples`, returns `samples/manifest.json`.
- `analyze_sample(sample_id)`: runs a sample. It only accepts ids found in the manifest, so a user cannot make the server read any other file.
- `health()`: simple status check.
- The last lines serve the built React app from `frontend/dist` if it exists. This is why one command runs everything.

### `models.py`
Plain dataclasses: `Link` (url and visible text), `Attachment` (name and type only), `ParsedEmail` (everything the checks need) and `Finding` (rule id, title, what, why, points). Keeping them in one file means the parser, checks and API agree on the shape of the data.

### `parser.py`
- `validate(raw)`: rejects empty input, input over 1 MB (`MAX_BYTES`), binary data and text with no header lines. Raises `InvalidEmail`.
- `domain_of(address)`: gets the lowercase domain from `"Name" <user@Domain.com>`.
- `_HtmlReader`: a small `html.parser` subclass. It collects `<a href>` links with their visible text and all visible text, and skips `<script>` and `<style>`. This is how HTML is read without rendering it.
- `parse_email(raw)`: uses Python's standard `email` library, walks every part, records attachment names and types without reading attachment content, reads text parts and finds links.

### `defang.py`
- `defang(url)`: `http://example.com` becomes `hxxp://example[.]com`, so it cannot be clicked by accident.
- `host_of(url)`: returns the host of a URL (no user info, no port, lowercase). Used by the URL and domain checks.

### `checks/` (one small file per idea; each has `check(email) -> list[Finding]`)
- `auth.py`: reads `spf=`, `dkim=` and `dmarc=` from `Authentication-Results` (and SPF from `Received-SPF`). Fail adds full points, softfail/none/neutral adds half, a missing set of results adds 5.
- `identity.py`: compares From, Reply-To and Return-Path domains. A subdomain of the same domain is not a mismatch (`_related`).
- `domains.py`: lookalike detection. `normalise` undoes common swaps (`1` to `l`, `0` to `o`, `rn` to `m`), `distance` is a simple edit distance, `imitated_brand` returns the brand a domain imitates. The real brand domain is always allowed.
- `urls.py`: checks each link for `@` tricks, IP hosts, punycode, shorteners, unusual TLDs, plain http, and link text that shows a different site than the target. Findings of the same kind are merged so one rule counts once.
- `language.py`: looks for phrases from a fixed list. 1 to 2 phrases add 10 points, 3 or more add 20.
- `attachments.py`: judges only the file name. Programs and scripts, double extensions, macro Office files and archives.

### `scoring.py`
- `analyze(email)`: runs all checks, sorts findings by points, sums to a score (capped at 100), builds the report dictionary with a new `analysis_id` and UTC timestamp.
- `verdict_for(score)`: the two thresholds (`SUSPICIOUS_FROM = 25`, `MALICIOUS_FROM = 60`) live here, in one place.

### `logger.py`
- `write_log(report)`: appends one JSON line with exactly these fields: timestamp, analysis_id, verdict, score, sender_domain, triggered_rules. The folder can be changed with the `PHISHGUARD_LOG_DIR` environment variable (the tests use this).

## Samples (`samples/`)
Six fake `.eml` files plus `manifest.json` (id, file, title, description, expected verdict). They only use `example.com`, `example.net` and `example.org`.

## Tests (`backend/tests/`)
- `test_parser.py`: headers, links, HTML link text, attachments, bad input, size limit.
- `test_checks.py`: each check on small hand-made `ParsedEmail` objects, plus defanging.
- `test_api.py`: paste and upload, log line fields (and that the body is not in it), input errors, unknown sample.
- `test_samples.py`: every sample gives the verdict in the manifest, and samples only use example domains.

## Frontend (`frontend/src/`)
- `main.tsx`: starts React.
- `App.tsx`: holds the current screen (`upload`, `scanning`, `results`, `samples`). `run(job)` shows the scanning screen for at least 1.5 seconds so the animation is visible, then shows results or goes back with an error message. `AnimatePresence` gives the page transitions, and `MotionConfig reducedMotion="user"` respects the system "reduce motion" setting.
- `api.ts`: the four fetch calls and the 1 MB constant.
- `types.ts`: TypeScript types matching the API report.
- `verdict.tsx`: colour, icon and text label for each verdict, and `VerdictBadge`. This is why colour is never the only signal.
- `components/UploadScreen.tsx`: drag-and-drop zone (glows while dragging; it is a focusable button, so Enter or Space opens the file picker), paste box, client-side size and extension check.
- `components/ScanningScreen.tsx`: the moving scan line. With reduced motion the line stays still.
- `components/ScoreGauge.tsx`: SVG ring and a number that counts up using Framer Motion's `animate`.
- `components/ResultsScreen.tsx`: findings fade in one by one (delay grows with the index), the defanged URL and attachment lists, and `exportJson` which downloads the report as a file in the browser.
- `components/SampleLibrary.tsx`: loads `/api/samples` and runs a chosen sample.
- `index.css`: Tailwind and the colour tokens (`#0A0F1C`, `#111827`, `#22D3EE`, `#22C55E`, `#F59E0B`, `#EF4444`).

## Other files
- `run.sh`: finds Python 3.10+, creates `.venv`, installs requirements, builds the frontend the first time, starts uvicorn.
- `Dockerfile`: two stages. Node builds the frontend, then a slim Python image runs the API and serves the built files as a non-root user.
- `.gitignore`: keeps `.venv`, `node_modules`, `.env` files and the real log file out of git.

## 15 interview questions

**1. What problem does PhishGuard solve?**
Phishing signs are hidden in headers, links and attachment names. PhishGuard checks them and explains each sign, so a user can see why an email is risky.

**2. Why did you choose rule-based scoring and not machine learning?**
Rules are easy to explain, test and debug. Every finding can say what it found and why it matters. I had no labelled dataset, and for a portfolio project explainability matters more than accuracy claims.

**3. How is the score calculated?**
Each finding adds points, the points are summed and capped at 100. Under 25 is Safe, 25 to 59 is Suspicious, 60 and above is Malicious. The thresholds are two constants in `scoring.py`.

**4. How do you read SPF, DKIM and DMARC?**
From the `Authentication-Results` header (and `Received-SPF`) added by the receiving mail server. I use a regex to read `spf=`, `dkim=` and `dmarc=`. I do not run DNS lookups.

**5. What is the weakness of trusting those headers?**
A forged email can carry a fake `Authentication-Results` line. The header is only trustworthy if your own mail server added it. This is listed under Limitations.

**6. Why can From, Reply-To and Return-Path differ, and why is it suspicious?**
Mail services often use their own bounce address, so a Return-Path difference is weak evidence (10 points). A Reply-To on a different domain is stronger (15 points) because attackers show a trusted From but collect replies somewhere else.

**7. How does lookalike detection work?**
Labels of the domain are lowercased, common swaps like `1` for `l` are undone, and the result is compared to a brand list. It matches an exact brand name inside another domain (`paypal.example.net`, `secure-paypal`), a swapped version (`paypa1`) or an edit distance of 1 for brands with 5 or more letters. The real brand domain is never flagged.

**8. Why is it safe to analyze a malicious email?**
The code never fetches a URL, never opens or decodes an attachment, and never renders HTML. Links come from `html.parser` as plain text. Attachments are only listed by name and type.

**9. What is defanging and why do you do it?**
Changing `http://example.com` to `hxxp://example[.]com` so it is not clickable. It stops people, and tools such as chat apps, from opening a dangerous link by accident. `defang()` is applied to every URL in the report.

**10. How do you protect the server from bad input?**
`validate()` rejects empty input, input over 1 MB, binary data and text without headers. The upload read is limited to `MAX_BYTES + 1`. The sample endpoint only accepts ids from the manifest. Errors return HTTP 422 with a message.

**11. What do you store, and why not the body?**
Only one JSON line per analysis: timestamp, analysis_id, verdict, score, sender_domain and triggered_rules. Email bodies can hold private data, so they are never written to disk. A test checks that a URL from the body is not in the log.

**12. Why one small file per check?**
Each check does one job and has the same shape (`check(email) -> list[Finding]`). It is easy to read, test alone, and to add a new one by adding a file and putting it in the `CHECKS` list.

**13. How do you test the project?**
`pytest` runs unit tests for the parser and every check, API tests with FastAPI's `TestClient`, and a test that runs all sample emails and compares each verdict to `manifest.json`. The frontend is checked with the TypeScript compiler and a production build.

**14. How do you handle accessibility and reduced motion?**
Colour is always paired with an icon and a text label. The drop zone is focusable and works with Enter or Space. The result gauge has an `aria-label`. `MotionConfig reducedMotion="user"` and `useReducedMotion` turn off movement, and the counter jumps straight to the final number.

**15. What would you improve next?**
Add rate limiting and login before public hosting, read DNS records for real SPF/DMARC checks, make the brand and phrase lists configurable, support more languages, and add per-rule explanations for false positives. All of these are outside what the code does today.
