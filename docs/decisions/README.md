# Decisions, one file each

From 11 December 2026, after decision 200, every decision the owner makes is its own file in this folder, and every question waiting for the owner is its own file in `open/`. The numbered table in `docs/decision-log.md` (decisions 1 to 200 and its "Open" list) stays as the record of what came before and is no longer added to.

Why: several sessions add decisions at the same time. A shared table with running numbers made two pull requests take the same number and clash at the same last line, again and again. New files never clash.

## A decision

- File name: `YYYY-MM-DD-short-name.md`, the date it was decided and two to five words, for example `2026-12-11-site-on-cloudflare.md`. If the name is taken, choose another. The file name is the decision's name: refer to it as "decision 2026-12-11-site-on-cloudflare".
- Content, in plain words:

```
# <What was decided, in one line>

- Date: YYYY-MM-DD
- Decided by: the owner, <where: decision card, thread, chat>
- Replaces: <an earlier decision, if any>

<What was decided.>

Why: <the reason, with the owner's own words where there are some>.
```

- The list of decisions is this folder, in name order, which is date order.

## A question for the owner

- File `open/short-name.md`: the question, the options, the one proposed, and which session asks.
- When the owner answers, the session that writes the answer deletes the file and adds the decision file in the same pull request.
