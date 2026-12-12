import pytest

from jobbot.jobs import Job, clean_title, merge_links, parse_apply_link, parse_job_link, to_jobs

BASE = "https://www.iimjobs.com/search/ai"
JOB = ("1234567", "head-of-ai", "https://www.iimjobs.com/j/head-of-ai-1234567")


@pytest.mark.parametrize(
    "href",
    [
        "/j/head-of-ai-1234567",
        "https://www.iimjobs.com/j/head-of-ai-1234567",
        "/j/head-of-ai-1234567?ref=search&pos=2",
        "/j/head-of-ai-1234567#apply",
    ],
)
def test_parse_job_link(href):
    assert parse_job_link(href, BASE) == JOB


def test_trailing_slash_and_html_suffix():
    assert parse_job_link("/j/head-of-ai-1234567/", BASE)[0] == "1234567"
    assert parse_job_link("/j/head-of-ai-1234567.html", BASE)[:2] == ("1234567", "head-of-ai")


def test_digits_inside_the_slug():
    job_id, slug, _ = parse_job_link("/j/ai-lead-10-15-yrs-0099", BASE)
    assert (job_id, slug) == ("0099", "ai-lead-10-15-yrs")


@pytest.mark.parametrize(
    "href",
    ["/jobs/head-of-ai-1", "/jd/head-of-ai-1", "/j/", "/j/head-of-ai", "/about", "/x?u=/j/a-1"],
)
def test_not_a_job_link(href):
    assert parse_job_link(href, BASE) is None


def test_clean_title():
    assert clean_title(["Apply", "  Head of\n AI ", ""], "x") == "Head of AI"
    assert clean_title(["", "Apply Now"], "head-of-product-ai") == "Head Of Product Ai"


def test_merge_dedupes_by_id_and_keeps_order():
    found = {}
    merge_links(found, [("/j/second-2", ""), ("/j/first-1", "First role")], BASE)
    merge_links(found, [("/j/second-2?ref=x", "Second role"), ("/about", "About")], BASE)
    assert to_jobs(found) == [
        Job("iimjobs", "2", "Second role", "https://www.iimjobs.com/j/second-2"),
        Job("iimjobs", "1", "First role", "https://www.iimjobs.com/j/first-1"),
    ]


@pytest.mark.parametrize(
    "href",
    [
        "https://evil.example/j/head-of-ai-1",
        "https://www.iimjobs.com.evil.example/j/head-of-ai-1",
        "https://www.iimjobs.com@evil.example/j/head-of-ai-1",
        "javascript://www.iimjobs.com/j/head-of-ai-1",
    ],
)
def test_foreign_links_are_ignored(href):
    assert parse_job_link(href, BASE) is None


def test_parse_apply_link_reads_only_the_job_id():
    href = "https://www.iimjobs.com/one-click-apply?jobId=1234567&jsAuth=SECRET&ref=ab"
    assert parse_apply_link(href, BASE) == "1234567"
    assert parse_apply_link("/one-click-apply?jobId=0099", BASE) == "0099"


@pytest.mark.parametrize(
    "href",
    [
        "/one-click-apply",
        "/one-click-apply?jobId=",
        "/one-click-apply?jobId=abc",
        "/one-click-apply?jobId=12%2F34",
        "/one-click-apply?jobId=1&jobId=2",
        "/one-click-apply?jobId=1234567890123",
        "/one-click-apply?jobId=\u0663\u0664",
        "/elsewhere?jobId=123",
        "https://evil.example/one-click-apply?jobId=123",
        "javascript://www.iimjobs.com/one-click-apply?jobId=123",
        "http://[bad",
    ],
)
def test_parse_apply_link_rejects(href):
    assert parse_apply_link(href, BASE) is None


def test_apply_link_job_gets_its_page_url_when_a_job_link_arrives_later():
    found = {}
    merge_links(found, [("/one-click-apply?jobId=7&jsAuth=SECRET", "Head of AI")], BASE)
    assert to_jobs(found) == [Job("iimjobs", "7", "Head of AI", None)]
    merge_links(found, [("/j/head-of-ai-7", "")], BASE)
    assert to_jobs(found) == [Job("iimjobs", "7", "Head of AI", "https://www.iimjobs.com/j/head-of-ai-7")]
