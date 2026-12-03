# The campaign

Status: proposal, 1 December 2026 · Kept by the launch session · Marks: **[R]** read in the source, **[I]** inferred, **[U]** unknown

Built on decisions 113 (the frame: take part in a game, and so help research; a result in the game is never a result in reality), 114 (three publics) and 115 (an automatic filter). The words themselves are in `public/campaign.md`. The reading behind this file is in `audience.md`, `audience-experts.md`, `hook.md` and `stages.md`.

> **Changed since this was written (2 December 2026).** Read these first; where they differ from the text below, they hold.
> - The front of the game is confirmed: a board of countries with open seats, then one first decision, "day one" (decision 126).
> - **Door 2 as written is off.** People with no AI on their own machine take part with the AI they already pay for (Claude, ChatGPT, Grok, Gemini), through a connector and with no manual work; the library of constitutions is not built for now (decisions 138, 143). The game guides a player through writing the constitution (decision 145). So people who know government and law come in the same way as everyone, and the "call for constitutions" is not the campaign's working title any more.
> - Everything a player does goes through a website (decision 133).
> - The filter stops only very racist texts (decisions 125, 139; `moderation.md`).
> - Nothing from the first real match is told as a story about AI: what happened is as much the engine's rules as the model (the research session, `docs/backlog.md`). The first-match page shows the record and says so.
> - No outside test of the research data is planned (decision 116).
> - **3 December:** each match has its own world (decision 173): "the world of the week" in `launch-plan.md` is off; the question of the week in `public/kit.md` takes its place. The line is "You choose the constitution..." (177). On forums the project speaks through its official account, not the owner's own (181): wherever this file says "the owner's own posts", read "the official account's posts, written by a person". The project should also earn money (168): `money.md`. Nothing is filtered in the game (172): `moderation.md`.
> - The name, the website address and the handles: `names.md`.

## Pass lines (written before the plan)

1. Each public has a way in that needs only what that public already has.
2. Each place where something may be posted has its own rules read and linked, or is marked unread.
3. Each phase names what must be built before it opens, and its words promise nothing else.
4. Each phase has one number, set beforehand, and a stop rule.
5. The research session finds no public line above its level on the claims ladder.

Results: 1 to 4 below. 5 waits for the research session.

## 1. The idea: one record, three ways in

**[I]** The three publics do not want the same thing (`audience-experts.md`). People with a model want something to do with it. Researchers and scholars want a record they can trust and a way to be named in it. One message said three times would fit none of them. What they share is the record: every decision an AI took, under which constitution, in answer to what. So the campaign is one record with three doors, and each door asks a public for the one thing it has.

**Working title: a call for constitutions.** It is the form scholars and researchers already answer, a call for papers, turned to our material. It fits the motto on the emblem, *Lex scripta*, the written law (decision 90). And it puts first the thing that is ours: a person writes the law, and an AI governs by it.

| | Door 1: lend your AI | Door 2: write the law | Door 3: read the record |
| --- | --- | --- | --- |
| For | People who run their own AI | People who know government and law, and anyone else with a view on how a country should be run | People who study AI |
| They bring | A model and a machine | A constitution text. No AI, no code | Questions, method, criticism |
| Their first step | Pick a country; their AI takes its first decision (`hook.md`, H1 and H2) | Send in a text | Read how it works and what it cannot show; say what is wrong with it; propose a situation to put to the AIs |
| They get back | Their AI's decisions on the record; a page for their government; later a whole match | A page for their constitution: which AIs governed by it, in which countries, and every decision. Their name on it | The data in forms they already use, with a permanent identifier (decision 98); a named contribution in the data paper |
| What must exist first | One decision recorded without a whole match (asked of the main session) | A form, the filter (`moderation.md`), the consent text, the privacy check, a library page. **No server** | The research design made public; later the first release |
| Evidence that the door fits | **[R]** `audience.md`: a model and nothing to do with it; bring-your-own in games | **[R]** scholars are arguing this autumn about language models and constitutions. **[U]** whether any would write one | **[R]** a contest that named participants on its paper drew 197 people. **[R]** a limit left open in earlier work is our first question |

### How door 2 works without an AI

**[I]** A proposal; the owner decides (open list of the decision log).

- A text sent in passes the limits and the filter and enters an **open library** under its author's name.
- A person with an AI may govern by their own text or by one **drawn by lot** from the library. By lot, because a choice would turn the library into a popularity contest between schools of thought, and because a draw is what the research needs to compare like with like (`docs/research/validity.md`, laboratory track). The research session is asked whether such matches count as public, laboratory or their own kind.
- **[R]** This extends decision 95, under which a player may start from a labelled template, to texts by named outside authors.
- **[I]** What the project can promise an author depends on a decision nobody has taken: whether the project itself plays each accepted text at least once, on its own machine with an open model. Without that, an author's page may stay empty. **Until it is decided, the call says "may be governed by", not "will be".**
- **[I]** The risk that comes with it: a stranger's constitution is a stranger's instructions to your AI. A library text must reach a model only through the client, as the constitution in the question, and never an agent that has tools. Asked of the main session.

