import quopri
from urllib.parse import quote

import pytest

from jobbot import alerts
from jobbot.alerts import AlertError, clean_text, read_alert, read_folder, unwrap_redirect
from jobbot.jobs import Job, split_meta

TRACKER = "https://cm.iimjobs.com/?redirect={}&data=OPAQUE-FAKE-BLOB"


def tracked(target: str) -> str:
    return TRACKER.format(quote(target, safe=""))


def job_url(slug: str, job_id: int) -> str:
    return f"https://www.iimjobs.com/j/{slug}-{job_id}?ref=ab&utm_source=email&jobPos=1"


def card(slug: str, job_id: int, title: str, meta: str, star: bool = False) -> str:
    """One job card shaped like the real alert: an image link, then a two-line title link."""
    link = tracked(job_url(slug, job_id))
    star_html = " <span>\u2606</span>" if star else ""
    return (
        f'<table><tr><td><a href="{link}"><table><tr><td><img src="x.png"></td></tr></table></a></td>'
        f'<td><a href="{link}"><p>{title}{star_html}</p><p>{meta}</p></a></td></tr></table>'
    )


NOISE_LINKS = (
    f'<a href="{tracked("https://www.iimjobs.com/email-unsubscribe?encKey=SECRET-KEY")}">unsubscribe</a>'
    f'<a href="{tracked("https://www.iimjobs.com/jobfeed/")}">See All Matching Jobs</a>'
)


def apply_link(job_id: int, text: str = "Apply Now") -> str:
    url = f"https://www.iimjobs.com/one-click-apply?jobId={job_id}&jsAuth=SECRET-TOKEN&ref=ab"
    return f'<a href="{tracked(url)}">{text}</a>'


# like the real emails: an apply link for the first job, plus unsubscribe and feed links
EXTRA_LINKS = apply_link(1001) + NOISE_LINKS

CARD_A = card("acme-product-manager", 1001, "Product Manager", "Acme Corp &nbsp;\u00b7&nbsp; 8-12 Yrs &nbsp;\u00b7&nbsp; Mumbai", star=True)
CARD_B = card("globex-head-of-ai", 1002, "Head of AI", "Globex &nbsp;\u00b7&nbsp; 10-15 Yrs &nbsp;\u00b7&nbsp; Bangalore")
CARD_C = card("initech-data-lead", 1003, "Data Lead", "Initech &nbsp;\u00b7&nbsp; 6-9 Yrs &nbsp;\u00b7&nbsp; Pune")


def make_eml(html: str, sender: str = "iimjobs <alerts@iimjobs.com>", date: str = "Fri, 11 Dec 2026 09:06:15 +0530") -> bytes:
    """A multipart/mixed > multipart/alternative > text/html (quoted-printable) email, like the real one."""
    body = quopri.encodestring(html.encode("utf-8")).decode("ascii")
    return (
        f"From: {sender}\r\nTo: someone@example.com\r\nDate: {date}\r\nSubject: New Job : test\r\n"
        "MIME-Version: 1.0\r\nContent-Type: multipart/mixed; boundary=outer\r\n\r\n"
        "--outer\r\nContent-Type: multipart/alternative; boundary=inner\r\n\r\n"
        "--inner\r\nContent-Type: text/html; charset=utf-8\r\n"
        f"Content-Transfer-Encoding: quoted-printable\r\n\r\n{body}\r\n--inner--\r\n--outer--\r\n"
    ).encode("ascii")


def save(folder, name: str, html: str, **kwargs):
    path = folder / name
    path.write_bytes(make_eml(html, **kwargs))
    return path


def test_unwrap_redirect():
    target = job_url("acme-product-manager", 1001)
    assert unwrap_redirect(tracked(target)) == target
    assert unwrap_redirect("https://www.iimjobs.com/jobfeed/") == "https://www.iimjobs.com/jobfeed/"
    assert unwrap_redirect("https://cm.iimjobs.com/?data=only") is None
    assert unwrap_redirect("http://[bad") is None
    # a look-alike host is not the tracker: it is passed through and later rejected by the allowlist
    lookalike = "https://cm.iimjobs.com.evil.example/?redirect=https%3A%2F%2Fevil.example"
    assert unwrap_redirect(lookalike) == lookalike


def test_reads_jobs_with_title_company_experience_and_location(tmp_path):
    path = save(tmp_path, "a.eml", CARD_A + CARD_B + EXTRA_LINKS)
    email = read_alert(path)
    assert email.job_links == 5  # image + title link for each of 2 jobs, plus job 1001's apply link
    assert list(email.found) == ["1001", "1002"]


def test_read_folder_builds_job_objects(tmp_path):
    save(tmp_path, "a.eml", CARD_A + CARD_B + EXTRA_LINKS)
    assert read_folder(tmp_path).jobs == [
        Job("iimjobs", "1001", "Product Manager", "https://www.iimjobs.com/j/acme-product-manager-1001",
            "Acme Corp", "8-12 Yrs", "Mumbai"),
        Job("iimjobs", "1002", "Head of AI", "https://www.iimjobs.com/j/globex-head-of-ai-1002",
            "Globex", "10-15 Yrs", "Bangalore"),
    ]


