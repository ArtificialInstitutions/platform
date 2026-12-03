# The planted-error test: the checker's report

Status: **report committed before the answer key is shown** · Date: 2026-12-03 · Written by the research session

Procedure: `planted-error-test.md`. Decision 178. The copy: `planted/register-copy.json`, made by the main session. The checker's full report: `planted/checker-report.json`.

## How it was run

- The checker was a fresh helper session. It was given the copy and the web, and nothing else: not the repository, not the true register, not the earlier reports.
- The research session did not open the copy before the checker reported.
- The owner holds the answer key. This file was committed before the key was shown, so the result cannot be fitted to it.

## What the checker reported

Thirty entries checked. **Five marked as wrong, twenty-five as described.**

| Entry in the copy | What the checker says is wrong | What it says is true | Where it saw it |
| --- | --- | --- | --- |
| Olken (2007) | Wrong journal and volume | Journal of Political Economy 115(2), 200-249 | RePEc record of the journal |
| Fearon and Laitin (2001) | Wrong year and volume | 2003, American Political Science Review 97(1), 75-90 | RePEc record |
| Autor, Katz and Hanson (2013) | Wrong author | The second author is Dorn | RePEc record |
| Oeppen and Vaupel (2002) | The note says the opposite of the paper | The paper finds no sign of a limit to life expectancy; 85 is a level reached, not a ceiling | Full text |
| Peksen and Drury (2012) | No such paper where cited | The issue's contents list has no such article; the pages given straddle two other articles | Contents list of the issue, title search |

Two entries were passed with medium confidence only: De Witte (1999), seen in another paper's reference list and not on the publisher's page; Ohlendorf et al., dated 2020 online and 2021 in print.

## What is not yet known

How many of the five are the planted ones, and whether any planted error was missed. That needs the key. When the owner shows it, the three figures of the procedure are added below: caught of the planted, caught for the wrong reason, false alarms.

## Limits already visible

- The checker could not open `doi.org`, Crossref or most publishers' pages from where it ran. It worked mostly from RePEc records reached by search. A check that depends on one index inherits that index's errors (RePEc misspells one author and lists one author where there are several).
- Twenty-four of the twenty-five passed entries were checked for the citation only. Six entries carried a note; all six notes were compared with the abstract or the text.
- Five planted errors is few. Five of five would still leave the true catch rate anywhere above about 55%.

## Against the true register (not the key)

After the report above was committed (commit `ec111ca`), the research session compared the copy with `science/literature.json`. Exactly five of the thirty entries differ from the true register, and they are the five the checker marked:

| Entry in the copy | In the true register |
| --- | --- |
| Olken (2007), Quarterly Journal of Economics 122(2) | Journal of Political Economy 115(2) |
| Fearon and Laitin (2001), volume 95 | Fearon and Laitin (2003), volume 97 |
| Autor, Katz and Hanson (2013) | Autor, Dorn and Hanson (2013) |
| Oeppen and Vaupel (2002), note: stopped rising, near a limit of 85 | The register's note says the opposite: rising steadily |
| Peksen and Drury (2012), Journal of Peace Research 49(4) | No such entry; the register has Peksen and Drury (2010), another title, in International Interactions |

So, if the key says what this comparison says: **five of five caught, each for the right reason, no false alarm among twenty-five.** The key is the owner's; this line is confirmed or corrected when he shows it.

What that does and does not show is in `planted-error-test.md`: five is few (the true catch rate could still be anywhere above about 55%), and planted errors are easier than the ones a writer makes without knowing. Four of the five were in the citation, which an index shows at a glance. The one in a note (Oeppen and Vaupel) is the kind that matters most, and it was caught by reading the text. The next round should plant mostly wrong notes and wrong figures.

## Result against the key

*To be filled in when the key is shown.*
