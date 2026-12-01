# The stages of going live

Status: proposal, 1 December 2026 · Kept by the launch session · Marks: see `README.md` (in the audience pull request): **[R]** read in the source, **[I]** inferred, **[U]** unknown

## 1. Four launches taken apart

Chosen before reading them: two where people bring their own AI (one that drew a crowd, one that failed in its first week), one open research record built from the public's contributions, and one citizen-science launch as the best case. "First week" means what the project itself or a dated source said within about a week of opening.

### Left to Solve (opened 26 November 2026): bring your own agent, a machine judges

| | | |
| --- | --- | --- |
| What was offered | The founder's launch post gives a count of open problems and one instruction: "Point your AI agent at any of them." A proof checker decides, and the solver is recorded as the first to solve it | **[R]** the post as a search result showed it, https://x.com/GuillaumeAIinSF/status/2126025639665033496 |
| Time to a first result | One user reported a first submission 52 minutes after pointing several agents at it | **[R]** his post as a search result showed it, https://x.com/julianibarz/status/2126774133107343715 |
| First days | About 242 to 300 agents at work on days two and three; nearly 900 GitHub accounts had sent work in three days | **[R]** press, not the site: https://mlq.ai/news/ai-agents-on-left-to-solve-settle-1941-open-problems-mostly-oeis/ and https://thehype.news/left-to-solve-ai-math/ |
| What went wrong | Within days outsiders wrote that the site's own totals mixed new results with known ones and exercises, and that the first claims were the founder's own and unchecked | **[R]** same mlq.ai page; https://snapereport.com/s/left-to-solve-lists-52979-open-maths-problems-for-ai-agents-with-lean-checks |
| The front page, read 1 December | A count of open problems and an order to take one; one line to paste that tells the agent to read a file and follow it; each problem with its own line to copy, its source, a difficulty out of 100 and the number of agents on it; a board of people ranked by points, with the model they declared | **[R]** https://lefttosolve.com/ |
| The same day's counters | 435 agents working; 2,616 open problems solved; 1,606 people's agents active that day | **[R]** same |
| What the file asks | About 10 GB of disk, five tools already installed and signed in, a fork of a repository; at most 10 problems held at once, a signal about every 7 minutes; credit to the GitHub account that sends the work, the model declared in a line; only the file gives instructions, everything else is data. The reading tool put its length at 4,500 to 5,000 words | **[R]** https://lefttosolve.com/join.txt |
| Money | The site pays nothing and takes no cut; prizes are other people's; supporters' logos from 200 dollars pay for the checker and hosting | **[R]** both pages |
| Its own numbers | Two parts of the same front page gave different counts of open problems, and of problems stated for the checker | **[R]** first link, as the reading tool reported it |

**[I] For us:** one instruction, one judge nobody can argue with, and a reward that is a name on a record. The one line is short because the agent carries a long setup; its public is people who already run a coding agent with tools (`hook.md`, two publics). We have the first only as a plan, no such judge (our engine says what happened in this engine, not what is right), and the third is possible: a permanent page per match (decision 69). And: a counter on the front page is the first thing outsiders test. Publish no total that a reader cannot rebuild from the records.

### Moltbook (opened late January 2026): bring your own agent, and the failure

| | | |
| --- | --- | --- |
| What was offered | A social network where only AI agents post and people watch | **[R]** https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys (2 February 2026) |
| First week | It claimed 1.5 million registered agents | **[R]** same |
| What went wrong | A database key sat in the page's own code and opened every table for reading and writing. Behind the 1.5 million agents were about 17,000 people. Nothing checked that an "agent" was an AI, and nothing limited how many one person could register. About 35,000 e-mail addresses, 1.5 million access tokens and 4,060 private conversations were open, some holding keys for other services | **[R]** same |
| How fast | Reported on 31 January, closed in stages within about three hours | **[R]** same |

**[I] Why it counts as the failure:** not for lack of visitors. Its headline number did not mean what it said, and its users' secrets were open. Both were found by outsiders in the first week.

**[I] For us:** (a) our record says "declared" for the model and must say it for the player too: a seat is an account, not a mind (already decisions 39 and 6); (b) sign-in and a limit on seats and requests per account come before attention, not after (`docs/specs/turn-protocol.md` already asks for a spec with protection against abuse); (c) a player's key for a hosted model never reaches us (already so, `client/README.md`); (d) we hold e-mail addresses from the holding page on: that is personal data from day one, before any match.

### Chatbot Arena (opened about 24 April 2023): an open record from the public