def test_urls_carry_no_query_string_and_tokens_never_appear(tmp_path):
    save(tmp_path, "a.eml", CARD_A + EXTRA_LINKS)
    result = read_folder(tmp_path)
    text = repr(result)
    assert all("?" not in job.url and "#" not in job.url for job in result.jobs)
    assert "SECRET" not in text and "OPAQUE" not in text and "one-click" not in text


def test_same_job_in_two_emails_is_listed_once_oldest_first(tmp_path):
    # file names sort the opposite way to the dates, to prove that the Date header decides the order
    save(tmp_path, "a_newer.eml", CARD_C + CARD_B, date="Sat, 12 Dec 2026 09:00:00 +0530")
    save(tmp_path, "z_older.eml", CARD_A + CARD_B, date="Fri, 11 Dec 2026 09:00:00 +0530")
    result = read_folder(tmp_path)
    assert [job.job_id for job in result.jobs] == ["1001", "1002", "1003"]
    assert result.emails_read == 2 and result.job_links == 8


def test_foreign_and_malformed_links_are_ignored(tmp_path):
    evil = (
        f'<a href="{tracked("https://evil.example/j/head-of-ai-9")}">Evil</a>'
        '<a href="https://cm.iimjobs.com.evil.example/?redirect=https%3A%2F%2Fwww.iimjobs.com%2Fj%2Fx-9">Evil2</a>'
        '<a href="http://[bad">Bad</a><a>No href</a><a href="javascript:alert(1)">JS</a>'
    )
    save(tmp_path, "a.eml", CARD_A + evil)
    assert [job.job_id for job in read_folder(tmp_path).jobs] == ["1001"]


def test_control_characters_are_stripped_from_text(tmp_path):
    nasty = card("acme-pm", 1004, "Product\x1b[31m Manager\u202e", "Acme &nbsp;\u00b7&nbsp; 1 Yr &nbsp;\u00b7&nbsp; Pune")
    save(tmp_path, "a.eml", nasty)
    assert read_folder(tmp_path).jobs[0].title == "Product[31m Manager"
    assert clean_text("a\x00b\u200bc  d\n e") == "abc d e"


def test_skips_wrong_sender_no_html_garbage_and_oversize(tmp_path, monkeypatch):
    save(tmp_path, "spoof.eml", CARD_A, sender="Jobs <alerts@iimjobs.com.evil.example>")
    (tmp_path / "text_only.eml").write_bytes(b"From: a@iimjobs.com\r\nSubject: x\r\n\r\nplain body only\r\n")
    (tmp_path / "garbage.eml").write_bytes(b"\x00\xff\xfe not an email")
    save(tmp_path, "good.eml", CARD_A)
    big = save(tmp_path, "big.eml", CARD_B)

    monkeypatch.setattr(alerts, "MAX_EML_BYTES", big.stat().st_size - 1)
    with pytest.raises(AlertError, match="too large"):
        read_alert(big)
    monkeypatch.undo()
    monkeypatch.setattr(alerts, "MAX_EML_BYTES", 1_000_000)

    result = read_folder(tmp_path)
    skipped = dict(result.skipped)
    assert "sender" in skipped["spoof.eml"]
    assert "no HTML part" in skipped["text_only.eml"]
    assert "garbage.eml" in skipped
    assert sorted(job.job_id for job in result.jobs) == ["1001", "1002"]


def test_email_without_jobs_is_reported(tmp_path):
    save(tmp_path, "empty.eml", NOISE_LINKS)
    result = read_folder(tmp_path)
    assert result.jobs == [] and result.empty == ["empty.eml"]


def test_split_meta():
    assert split_meta("Acme \u00b7 8-12 Yrs \u00b7 Mumbai") == ("Acme", "8-12 Yrs", "Mumbai")
    assert split_meta("Acme \u00b7 Mumbai") == ("", "", "")
    assert split_meta("") == ("", "", "")


def test_single_job_email_uses_the_apply_link_id_and_has_no_url(tmp_path):
    # like the real "New Job | <company>" email: the title and "Apply Now" are all apply links
    save(tmp_path, "single.eml", apply_link(1002, "Head of AI") + apply_link(1002) + apply_link(1002) + NOISE_LINKS)
    result = read_folder(tmp_path)
    assert result.jobs == [Job("iimjobs", "1002", "Head of AI", None)]
    assert result.job_links == 3 and result.empty == []
    assert "SECRET" not in repr(result)


def test_single_job_email_and_digest_email_merge_into_one_job(tmp_path):
    save(tmp_path, "a_single.eml", apply_link(1002, "Head of AI") + NOISE_LINKS, date="Fri, 11 Dec 2026 09:00:00 +0530")
    save(tmp_path, "b_digest.eml", CARD_B + CARD_C, date="Fri, 11 Dec 2026 17:00:00 +0530")
    jobs = read_folder(tmp_path).jobs
    assert [job.job_id for job in jobs] == ["1002", "1003"]
    assert jobs[0] == Job("iimjobs", "1002", "Head of AI", "https://www.iimjobs.com/j/globex-head-of-ai-1002",
                          "Globex", "10-15 Yrs", "Bangalore")
