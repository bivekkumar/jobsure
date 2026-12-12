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

GENERIC_LINK_TEXTS = {
    "apply", "apply now", "view", "view job", "view details", "view more", "details", "read more", "save",
}


@dataclass(frozen=True)
class Job:
    portal: str
    job_id: str  # a string: keeps leading zeros
    title: str
    url: str  # absolute, without query string or fragment
    company: str = ""
    experience: str = ""
    location: str = ""


def parse_job_link(href: str, base_url: str) -> tuple[str, str, str] | None:
    """Return (job_id, slug, clean_url), or None if href is not a job link."""
    try:
        parts = urlsplit(urljoin(base_url, href))
    except ValueError:  # malformed link, e.g. "http://[bad"
        return None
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


def split_meta(meta: str) -> tuple[str, str, str]:
    """Split "Company, experience, city" (middle-dot separated) into three parts, or return blanks.

    Anything without exactly three non-empty parts is left unsplit rather than guessed at.
    """
    parts = [part.strip() for part in meta.split("\u00b7")]
    if len(parts) == 3 and all(parts):
        return parts[0], parts[1], parts[2]
    return "", "", ""


def merge_links(found: dict, links: list, base_url: str) -> int:
    """Add (href, text) or (href, text, meta) tuples to `found`, keyed by job ID.

    Keeps first-seen order. Returns how many of the links were job links.
    """
    count = 0
    for href, text, *rest in links:
        parsed = parse_job_link(href, base_url)
        if parsed is None:
            continue
        count += 1
        job_id, slug, url = parsed
        entry = found.setdefault(job_id, {"slug": slug, "url": url, "texts": [], "meta": ""})
        entry["texts"].append(text or "")
        entry["meta"] = entry["meta"] or (rest[0] if rest else "")
    return count


def to_jobs(found: dict, portal: str = "iimjobs") -> list[Job]:
    jobs = []
    for job_id, entry in found.items():
        company, experience, location = split_meta(entry["meta"])
        title = clean_title(entry["texts"], entry["slug"])
        jobs.append(Job(portal, job_id, title, entry["url"], company, experience, location))
    return jobs