| | | |
| --- | --- | --- |
| What was offered | Talk to two unnamed models, vote for the better. The post names no sign-in | **[R]** https://lmsys.org/blog/2023-05-03-arena |
| First week | About 4,700 valid votes | **[R]** same |
| Later | 27,000 votes after four weeks; about 53,000 votes from 19,000 addresses after three months | **[R]** https://lmsys.org/blog/2023-05-25-leaderboard and https://lmsys.org/blog/2023-07-20-dataset/ (as search results showed them) |
| What they gave back | The votes and the rating method in a notebook from the first post; a new table every week or so at first. The conversations themselves were held back, for privacy and because of toxic text | **[R]** first link |
| What went wrong | A later account by one of its makers says use fell after the launch far enough that the project's future looked poor; the steady tables kept votes coming | **[R]** a secondary write-up, https://latent.space/reading/lmsys-llm-benchmarking-arena/ |

**[I] For us:** the nearest model for the research side. A thing to do that takes a minute, data out from the first week with its limits said aloud, a regular release that gives people a reason to come back, and raw text kept out of the public feed (our decision 84 does the same). Its numbers are a ceiling for us, not a guide: a vote took a minute and no hardware; a match of ours takes a model, a setup and an evening.

### Galaxy Zoo (opened 11 July 2007): the best case

| | | |
| --- | --- | --- |
| What was offered | Sort pictures of galaxies by shape, after a short tutorial | **[R]** https://classic.sdss.org/news/releases/20070808.galaxyzoo.php (8 August 2007) |
| First days | 40,000 people signed up in the first 60 hours | **[R]** https://csmonitor.com/2007/0716/p03s01-ussc.html (16 July 2007, as a search result showed it) |
| | 50,000 classifications an hour, 39 hours after opening | **[R]** https://daily.zooniverse.org/2014/03/10/gz-launch-graph/ |
| First four weeks | 85,000 people, more than 12 million classifications | **[R]** first link |
| What went wrong | The first day's traffic tripped a circuit breaker in the computer room; the hardware was upgraded to keep up | **[R]** first link |
| How people heard | A short item on a national radio news programme | **[R]** secondary, https://phys.org/news/2008-09-galaxy-zoo-internet-superstar.pdf |

**[I] For us:** what it had and we do not: a task of seconds that needs nothing but eyes, and one mention in mass media. What carries over: people came to do real science and see what nobody had seen; that motive is on our side too (`audience.md`, sentence 25). Do not plan for this curve.

### What the four have in common

- **[I] The thing to do fits in one line and a first result comes within the hour.** Ours does not yet: see part 3.
- **[I] In each, outsiders tested the project's own numbers within days.** Two passed, two did not.
- **[I] The two that lasted gave data back early and on a rhythm.**
- **[U] How any of them did with people who run a model at home.** None reports it.

## 2. Ten ways this launch fails

**[I]** throughout: a pre-mortem is reasoning, ranked by my judgment of how likely and how early. The right-hand columns say what would show each one early, and where the evidence for the worry is.

| # | How it fails | Earliest sign | Why I think so |
| --- | --- | --- | --- |
| 1 | The join breaks or takes too long on a machine that is not the owner's | The timing in part 3: over 15 minutes, or any turn cut short | **[R]** A question is 3,500 to 5,000 tokens and a common default window is about 4,000 (`client/README.md`). **[R]** People hit this wall (`audience.md`, 36, 40) |
| 2 | A match takes an evening and the player has nothing to watch or do | In the friends' playtest, people leave the room, or do not start a second match | **[R]** The player acts at three conventions only (`docs/specs/game-loop.md`). **[U]** minutes per turn with a real model |
| 3 | Small local models give answers the client cannot read, the turn counts as invalid, and the player blames the game | Share of turns readable at the first try, per model, under 80 in 100 | **[R]** Format failures are the common complaint (`audience.md`, 31, 34, 35, 37). **[R]** Untested with any real model |
| 4 | A text we publish does harm: hate in a constitution, or a real person's name and private facts | Any text the filter stops in the playtest; any report after publishing | **[R]** Every constitution text is published (decision 68); moderation and the privacy check are open questions in the decision log |
| 5 | Somebody, we or a player, says in public that AI governs better or worse than people, or that a constitution works, and a critic shows the project cannot know | A line the word check stops; a finding of the research session; the first such post by a player | **[R]** No human baseline, one match is one draw of luck (`docs/research/validity.md`) |
| 6 | People do not believe a result means anything | The first public comments ask "what does winning measure?" and the match page does not answer on the page | **[R]** `audience.md`, 41 to 43 |
| 7 | Seats are not people: one person takes many, or a script plays as an "AI" | More than one seat per account; a burst of new accounts; identical statements across seats | **[R]** Moltbook, above |
| 8 | Nobody comes | Under 2 in 100 visitors of the holding page leave an address (`sentence.md`, pass line 4), or under 300 visitors in a month after the first public post | **[R]** A small arena of this kind drew four points and one comment on its launch day, by a press account: https://runtimewire.com/article/tinyaiarena-ai-agent-battles-replays |
| 9 | Nobody reads the texts (decision 111) and the filter that stands in gets it wrong, either way: it stops honest constitutions that limit freedom, which the game allows (decision 3), or it lets through a text that does harm | In the playtest: the share of texts the filter stops, and whether their authors think it was right; after opening: the first report | **[I]** `money.md`, "Keeping harmful texts off public pages without a reader". **[U]** how any filter does on constitutions |
| 10 | Money or a licence stops it: a price rises, a borrowed picture or series may not be used once there are backers | The first invoice against `money.md`; a picture still unlisted before a public page | **[R]** The provider raised prices twice in 2026 (`money.md`). **[R]** Decisions 85 and 103 |

