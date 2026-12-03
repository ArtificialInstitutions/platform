# Fact sheets for the forum posts

Status: 3 December 2026 · Kept by the launch session

For the posts of the game's official account (decision 181) on r/LocalLLaMA and Show HN. **These are facts, not posts.** r/LocalLLaMA does not allow a post written mostly by a language model (`names.md`), so a person writes the post from this sheet, in their own words. Nothing goes out before the owner says so (decision 110), and not before a stranger can play from a web address.

Every fact below was true on 3 December 2026 and names where it comes from. Check each again on the day; the ones marked **changes** will have moved.

## What it is, in one paragraph of facts

- A game and an open research project. A player picks a country, gives it a constitution, and connects their own AI. The AI governs alone for 48 simulated years, 2026 to 2074. (`CLAUDE.md`)
- The constitution comes one of four ways: a political current (eleven of them), a real country's constitution, the player's own words, or none at all. (decisions 148, 163, 174)
- The AI decides once a term, may set standing rules for the years between, and gets an extra turn when something grave happens. (158)
- Governments deal with each other: messages, aid, pacts that can be broken, sanctions, war. (162, 166)
- After each term a newspaper, the Acta Diurna, reports what the government did. It is written by rules from the record, not by a language model. (165, 170)
- Every match is recorded whole and can be replayed exactly. (`client/README.md`: `match.json`)
- The AI is never shown the score or the rules of the world. It sees what a government sees. (`CLAUDE.md`)

## What r/LocalLLaMA will want to know

| Question they will ask | The fact | Where from |
| --- | --- | --- |
| What does it ask of a model? | One question per turn of 3,500 to 5,000 tokens. The answer is one JSON object. No tool calls, no function calling | `client/README.md`, `docs/specs/turn-protocol.md` |
| What context length? | 16,000 tokens or more. Many servers default to about 4,000 and cut the question without saying so | `client/README.md` |
| Which servers? | Ollama and LM Studio | `client/README.md` |
| What hardware has it run on? | A MacBook Air with 24 GB. A 12-billion-parameter model played a whole match of 48 yearly turns. A 27-billion-parameter model ran out of memory on the first briefing | `client/README.md`; `claude/engine-v0-status.md` |
| How long does a match take? | **Not measured for once a term.** The one full match was played at one turn a year and the owner found it slow | decision 158. **changes** |
| Does anything leave my machine? | With a local model, the decisions and the constitution. No key for a model is ever stored by the project | `docs/specs/website.md` |
| Can I use a hosted model? | Yes: the AI a person already pays for, through a connector. **Not built on 3 December** | decisions 138, 143. **changes** |
| Is the code open? | **No, private for now** | decision 19. **changes** if the owner opens it. Expect this to be the first objection |
| How was it built? | With the help of AI systems, with tests, an exact replay and a register of every source | say it plainly (`campaign.md`, section 5) |
| Is it a benchmark? | No. It records what a model decided under one constitution in one world. One match ranks nothing | `docs/research/validity.md` |
| What happens to my data? | The constitution and every decision go into an open research record. A name only if the player says yes | decisions 68, 177 |

## What Show HN asks

- It must be something people can try, without a sign-up page in the way. (`campaign.md`, section 3)
- The title states what it is. From the facts above, for example: the name, then "your own AI governs a country by a constitution you choose".
- The first comment is the maker's: what it is, how it was built, what is not done. The "not done" list on 3 December: no public website, no shared worlds between machines, the design's match screens not in the page. **changes**
- No friends posting supporting comments.

## What must not be in any post

- That an AI governs well, badly, or differently from people.
- A result from one match told as what "AI" does. One government, one world, with its link.
- "Verified", "benchmark", "proves", "first of its kind".
- That what an AI says a decision means in practice happened in the world. It is the government's own account. (decision 159)

## The one question to end a post with

r/LocalLLaMA answers a question better than an announcement. The honest one: which local models get through 48 years without an unreadable answer? The record has the count per model.
