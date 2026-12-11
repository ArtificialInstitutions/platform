# Decisions and open questions are one file each, in docs/decisions/

- Date: 2026-12-11
- Decided by: the owner, in the thread that put the site on Cloudflare
- Replaces: the rule to take the next number of `docs/decision-log.md` from `main` (the table stops at 200)

From now on every decision is a file `docs/decisions/YYYY-MM-DD-short-name.md` and every question for the owner a file in `docs/decisions/open/`. Nobody adds to the numbered table or its "Open" list any more. How to write them: `docs/decisions/README.md`.

Why: pull requests from several sessions kept taking the same decision number and editing the same last lines, so they clashed and the owner had to ask for fixes each time. The owner: "Fix it for good so we won't have this problem again".
