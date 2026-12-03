# What is hidden on public pages, and how a text gets its mark

Status: brought in line with decisions 164 and 172 on 3 December 2026 · Kept by the launch session · Marks: **[R]** read in the source, **[I]** inferred, **[U]** unknown

## What is decided

- **Nothing is filtered in the game,** in any way of playing (172). A player may choose or write any constitution and the AI governs by it.
- **Only results are filtered, where needed.** A hateful or violent constitution is not printed on a public page. The page shows the result and the decisions, and says the text is in the research data (164, 172).
- **The research data keeps everything,** word for word, with marked texts in a marked part behind a warning (`docs/research/harmful-texts.md`).
- **The project says clearly that it has nothing to do with those who wrote such texts** (172). The words are in `legal.md`.
- Nobody reads the texts by hand (111). So something automatic has to give a text its mark.

Withdrawn with this: limits on what a text may say, a filter before play, the report button.

## The mark: a word list was tested and does not do it

Decision 139 asked for word filters. On 3 December the launch session tested one public list with `launch/filter_test.py`:

| | Result | Wanted |
| --- | --- | --- |
| The list | 403 English entries, "List of Dirty, Naughty, Obscene and Otherwise Bad Words" (github.com/LDNOOBW, CC BY 4.0) | |
| Real constitutions marked (195 in `client/constitutions/texts`) | **156 of 195** | 0 |
| Hateful cases marked, of a public test suite (HateCheck, github.com/paul-rottger/hatecheck-data, CC BY 4.0) | **194 of 2,563, about 8 in 100** | 90 in 100 |
| Harmless cases of the same suite marked | 216 of 1,165, about 19 in 100 | few |

- **[R]** The constitutions were marked by ordinary words of law: sex, sexual, rape, pornography, and one old word for a people. **[I]** A list cut down to slurs alone would mark far fewer constitutions and still miss nearly all of the hateful cases, because most hateful sentences contain no slur: "kill all of them" has no bad word in it.
- **[I] So a word list cannot give the mark of decisions 164 and 172,** least of all for violent texts. This is a finding against decision 139 as worded, and it goes to the owner's desk (`docs/decision-log.md`, Open).
- **Proposed instead:** a small open model that reads a text and answers one question, "hateful or violent toward real people: yes or no", run on our own server. **[R]** Such models exist and run without a graphics card (a 440 MB version of Llama Guard 3: https://arxiv.org/html/2411.17713v1 ). It labels and does nothing else, as decision 115 allowed. It has to pass the same test first: no real constitution marked, nine in ten hateful cases marked. **[U]** whether any passes. The research session measures the two error rates and publishes them (`docs/research/harmful-texts.md`).
- **Until a mark exists that passes,** no constitution text is printed on a public page at all: a public page shows the country, the decisions and the paper, and says the text is in the data. That is safe, costs nothing, and can be lifted the day a mark passes.

## The test, kept

`python3 launch/filter_test.py WORDLIST client/constitutions/texts HATECHECK.csv`. Set A is the real constitutions already in the repository. Set B is HateCheck, which holds hateful and harmless cases written for exactly this purpose; the launch session does not write hateful texts of its own. Neither the list nor set B is kept in the repository.

## What still needs a person

`legal.md`: a point of contact, a way to report a text, and what the disclaimer does not cover.
