# Lessons from the first guide made this way (a hospital web app, Nov 2026)

| What happened | Guard |
|---|---|
| The pilot was accepted by 3 of 5 personas in round 1; the doctor wanted a skimmable summary, the receptionist wanted one Save step and plain meanings | Keep the persona loop (max 3 rounds, all must accept). The Quick version box and In plain words box came from this |
| The first build ran across midnight. The demo reset rebases data to "today" and puts today's queue on the clock; between midnight and morning its stock check fails, so every ticket that needed a reset stopped (61 of 72 pages, 30 pages of midnight pictures) | Start runs that take pictures in the morning (that app: after 10:00) and size them to finish the same day. Put a "daytime only" rule in every writer prompt. Pictures with 11:47 pm clocks or "Day 4" get rejected |
| A gate agent started a "next-day" check that waits for the date to change and sat idle for 3.5 hours | Never let an agent wait for a date change; use a dry run as evidence |
| A usage limit stopped the run after the writing: all 42 QA, report and sign-off agents failed instantly (retries burn against a limit) | Check the weekly budget before launching. If a limit hits: run `check-guide.mjs` and the secret/word scans yourself, record them, and schedule a review-only run (tickets = the gate ticket only) for after the reset |
| Resuming a scheduler-based run with `resumeFromRunId` re-ran finished tickets (the scheduler's start order differs, so the positional cache misses) | Resume only a run that stopped inside the scheduler with nothing finished after the stop. Otherwise write a short continuation run (same context, no scheduler) for the remaining steps |
| Sending messages to running workflow agents spawned second copies that edited the same files | Do not message workflow agents. Post notices in the project's messages file; fix things in the next run |
| Pictures marked tiny labels at the screen edge (the logo); circles landed on words | The tool now scores ~40 spots and avoids text; aim markers at the whole row, card or panel |
| Writers' data-changing steps could spoil each other's pictures (pressing Enter after a save checked a patient in with the shared doctor) | Separate staged records and a separate doctor/queue per writer lane; `changesData` specs run once per reset |
| The wiki dropped apostrophes from routes, so 9 of 82 links broke on the first publish | `publish_wiki.py` slug rule drops apostrophes; always crawl every link after publishing; `fix` mode repairs |
| Wiki `apply_cr_operations` returned `ok: None` and applied nothing when given Wiki Document names as `doc_key` | Map `doc_key` from `get_cr_tree`; always read `diff_change_request` before submitting |
| The guide's home page sent readers to pages not written yet | The checker fails on links to missing pages (`--planned-ok` only while writing) and on pages the README does not link |
