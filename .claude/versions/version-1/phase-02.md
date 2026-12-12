### Phase 2 — Read job alert emails

- **Goal:** Turn iimjobs job alert emails into one list of jobs, without the script ever contacting the iimjobs website.
- **Build:** Turn on iimjobs job alerts for my searches. Save each alert email from my inbox by hand as a `.eml` file into a local folder outside OneDrive and git (`%LOCALAPPDATA%\JobBot\inbox\iimjobs`). A script reads every saved email, picks out each job's title and link, pulls out the job ID if the email has one, removes duplicates across emails, and prints the list. The script never opens, follows or resolves any link; I open jobs by hand. The email format is not known yet, so the first step is to set up alerts and study one real email.
- **Learn:** How an email file is built (headers, MIME parts, HTML and plain text), reading HTML with Python's standard library, and treating outside content as untrusted input.
- **Done when:** From alert emails saved over a few days, the script prints 20 or more different jobs; for 3 of those emails, every job I see in the email appears exactly once in the printed list and nothing else does; and the run makes no network requests.