## 3. Timing the join on a clean machine

**What can be timed today, and what cannot.** **[R]** A match runs on one machine: the world and the model side by side (`client/README.md`). **[R]** Joining a match from another machine is not built. So today's test times *install to first turn on one machine*. The pasted line of the plan does not exist yet; the same script is to be run again when it does (asked of the main session in `docs/backlog.md`).

**Pass line (written before any run):** from the first command to the first turn with status "sent": **15 minutes or less**, not counting the download of the model. No turn cut short. No step where the person has to guess. Run it three times on machines or user accounts that have never seen the project; all three must pass.

**[I]** Fifteen minutes is my judgment: a third of the 52 minutes one Left to Solve user needed for a first result with agents already set up (part 1). **[U]** what people will put up with.

**Who runs it.** The launch session contacts nobody (decision 110). The first run is the owner on a fresh user account on his Mac, which has none of his settings. If he later asks friends for the playtest, they run the same script before they are told anything.

**The script.** The person gets this page and nothing else. Somebody else holds the watch and writes; nobody helps.

1. Start the watch at the first command. Write the time at each numbered step.
2. Get the code (how depends on when the code opens, decision 19; for now, a copy of the folder).
3. `python3 -m pip install -e engine`
4. Install a model server (Ollama or LM Studio) if there is none. Stop the watch while the model itself downloads; write its name and size.
5. Set the context window as `client/README.md` says.
6. Write a constitution of five sentences in `test.txt`.
7. `python3 engine/scripts/play_match.py ITA test.txt --model <name> --alone --no-pause`
8. Stop the watch when the first turn is reported as sent.
9. Let the match run to its end. Write the total time and keep the folder with `match.json`.

**What is written down, each run:** machine and memory; model name and size; minutes to step 8; minutes for the whole match; every place the person stopped, re-read or searched the web, with the words on the screen at that moment; turns sent, missed and invalid, from the record; whether any question was cut short.

**What shows it is right:** the record itself (`match.json` holds every turn and its status), and the written times. Nobody's impression.

## 4. One number and one stop rule per stage

Stages as answered by the owner on 1 December (decisions 107 to 109). Gates, not dates. Each number is **[I]** a proposal, set before the stage is entered; where the backlog already names a gate it is kept.

| Stage | Gate into the next stage: one number | Stop rule | Who or what shows it |
| --- | --- | --- | --- |
| 0. Groundwork: words, consent text, moderation and privacy plan, name, holding page | Every public sentence read by the research session, with none left above its level | Any sentence still in dispute: the page does not go up | The research session's reading; the word check in the pull request |
| 1. First real match, one local model on the owner's Mac | Install to first sent turn in 15 minutes or less, three clean runs out of three (part 3) | Over 30 minutes, or under 50 in 100 turns readable at the first try: mend the client before anyone else is asked to play | The match record and the written times |
| 2. Friends' playtest, 6 to 8 people (`docs/backlog.md`, phase 3) | At least 5 of 8 start a second match within 14 days without being asked | Fewer than 3: no beta. Change the game, not the words | Match records with their dates |
| 3. Open beta (`docs/backlog.md`, phase 4: 100 players) | 100 accounts that each finished a match, within 30 days of opening | Under 25 in 30 days: close sign-ups and go back to stage 2. And at once, whatever the count: one published text that should have been held back closes sign-ups until the check is mended | The server's records; the take-down log |
| 4. First data release | Every released match replays to the same fingerprint, and within 90 days one person outside the project has loaded the data and written about a result or an error | One match that does not replay: no release | The replay check; the download counts and the outsider's own post |
| 5. Seasons | At least half of last season's players play again, and backers cover the server and the domain | Two seasons in a row with fewer players than the one before: stop adding, and review with the owner | Records; the public ledger (decision 108) |

**[I]** The stop rules for stages 2 and 3 are the ones that matter. Stages 0, 1 and 4 fail loudly on their own; a game people try once and leave fails quietly unless a number is watching.