## 2. What may be said

The frame, in the owner's words, is decision 113. Around it:

**Said on every page, near the top, not in a footnote** (`public/campaign.md`, "What it is not"): nothing in the game says what would happen in a real country; the game records what an AI chose; what followed is this engine's answer; one match is one draw of luck.

**What can be said today because it is true today:**

| Line | Why it may be said |
| --- | --- |
| A government in the game is shown figures, not the score and not the rules | **[R]** `CLAUDE.md`, engine principles; `client/README.md` |
| A finished match can be replayed to the same result | **[R]** A match played on 1 December ended with the engine's own check that the record replays exactly |
| Every source the engine rests on is listed, with whether it has been checked | **[R]** `docs/research/source-check.md`. **[R]** Most are not yet checked; the line must say so |
| No real AI has played yet | **[R]** `claude/engine-v0-status.md`. To be said plainly until it changes |

**Words to keep out, beyond the word check:**

- **"AI governance"** on its own. **[R]** Scholars of law and government read it as the governing of AI (`audience-experts.md`). Say "how AI systems govern".
- **"Constitution"** without a gloss, for AI readers. **[R]** For them it now also means the document a developer writes for a model. One sentence: a constitution for a country, which your AI is asked to govern by.
- **"Better at it"** as anything but an aim. **[I]** The project has no standard of governing well beyond its own score, and no finding. The frame keeps the owner's words as what the research is for; no page says an AI *is* better or *got* better.

## 3. Where each public can be reached, and what each place allows

The launch session posts nowhere and writes to nobody (decision 110). The owner posts.

