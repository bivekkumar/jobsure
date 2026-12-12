"""Phase 2: print the jobs listed in saved iimjobs alert emails.

Usage:  python read_alerts.py [--folder PATH]

Save each alert email by hand as a .eml file into the folder (default
%LOCALAPPDATA%\\JobBot\\inbox\\iimjobs, outside OneDrive and git). This script only
reads those files: it makes no network requests and never opens a link. Open jobs
yourself from the printed list.

Exit codes: 0 ok, 1 no emails to read, 2 an email held no jobs (format may have changed).
"""

import argparse
import os
import sys
from pathlib import Path

from jobbot.alerts import read_folder

DEFAULT_FOLDER = Path(os.environ.get("LOCALAPPDATA", ".")) / "JobBot" / "inbox" / "iimjobs"


def main() -> int:
    parser = argparse.ArgumentParser(description="List jobs from saved iimjobs alert emails.")
    parser.add_argument("--folder", type=Path, default=DEFAULT_FOLDER, help="folder holding .eml files")
    args = parser.parse_args()

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # job text is not limited to cp1252

    if not args.folder.is_dir() or not any(args.folder.glob("*.eml")):
        print(f"No .eml files found in {args.folder}")
        print("Save an iimjobs alert email as .eml (File > Save as, in your mail client) into that folder.")
        return 1

    result = read_folder(args.folder)
    for number, job in enumerate(result.jobs, start=1):
        details = " | ".join(part for part in (job.company, job.experience, job.location) if part)
        print(f"{number:3}. [{job.job_id}] {job.title}")
        if details:
            print(f"       {details}")
        print(f"       {job.url or '(no job-page link in the emails; open it from the email)'}")

    for name, reason in result.skipped:
        print(f"Skipped {name}: {reason}", file=sys.stderr)
    for name in result.empty:
        print(f"Warning: no jobs found in {name}; the email format may have changed", file=sys.stderr)

    print(
        f"\nRead {result.emails_read} emails ({len(result.skipped)} skipped), "
        f"{result.job_links} job links, {len(result.jobs)} different jobs"
    )
    return 2 if result.empty else 0


if __name__ == "__main__":
    sys.exit(main())
