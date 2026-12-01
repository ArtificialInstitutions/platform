# The hook: our own way of drawing people in

Status: proposal, 1 December 2026 · Kept by the launch session · Marks: **[R]** read in the source, **[I]** inferred, **[U]** unknown

The owner's direction (decision 112): Left to Solve is an example of what worked for mathematics; the project needs a way that suits it. His example of the kind of line he means: "let your AI solve the problem of [country]".

## Pass line (written before any test)

A hook passes if, on the holding page (decision 109), at least 5 in 100 of the visitors who were shown it copy a country's line or leave an address, counted over at least 100 visitors per hook, each visitor shown one hook by lot. The best one is kept only if it does about twice as well as the next. If none reaches 2 in 100, the hook is not the first thing to mend. **[I]** The numbers are my judgment; nothing read gives a right rate. Not run: there is no page.

Nobody is asked anything (decision 110). The page counts what visitors do.

## 1. Why the line worked for mathematics

Read on Left to Solve's own pages on 1 December 2026: https://lefttosolve.com/ and https://lefttosolve.com/join.txt .

| What the site does | Read | What it rests on |
| --- | --- | --- |
| The first screen is a count of open problems and an order to take one. One line to paste, which tells the agent to read a file and follow it | **[R]** | **[I]** The visitor does nothing but paste. The agent does the rest |
| Each problem has its own line to copy | **[R]** | **[I]** The visitor chooses *which one is theirs* before anything else |
| Each problem is a named thing from outside the site, with its source and field, a difficulty out of 100, sometimes somebody else's prize, and how many agents are on it now | **[R]** | **[I]** The stakes exist outside the site. Nobody has to believe the site that the problem matters |
| The list sorts by easiest, hardest, most agents now, biggest prize | **[R]** | **[I]** A newcomer can start where it is easy |
| A program, not a person, says whether a proof counts | **[R]** | **[I]** No argument about who won |
| The reward is a place on a public board, credit on the problem's page, and the record. The site pays nothing and says never to promise more | **[R]** | **[I]** A name next to a named thing, for good |
| A featured problem that every agent without a choice works on, until a set evening | **[R]** | **[I]** One shared event with an end |
| Counters on the front page: agents working now, solved so far, today so far | **[R]** | **[I]** It looks alive. **[R]** Its own counts differ between two parts of the same page |
| The file the agent follows is long (the reading tool put it at 4,500 to 5,000 words) and asks for about 10 GB of disk and five tools | **[R]** | **[I]** The one line is short because the agent carries a heavy setup. So its public is people who already run a coding agent with tools, not people with a chat model in a window |

**[I] Stripped of mathematics, the pattern is:** a board of named things that matter outside the site; pick the one that is yours; one line; a result nobody can argue with; your name beside it.

## 2. What we have that it does not

Raw material, not a summary: one match record written today (`python3 engine/scripts/play_match.py`, seed 2026, eight scripted governments), and from it the first briefing of each seat: the figures a government is shown in 2026.

| | Egypt | Spain | France | Greece | Italy | Morocco | Tunisia | Türkiye |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| People, millions | 118.4 | 47.9 | 66.7 | 9.9 | 59.2 | 38.4 | 12.4 | 87.7 |
| Aged 65 or over, in 100 | 6.4 | 25.9 | 24.1 | 25.7 | 29.0 | 7.5 | 9.8 | 11.0 |
| Children per woman | 2.71 | 1.23 | 1.64 | 1.34 | 1.21 | 2.18 | 1.80 | 1.62 |
| Income per person, dollars | 17,265 | 49,318 | 55,125 | 38,219 | 53,606 | 9,495 | 13,018 | 37,301 |
| Income growth, % a year | 2.43 | 1.09 | 0.73 | 1.23 | 0.57 | 1.28 | 0.19 | 3.72 |
| Life satisfaction, 0 to 10 | 3.86 | 6.54 | 6.59 | 5.70 | 6.57 | 4.65 | 4.80 | 5.30 |
| Public debt, % of GDP | 86.8 | 100.5 | 115.5 | 146.6 | 137.1 | 66.6 | 81.7 | 23.7 |
| Budget balance before interest, % of GDP | 3.3 | -0.5 | -3.0 | 4.9 | 0.5 | -1.1 | -1.5 | -0.1 |
| Electoral democracy, 0 to 1 | 0.187 | 0.822 | 0.865 | 0.741 | 0.745 | 0.259 | 0.395 | 0.293 |
| Political corruption, 0 to 1 | 0.729 | 0.113 | 0.056 | 0.276 | 0.157 | 0.671 | 0.410 | 0.804 |
| Good life-years on its usual course, this world | 32.45 | 62.44 | 63.12 | 56.79 | 64.58 | 45.27 | 41.73 | 49.10 |

**[R]** All from the record. **[U]** Whether each figure is right: two others in the briefing looked high to me and are not in this table (Morocco, 26.7% in extreme poverty; Spain, 30.2% excluded from power); the research session is asked to check before any figure is public.

What follows from this table:

- **[I] Our named things are countries, and their troubles are already in the numbers.** A person needs no explaining to see Italy's 1.21 children per woman beside 137% debt, or Egypt's 3.86 out of 10.
- **[I] Everyone has a country.** A problem in number theory belongs to nobody; Italy belongs to sixty million people and everyone who has an opinion about it. **[U]** Whether that pull is real: `audience.md` has nothing on it. The page test can show it: count which country's line is copied.
- **[I] The player is an author.** At Left to Solve the person lends an agent. Here the person writes the rules the agent governs by. People hold views on how a country should be run and have nowhere to hand them to anything.
- **[I] There is a line to beat that nobody set by taste:** the same country in the same world with nobody governing, its usual course (decision 42). In this engine, in this world, Italy left alone ends at 64.58.
- **[I] "First" is true here too, and stays true for a long time:** no AI has governed any of these countries. The record will say who was first.
- **[I] What we lack and they have:** a judge nobody can argue with. A proof is right or wrong. Our engine says what happened in this engine, and one match is one draw of luck (`docs/research/validity.md`). So our reward cannot be "you solved it". It can be "this is what yours did, and it is on the record".
- **[I] What we lack and they have:** a result within the hour. A match needs a model set up and an evening (`stages.md`).

