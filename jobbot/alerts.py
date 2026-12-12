"""Read saved job alert emails (.eml files) into Job objects.

Standard library only, and no network: every link is treated as text. Nothing is
opened, followed or resolved, and the email's HTML is never rendered.

What the first real iimjobs alert showed (Dec 2026):
- one text/html part, UTF-8, quoted-printable; no plain-text part;
- every link is wrapped in a tracker, https://cm.iimjobs.com/?redirect=<real URL>&data=...;
  the real URL is in `redirect`, so it can be read without contacting the tracker;
- each job is an <a> with two <p> lines: the title, then "Company, Experience, City" separated by middle dots;
- the "Apply Now" and unsubscribe links carry long login-style tokens: never print or store
  them. Unsubscribe is dropped. A single-job email has no job-page link, only an apply link,
  so just its numeric `jobId` is read (see jobs.parse_apply_link) and the job is listed
  without a URL.
"""

import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from jobbot.jobs import Job, merge_links, to_jobs

# --- Portal settings (move to the YAML config in Phase 6) -------------------
BASE_URL = "https://www.iimjobs.com/"
TRACKER_HOSTS = {"cm.iimjobs.com"}
ALERT_SENDER_DOMAINS = {"iimjobs.com"}
MAX_EML_BYTES = 5_000_000
STAR_MARKS = "\u2606\u2605"  # the save-job star shown next to a title

_EARLIEST = datetime.min.replace(tzinfo=timezone.utc)
_BLOCK_TAGS = {"p", "br", "div", "tr", "td", "li", "table"}


class AlertError(Exception):
    """A saved email that cannot be used; the message says why."""


@dataclass
class AlertEmail:
    name: str
    sent: datetime
    found: dict  # job ID -> entry, as built by jobs.merge_links
    job_links: int


@dataclass
class FolderResult:
    jobs: list[Job] = field(default_factory=list)
    emails_read: int = 0
    job_links: int = 0
    skipped: list[tuple[str, str]] = field(default_factory=list)  # (file name, reason)
    empty: list[str] = field(default_factory=list)  # emails read that held no jobs


def clean_text(text: str) -> str:
    """Collapse whitespace and drop control and invisible characters (e.g. escape codes)."""
    kept = (" " if ch.isspace() else ch for ch in text if ch.isspace() or unicodedata.category(ch)[0] != "C")
    return " ".join("".join(kept).split())


def unwrap_redirect(href: str) -> str | None:
    """Return the real URL inside a tracker link, as text only (nothing is fetched).

    Other links come back unchanged. A tracker link with no `redirect` gives None.
    """
    try:
        parts = urlsplit(href)
    except ValueError:
        return None
    if parts.scheme in ("http", "https") and parts.netloc.lower() in TRACKER_HOSTS:
        target = parse_qs(parts.query).get("redirect")
        return target[0] if target else None
    return href


class _AnchorParser(HTMLParser):
    """Collect each <a> as (href, [one cleaned text line per block inside it])."""

    def __init__(self) -> None:
        super().__init__()
        self.anchors: list[tuple[str, list[str]]] = []
        self._href: str | None = None
        self._lines: list[str] = []
        self._buffer: list[str] = []

    def _flush(self) -> None:
        text = clean_text("".join(self._buffer))
        self._buffer = []
        if text and self._href is not None:
            self._lines.append(text)

    def _close_anchor(self) -> None:
        if self._href is not None:
            self._flush()
            self.anchors.append((self._href, self._lines))
        self._href, self._lines, self._buffer = None, [], []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._close_anchor()
            self._href = dict(attrs).get("href") or ""
        elif tag in _BLOCK_TAGS:
            self._flush()

    def handle_endtag(self, tag):
        if tag == "a":
            self._close_anchor()
        elif tag in _BLOCK_TAGS:
            self._flush()

    def handle_data(self, data):
        if self._href is not None:
            self._buffer.append(data)


def _sent_time(msg) -> datetime:
    try:
        sent = msg["Date"].datetime
    except Exception:  # missing or unparseable Date header
        return _EARLIEST
    return sent if sent.tzinfo else sent.replace(tzinfo=timezone.utc)


def read_alert(path: Path) -> AlertEmail:
    """Read one .eml file. Raises AlertError if it should be skipped."""
    path = Path(path)
    if path.stat().st_size > MAX_EML_BYTES:
        raise AlertError("file is too large")
    try:
        # The file is untrusted input: any failure while parsing means "skip this file".
        msg = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
        domain = parseaddr(str(msg["From"]))[1].rpartition("@")[2].lower()
        body = msg.get_body(preferencelist=("html",))
        html = body.get_content() if body is not None else None
        sent = _sent_time(msg)
    except Exception as exc:
        raise AlertError(f"could not parse ({type(exc).__name__})") from None
    if not any(domain == d or domain.endswith("." + d) for d in ALERT_SENDER_DOMAINS):
        raise AlertError("sender is not the expected alert sender")
    if html is None:
        raise AlertError("no HTML part")

    parser = _AnchorParser()
    parser.feed(html)
    parser.close()

    found: dict = {}
    job_links = 0
    for href, lines in parser.anchors:
        target = unwrap_redirect(href)
        if not target:
            continue
        title = clean_text(lines[0].strip(STAR_MARKS + " ")) if lines else ""
        meta = lines[1] if len(lines) > 1 else ""
        job_links += merge_links(found, [(target, title, meta)], BASE_URL)
    return AlertEmail(path.name, sent, found, job_links)


def _merge_found(into: dict, other: dict) -> None:
    for job_id, entry in other.items():
        mine = into.setdefault(job_id, {"slug": "", "url": "", "texts": [], "meta": ""})
        mine["slug"] = mine["slug"] or entry["slug"]
        mine["url"] = mine["url"] or entry["url"]
        mine["texts"].extend(entry["texts"])
        mine["meta"] = mine["meta"] or entry["meta"]


def read_folder(folder: Path) -> FolderResult:
    """Read every .eml in `folder`, oldest email first, into one de-duplicated job list."""
    result = FolderResult()
    emails = []
    for path in sorted(Path(folder).glob("*.eml")):
        try:
            emails.append(read_alert(path))
        except AlertError as exc:
            result.skipped.append((path.name, str(exc)))
    emails.sort(key=lambda email: (email.sent, email.name))

    found: dict = {}
    for email in emails:
        result.emails_read += 1
        result.job_links += email.job_links
        if not email.found:
            result.empty.append(email.name)
        _merge_found(found, email.found)
    result.jobs = to_jobs(found)
    return result
