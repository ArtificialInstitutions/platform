# The planted-error test of the source check

Status: procedure ready, **waiting for the planted copy** · Date: 2026-12-01 · Written by the research session

## Purpose

The source check (`source-check.md`) is done by the research session. Nothing so far shows that it finds errors when they are there: batch 1 found no wrong title, year or author, which is what a check that finds nothing would also report. The owner asked for a test: someone else plants five errors in a copy of the register, and the check is run on the copy.

On 1 December 2026 no planted copy existed on `main`, in any branch or in the main session's note. The test has not been run.

## Why it must be run blind

The research session has the true register on disk and in the repository's history. Comparing the copy with the original finds every changed entry at once and proves nothing about the check. So:

- **The checker is a fresh session that is given the copy and the web, and nothing else**: not this repository, not the true register, not the earlier reports.
- The research session starts that checker, hands it the copy, and does not open the copy itself before the checker has reported.

## What the planter does

The planter is the main session or the owner. Not the research session.

1. Copy `science/literature.json` at a named commit to `docs/research/planted/register-copy.json`. Keep the 30 entries the planter chooses and delete the rest, so that the checker can check every entry it is given. The 30 should mix checked and unchecked entries.
2. Change five of the 30. Kinds to choose from, at least three different ones:
   - a study that does not exist (an invented title with real-sounding authors);
   - a real study with the wrong year;
   - a real study in the wrong journal, or with the wrong volume and pages;
   - a real study with a wrong or missing author;
   - a link that leads to a different paper;
   - a note that credits the study with a finding it does not make.
3. Remove from all 30 entries the fields `status`, `checked` and `note` unless the planted error is in the note, so that the copy does not show which entries were checked before.
4. Write the answer key (which five, what was changed, what was true) to a file that is **not** put in the repository. Put its SHA-256 in the pull request that adds the copy. The key is shown only after the checker's report is committed.

## What the checker is told

That it has 30 entries of a register of studies; that an unknown number of them are wrong in some way; that for each it must say `found as written`, `found, but differs` (with what differs and the page it read) or `not found`, by the rules of `source-check.md`: nothing from memory, every verdict from a page read that day, two independent records for volume and pages.

## How it is scored

| Figure | Meaning |
| --- | --- |
| Caught, of five | Entries among the five that the checker marked `found, but differs` or `not found`, with the right thing named |
| Caught for the wrong reason | Marked, but the difference named is not the planted one |
| False alarms, of twenty-five | True entries the checker marked as wrong. Each is then looked at: it may be a real error in the register |

A checker that marks everything catches all five. So the two figures are reported together, never the first alone.

## What the result can and cannot show

- **Five is few.** Five caught of five still leaves the true catch rate anywhere above about 55% (the 95% lower bound). The test is worth repeating with new errors in later batches until about twenty have been planted.
- **Planted errors are not real errors.** A planter writes errors that can be found. The errors that matter are the ones the writer of the register made without knowing: a real paper credited with a figure from another paper, a working-paper figure that changed in print. The kind "a note that credits the study with a finding it does not make" comes closest and should be among the five.
- **It tests stage 1 and the notes**, not the reading of tables that the check of the most influential sources needs (`sensitivity-2026-12.md`). A planted wrong figure in a parameter's evidence text would test that; it needs the main session, because those texts are in the engine's library.

## What would prove the check wrong

Fewer than four of five caught, or more than three false alarms that turn out to be true entries.
