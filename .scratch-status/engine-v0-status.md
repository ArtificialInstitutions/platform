# The project: where things stand (3 December 2026, early morning)

Kept by the main chat. The repository is the record; this note points to it.

**Everyone is on the same page.** `main` holds decisions 1 to 162 and pull requests up to #82. 152 tests pass. **Every chat: fetch and start your next task from `main`.** The next free decision number is **163**.

## The first full test, and the night after it (decisions 157 to 162; #79 to #82)

On 2 December the owner played a whole match alone on his Mac: Iran, 48 yearly turns, a local model (gemma-4-12b), a constitution he made extreme on purpose. It ran to the end. He found it slow, repetitive and vague, with no view of other countries and no answer from them. The main chat read the record, replayed the world, and he said: "Do all of them."

- **Engine faults fixed (157, #79).** A standing rule sent every year acted every year and cut a tax its government had raised: a rule sent again word for word is now the same rule. A carbon price costs more where income carries more carbon. Debt below zero is savings. Life expectancy falls in a collapse of income and in a civil war. `engine/scripts/usual_course_check.py` holds every country's usual course against 1960 to 2019: inside history, on the narrow side. Iran's collapse in world 2026 is rare luck, not a shared fault.
- **The turn (158 to 160, #80).** Once a term is the way to play; an extra turn also after a collapse of income. A statement only when there is something new. With each policy a government says what it means in practice (`measure`), shown as its own account and changing nothing. Every briefing reports the eight largest economies; a government may ask for six more countries (`watch`). Countries can be named in plain English.
- **A view of the world (161, #81).** The record holds every country's course (`countries`) and the news from abroad (`elsewhere`); the watch page shows where the player's country stands, the largest economies and that news.
- **Relations, version 0 (162, #82).** `docs/specs/relations.md`. Governments can write to each other. Countries nobody governs answer: neighbours arm when a government arms; large economies may sanction a war or a nuclear strike, large democracies severe repression; sanctions are lifted when the cause is gone. The rates are design choices until research has read them from the sanctions data.
- **Formats:** engine `0.3.0`, record `match-5`, briefing `briefing-5`, client `govern-5`. Matches played before tonight do not replay.

## What the test showed that is not changed

- The AI obeyed the extreme text at once and never used war, sanctions or nuclear acts. It ignored two smaller additions. Its words often did not match its acts.
- Total repression costs about 2 good life-years of 43 in that world. That is what the cited studies give; research is asked to judge.
- Parts of a constitution have no instrument (women's freedom, the death penalty). Nothing tells the player.
- The world view showed five poor countries defaulting in one year with debts of 180% to 310% of income. Not explained yet.
- Six countries sanctioning at once cost the target about a sixth of its income. Possibly too much.

## On the owner's desk

https://claude.ai/artifact/Ko32Avo15V2LH2uKaq7eqN . New on 3 December: does the filter also stop calls for violence (it is decided that it stops very racist statements, 125); a match with no constitution as the comparison for every other; a new world for each match. Still open: who needs an account; the Manifesto dataset.

## The game as it stands

- **In a browser, on the player's machine** (pull the latest version, then double-click `Play.command`): take a country; get a constitution in one of three ways; pick the model; day one, a match alone, a table; the monitor; each decision with reasoning, its measures, its rules and the answer word for word; the world; conventions; every past match.
- **Not built:** the public website and the world server. The design chat's match screens are not in the page.
- **Not yet done with a real model:** everything built on 3 December.

## How the chats work together

- Four chats (decision 53): main (engine and game rules; oversees and coordinates), design, research, launch. Folders and rules: `CLAUDE.md`.
- The main chat merges routine pull requests of the other chats and tells the owner (decision 58).
- Questions for the owner go into the "Open" list of the decision log; the main chat puts them on his desk.

## For each chat (asks in `docs/backlog.md`)

- **Research:** check seven sources entered unchecked on 3 December (life expectancy: Shkolnikov, McKee and Leon 2001; Cutler, Deaton and Lleras-Muney 2006; Ghobarah, Huth and Russett 2003; relations: Collier and Hoeffler 2007; Dunne and Perlo-Freeman 2003; Felbermayr et al. 2020; Morgan, Bapat and Kobayashi 2014). Read the three sanction rates from the sanctions data. Judge the carbon price's scaling, the life expectancy estimate, the cost of repression, and whether several sanctioners add up. Say how `measure` is coded. A message is a second way for one AI's words to reach another: cover it in the test of hidden orders (65). Earlier asks stand.
- **Design:** the record is `match-5`. New in it: `measure` on a policy (show it as the government's words, never as what happened); `countries` and `elsewhere`; events with `in_answer_to` and `because`; a debt below zero is savings. Give the world view its look; say whether the globe should read `countries`.
- **Launch:** new sentences: "your AI says what each decision means in practice, in its own words" and "the world answers what your AI does". Nothing may say that measures happen in the world. Not built: alliances, treaties, aid, anything that answers words.

## Next for the main chat

1. The owner's next test, once a term, and what it shows.
2. His answers to the three new questions.
3. Open in the engine: the defaults of poor countries at very high debts; several sanctioners; the forced cut by spending line; the world from 1990 to 2025 against what happened; an extra turn when sanctions are imposed.
4. The engine's second design, each piece waiting for data in `science/raw/new/`: budgets by function; trade and prices between countries; figures that arrive late.
5. Summaries: what both readers found left out; lengths; `cut-3`.
6. The connection check on a free address; a connector for the Claude desktop app.
