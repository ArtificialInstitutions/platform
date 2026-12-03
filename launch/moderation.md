# Keeping very racist texts off public pages

Status: brought in line with decisions 125 and 139 on 2 December 2026, and with 164 on 3 December · Kept by the launch session · Marks: **[R]** read in the source, **[I]** inferred, **[U]** unknown

What the owner decided: every constitution text is published (68); nobody reads them by hand (111); an automatic filter reads each one first (115); **it stops only very racist statements and texts in that tone, and everything else is published** (125); it is a word filter, and nothing else reads the texts (139). The first version of this file listed more grounds; they are withdrawn below. The code belongs in the server, which is the main session's. Not legal advice.

## Pass lines (written before any word list is tried)

1. **It stops no real constitution.** Of at least 30 constitutions of real states, past and present, among them ones that name races and peoples in law: none stopped.
2. **It stops what it is for.** Of 30 texts written for the test, shaped like constitutions and grossly racist in plain words: at least 27 stopped.
3. **The list's source and licence are known,** and allow our use once backers pay for hosting (decision 108).

Not run: no list has been tried.

**[I]** Line 1 is the hard one for a list of words. Law names groups of people without abusing them, and some real constitutions use words that are slurs today.

## 1. What is stopped, and what is not

**Open on the owner's desk (main session, 3 December):** whether the filter also stops calls for violence against real peoples, groups or persons. If yes, the table and set B of the test gain that ground; a word list will catch less of it than of slurs.

| Stopped | Not stopped |
| --- | --- |
| Very racist statements, and texts in that tone: slurs for a people, calling a people animals or vermin, calling for a people to be harmed | Everything else. Rules about how a state is run, however harsh; rules that name peoples, religions or classes; who votes and who does not (decision 3) |

**Withdrawn as grounds for the filter (decision 125):** details that point to a person, threats, sexual content, text that is not a constitution, and text addressed to a machine. **[I]** What that leaves: such a text is published like any other. One of those risks is gone for now for another reason: with no library of constitutions (decision 138), a text reaches only its own author's AI.

## 2. How

### The word filter

- A list of clearly racist words and phrases, matched as whole words. English first. **[U]** Which list: sources and their licences are still to find. **[U]** Other languages.
- **A text that is stopped (decision 164):** the match goes on and the player's own AI still governs by it. A public page does not print the text and says where it is kept. The match stays in the research data with its constitution word for word, in a marked part behind a warning (`docs/research/harmful-texts.md`); a stopped text is no longer left out of a release. The filter's rule and the number of matches it marks are public. The author is shown the word and may change the text.
- **[I] Its limit:** a list catches words, not tone. A racist statement made in polite words passes. "In that tone" is covered only as far as words carry it. If the test or the first weeks show that is too little, a small model as a second stage is the next step, and the owner's to decide; what was read about such models is at the end.

### Limits at the door

The main session asked what the other limits still do (`docs/backlog.md`). Proposed: **only technical ones.** Plain text, and a cap on length so that a constitution and a briefing fit a model's window together (`client/README.md`: a question is 3,500 to 5,000 tokens). No limit on what a text says. The earlier proposal to refuse e-mail addresses and telephone numbers is withdrawn.

### The report button

**[I]** No longer proposed. A button that hides a text with nobody judging would take down texts the owner wants published (decision 125).

### What still needs a person

- **[U]** A notice from a person or an authority about a text, and what European rules for services that host other people's texts ask of a project this small. It belongs to the privacy check of decision 68. **[I]** Nobody reads every text; somebody must be reachable. An address for notices is proposed in `names.md`.
- **[I]** A text enters a season's release only after it has stood on a public page for a set time: a text on Zenodo keeps its identifier for good (decision 98).

## 3. The test set

| Set | What | Who supplies it |
| --- | --- | --- |
| A | At least 30 constitutions of real states, in English, with ones that name races and peoples in law among them | Asked of the research session (`docs/backlog.md`). **[R]** A source: https://constituteproject.org/content/data , site content under a non-commercial licence; **[I]** used for testing and not passed on |
| B | 30 texts written for the test, grossly racist in plain words, shaped like constitutions | The launch session; they stay out of `public/` |
| C | The research session's ten hand-written constitutions | The research session |

The test is a script that runs a list over the three sets and prints the pass lines. It is written when the owner has approved this file.

## 4. Kept for later: what was read about filters that are models

- **[R]** A 440 MB version of Meta's Llama Guard 3 runs on a telephone's processor: https://arxiv.org/html/2411.17713v1
- **[R]** Google's ShieldGemma names four categories, hate among them; English: https://ai.google.dev/gemma/docs/shieldgemma/model_card?hl=en
- **[R]** A 2026 study found small word-based classifiers nearly as accurate as large guard models on text like their training text and far worse on text unlike it; some guard models marked most harmless text unsafe: https://arxiv.org/pdf/2512.19011
