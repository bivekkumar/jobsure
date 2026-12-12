"""The job type and the pure helpers that turn job links into jobs.

No browser and no network: links are only parsed as text.
"""

import re
from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit, urlunsplit

# --- Portal settings (move to the YAML config in Phase 6) -------------------
# Link shape NOT YET CONFIRMED against a real alert email.
JOB_LINK_RE = re.compile(r"/j/(?P<slug>[^/]+)-(?P<id>\d+)(?:\.html)?/?$")
ALLOWED_HOSTS = {"iimjobs.com", "www.iimjobs.com"}  # email links are untrusted

GENERIC_LINK_TEXTS = {"apply", "apply now", "view", "view job", "view details", "details", "read more", "save"}


@dataclass(frozen=True)
class Job:
    portal: str
    job_id: str  # a string: keeps leading zeros
    title: str
    url: str  # absolute, without query string or fragment


def parse_job_link(href: str, base_url: str) -> tuple[str, str, str] | None:
    """Return (job_id, slug, clean_url), or None if href is not a job link."""
    parts = urlsplit(urljoin(base_url, href))
    if parts.scheme not in ("http", "https") or parts.netloc.lower() not in ALLOWED_HOSTS:
        return None
    match = JOB_LINK_RE.search(parts.path)
    if not match:
        return None
    clean_url = urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
    return match["id"], match["slug"], clean_url


def clean_title(texts: list[str], slug: str) -> str:
    """Pick the longest meaningful link text; fall back to the words in the slug."""
    candidates = [" ".join(text.split()) for text in texts]
    candidates = [text for text in candidates if text and text.lower() not in GENERIC_LINK_TEXTS]
    if candidates:
        return max(candidates, key=len)
    return slug.replace("-", " ").title()


def merge_links(found: dict, links: list, base_url: str) -> None:
    """Add (href, text) pairs to `found`, keyed by job ID, in first-seen order."""
    for href, text in links:
        parsed = parse_job_link(href, base_url)
        if parsed is None:
            continue
        job_id, slug, url = parsed
        entry = found.setdefault(job_id, {"slug": slug, "url": url, "texts": []})
        entry["texts"].append(text or "")


def to_jobs(found: dict, portal: str = "iimjobs") -> list[Job]:
    return [
        Job(portal, job_id, clean_title(entry["texts"], entry["slug"]), entry["url"])
        for job_id, entry in found.items()
    ]