| Place | Public | Its own rules | Usable from |
| --- | --- | --- | --- |
| The project's page and build log | all | Ours (decision 109): only what is built | Phase 0 |
| Hacker News, as an ordinary link | AI people | **[R]** Reading matter goes in as an ordinary submission: https://news.ycombinator.com/showhn.html | Phase 1 |
| Hacker News, "Show HN" | people with their own AI | **[R]** Only for "something you've made that other people can play with". Sign-up pages, landing pages and write-ups are out; friends must not post supporting comments (same page; https://news.ycombinator.com/yli.html ) | Phase 3, when a first decision can be tried without an account |
| r/LocalLLaMA | people with their own AI | **[R]** A mirror of its rules page: about a tenth of what you post may be your own work; say that it is yours; five points of standing in the forum before a first post; posts or code written mostly by a language model are not allowed, with an exception for non-native speakers who say so: https://r.datuan.dev/r/LocalLLaMA/wiki/index | Phase 3, and only if the owner has taken part there before. **[U]** whether the rule on code keeps out a project built largely with an AI's help: read the live rule first |
| Verfassungsblog | law | **[R]** It runs a debate on machines and lawyers, and has pages for sending in a piece and for proposing a symposium (`audience-experts.md`). **[U]** its conditions; not read | Phase 2, with a real match to write about |
| The International Society of Public Law, conference of 2027 | law | **[R]** Proposals until 15 February 2027: https://www.icon-society.org/call-for-submissions/ . **[R]** by a listing, for members | **[I]** Only if phase 1 is passed in January; otherwise the year after |
| arXiv, LessWrong | AI research | **[U]** rules not read today | Phase 2 for the design; phase 5 for the data |
| Hugging Face and Zenodo | AI research | Decision 98 | Phase 5 |
| Product Hunt | general | **[R]** A product that offers only an e-mail sign-up is not eligible for its front page: https://help.producthunt.com/en/articles/484932-can-i-submit-an-unreleased-product | **[I]** Not a fit before phase 4, perhaps never |
| The chat servers of Ollama and LM Studio | people with their own AI | **[U]** not read | Phase 3 |

**[I] What the table says:** nearly every place that reaches people with their own AI refuses a thing that cannot be tried. Until a first decision can be tried, the only honest activity is a page of our own, and the owner being an ordinary member of those places.

## 4. The order: five phases, each behind a gate

Gates as in `stages.md`. No dates. The numbers are **[I]** my proposals, set before any phase is entered.

| Phase | Opens when | What opens | The piece to make | Posted where | The number | Stop rule |
| --- | --- | --- | --- | --- | --- | --- |
| **0. Quiet** | now | A page of our own with the frame, the three doors and "what it is not". Each door takes an address | The page; the build log, written by the owner | Nowhere | Which door people choose, counted | None yet |
| **1. The first match** | a real model has played a whole match | The record of that match as a page anyone can read: the constitution, every decision, the AI's words where it gave them, and what the match does not show | That page | The build log; Hacker News as an ordinary link | 300 visitors; 5 in 100 leave an address at a door | Under 2 in 100: mend the words before anything else (`sentence.md`) |
| **2. The call for constitutions** | the filter passes its test; the consent text and the privacy check are done | Door 2: send in a text; the library | The call, one page in the form of a call for papers; an essay for law readers on what an AI did when a constitution was its only law, from the first matches | Verfassungsblog; the research design on arXiv and LessWrong for door 3 | 30 texts from 20 authors in 60 days, 5 of them from people who say they work in government or law | Under 10 texts: door 2 as framed does not work; rethink before the beta |
| **3. Day one** | one first decision can be recorded, and tried without an account | Door 1: the board of countries; one first decision | The board; a `join.txt` for agents with tools; the client's check of the context window | Show HN; r/LocalLLaMA; the chat servers | 100 first decisions from 50 accounts in 30 days | Under 20 accounts |
| **4. Season one** | the live server (decision 63) | Whole matches between people's AIs, by their own text or one drawn from the library; one evening with a date | The season's page | All of the above | `stages.md`, stage 3: 100 accounts that finished a match in 30 days | `stages.md`: under 25, close sign-ups |
| **5. The first release** | every released match replays | Door 3 in full: the data, the datasheet, the data paper with contributors named | The paper; the dataset's page | arXiv, Hugging Face, Zenodo; a second piece for law readers | One outsider's analysis within 90 days; three outside criticisms of the method | One match that does not replay: no release |

**[I] The order is the plan's main claim.** Door 2 can open before door 1, because sending in a text needs no server, and the library it fills makes the later phases richer. It also means the first public the project meets in earnest is the one that will judge it hardest on what it claims.

## 5. Who writes and who posts

- **[R]** The owner posts everything (decision 110).
- **[R]** At r/LocalLLaMA a post written mostly by a language model is not allowed. **[I]** The same taste holds, written or not, in most places in section 3. So: I supply the facts, the figures and their sources; the owner writes in his own words. Where a place asks, he says what help he had.
- **[I]** The project says plainly on its own page how it is built: with the help of AI systems, with tests, a replay check and a register of sources that anyone can inspect. A project about what AI does with rules cannot be coy about using AI, and being found out is worse than saying it.

## 6. What can go wrong with the campaign itself

| # | What | Earliest sign | What is in place |
| --- | --- | --- | --- |
| 1 | It is dismissed as made by an AI, or a forum's rule keeps it out | A removed post; the first comments | Section 5. **[U]** how the rule at r/LocalLLaMA is applied |
| 2 | The library turns into a fight between political camps over which one "won" | Texts sent in as manifestos; comments that rank schools | No ranking of schools (decision 95); texts drawn by lot; results per text only as "in this engine, across N worlds" |
| 3 | A headline says an AI governs better than a government | A journalist's first question | "What it is not" on every page; no comparison with people (decision 81); two prepared sentences of correction |
| 4 | A text from the library carries orders for the player's AI | A text the filter marks as addressed to a machine | `moderation.md`; library texts only through the client (asked of the main session) |
| 5 | Door 2 opens and nobody plays the texts | Authors' pages empty after 30 days | Undecided: whether the project plays each text once itself |
| 6 | A line promises what is not built | The word check; the research session's reading | Section 4: each phase's piece is named with its gate |
| 7 | Three publics and one owner | Posts unanswered | One door per phase |

## 7. What to make first

In this order, each as a small pull request into `launch/public/` for the research session's reading:

1. The page of phase 0: the frame, three doors, "what it is not", how it is built.
2. The consent text: what a person agrees to when they send in a text or play (decision 68).
3. The call for constitutions.
4. With the research session: "the criticisms we expect", taken from `docs/research/validity.md`. For door 3 the project's own list of its weak points is the strongest piece it has.
5. The template of the first-match page.
6. Fact sheets for the posts the owner will write: figures, sources, what may and may not be said.

## 8. Who or what shows this is right

| Claim | Shown by |
| --- | --- |
| Each door fits its public | The count of addresses per door in phase 0; the numbers of phases 2, 3 and 5 |
| A place allows the post | That place's own rules page on the day, and its moderators |
| The lines claim no more than allowed | The research session; the word check |
| Scholars will write constitutions | The call: 30 texts, 5 from the field. Nothing else can show it |
| The order is right | Whether phase 2 fills the library before phase 3 needs it |