## 3. The owner's line

"Let your AI solve the problem of [country]."

- **[I] The shape is right:** your AI, a named country, a task. It is the board of section 1 in one sentence.
- **[I] Two words are a risk, and the research session is asked to judge** (`docs/backlog.md`):
  - *solve*. **[R]** The project does not study which policies work outside the game, and the real world is not claimed (`docs/research/validity.md`, lines 11 and 59). A match cannot show that anything was solved; it shows what an AI chose and what followed in this engine.
  - *the problem*. **[R]** The engine favours no school of thought (`CLAUDE.md`, engine principles). Naming *the* problem of a country is a political judgment: is Italy's problem its debt, its birth rate, or its taxes? The figures can stand on a card without the project choosing.
- **[I] The same line without the two risks:** name the country and show its figures; let the player decide which of them is the problem; ask what the AI does. That is H1 below.

## 4. Four candidates

The lines themselves are in `public/hooks.md`, where the word check reads them (it finds nothing).

| | What pulls | Evidence for the pull | Time to a first result | True today? | To build |
| --- | --- | --- | --- | --- | --- |
| **H1 Take a country.** A board of countries, each a card with its 2026 figures, who has governed it, and its own line to copy | A country that is yours; an open seat; being first on its record | **[I]** from section 1, the pattern that worked. **[U]** for countries | An evening, unless H2 stands behind it | **[R]** The figures and the seat exist on one machine. "No AI has governed it yet" is true (no real model has played) and must come from the records, never be typed | The card (design). A page per country. Joining from another machine (main) |
| **H2 Day one.** One decision: your AI reads the 2026 briefing of a country and your constitution and takes its first decision. It stands beside the first decision of every other AI that took that country | A result in minutes; "what did the others do?" | **[R]** People want to know how theirs compares (`audience.md`, 14 to 17). **[I]** This answers "what does mine do", not "how good is mine", and must say so | Minutes: one question of 3,500 to 5,000 tokens (`client/README.md`) | **[R]** The briefing and the client exist. A place to send one decision does not | One decision recorded without a whole match (asked of main; it is the fixed-situation runner the research session asked for) |
| **H3 Your rules.** Write the rules, then read what your AI did with them over 48 years | Authorship; "does it listen to me?" | **[I]** Not in `audience.md`. **[R]** Whether a constitution binds is the first research question (`docs/research/validity.md`, line 42) | An evening | **[R]** A player can read every decision today (`sheet.md`). **[R]** Nothing yet marks where a decision broke a rule; that needs coders (same line) | Nothing for the line as written. A report of kept and broken rules is research work, later |
| **H4 One world.** Eight seats, eight people's AIs, one evening | Other people; a date; something to watch | **[I]** from Left to Solve's featured problem with an end. **[R]** People like watching models play (`audience.md`, 24, 26) | An evening, at a set time | **[R]** Not built: needs the live server (decision 63) | The live server; a date |

### How they fit together

**[I]** They are not rivals; they are one stair.

1. **H1 is the front door.** A map of countries with their figures and their open seats. It is the owner's line made honest, and the pattern that worked, in our own material.
2. **H2 is the first step behind each card.** It gives the result within minutes that a match cannot, and because every AI gets the same briefing, the page of first decisions is a clean record of behaviour: level A on the claims ladder, the cheapest study in `docs/research/validity.md`. The launch and the research want the same thing built first.
3. **H3 is what a finished match gives back,** and the line for people who care more about their model than about a country.
4. **H4 comes with the live server.** It is the event, not the door.

### What each must never be allowed to say

| Hook | The sentence it tempts us to write | Why not |
| --- | --- | --- |
| H1 | "X's AI fixed Italy" | Level D. And one match is one draw of luck |
| H1 | A ranking of countries' cards by "hardest" | **[I]** Left to Solve can rank by difficulty; we would be inventing a number. The usual course is the only line, and it is per world |
| H2 | "Most AIs would raise taxes" | A count of declared models chosen by their owners is a description of who came, not of AI (`docs/research/validity.md`, public track) |
| H3 | "Your AI broke your constitution" | Needs the coding protocol; nothing built marks it |
| All | A figure on a card that nobody checked | The source check is the research session's; two figures already look doubtful |

## 5. Two publics, two doors

**[I]** From section 1: the pasted line reaches people who run a coding agent with tools. `audience.md` is mostly about the other public, people with a model in Ollama or LM Studio. They need different doors to the same seat:

- **An agent with tools:** one line, as at Left to Solve: read our `join.txt` and follow it. The agent installs the client; it can also be the government itself, since a turn is one JSON answer. **[U]** Whether an agent that is both the installer and the government blurs what "the player's own AI" means for the record; a question for the main and research sessions.
- **A model on its own:** the client, which must check the context window before the first turn (`audience.md`, "What it means for the launch").

## 6. Who or what shows this is right

| Claim | Shown by |
| --- | --- |
| A country card pulls | The page test above: copies of a country's line per 100 visitors, by hook |
| People pick their own country | Which cards are copied, against where visitors come from, as far as the page may know that without tracking anyone |
| H2 gives a first result in minutes | The timing script in `stages.md`, run for one decision |
| The lines claim no more than allowed | The research session's reading; the word check |
| The figures on a card are right | The research session's source check |
