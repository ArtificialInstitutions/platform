# The website: getting in and connecting your own AI

Status: draft, for the owner; second version of 2 December 2026, after his answers (decisions 143 and 144) · Workstream: 4

Builds on decisions 39 (the platform hosts the world, the player's AI decides), 63 (a live server), 126 (a board of countries, then day one), 128 (alone and in a pool, up to every country), 133 (everything through a website), 138 (people without a local AI use the hosted AI they already pay for) and 143 (neither way asks manual work of the player). What exists today is the game on one machine (`docs/specs/first-test.md`); its page is written so that the same screens can be served from a website.

## Purpose

One address where a person takes a country, connects their own AI, plays alone or in a world with others, watches their AI think, and finds every match again. The hard part is the second step. The world runs somewhere on the internet; the AI runs on the player's own machine. Something has to carry each briefing to the model and each answer back, and for most people it has to work without installing anything or opening a command window.

## Inputs and outputs

- **In:** a player's constitution; their model, wherever it runs; for a shared world, a seat and a time.
- **Out:** the same records as today (`match-2`, `decision-1`), one permanent page per match (decision 69), and the screens the player watches.
- **Never in:** a key or password for somebody's model. Whatever reaches a model is sent from the player's side.

## How it works

### Four parts

1. **The pages.** The board of countries, the constitution, the game screen with the monitor, the archive. Plain files; they can be served from anywhere.
2. **The connector.** Whatever sits between the world and the player's model: it takes the briefing, asks the model, sends the turn. Today it is `client/govern.py` inside the app on the player's machine.
3. **The world server.** Runs the worlds that several players share, keeps seats and deadlines, publishes the records.
4. **The world of a match alone.** A match alone needs no other player, so it can be computed wherever is cheapest.

### Connecting an AI: a local model, or the AI a person already pays for

The owner's direction (decision 143): both, and neither way may ask manual work of the player. Pasting questions and answers by hand is therefore not offered.

| | What the player does, once | Where it works | Weak point |
| --- | --- | --- | --- |
| **A. The page talks to a local model itself** | Opens the website. Turns on one setting in LM Studio ("Enable CORS") or sets one value for Ollama (`OLLAMA_ORIGINS`). Clicks "Allow" when the browser asks | Chrome and Edge (they ask for permission since version 142). Firefox: to be checked. Not Safari, which refuses any call from a web page to a program on the same machine | The tab must stay open while the match runs |
| **B. A small app on the machine** | Downloads and starts it (today: `Play.command`, which needs Python) | Every browser, every system | An install. It needs a packaged version before strangers can use it |
| **C. A connector in the chat app they pay for** | Adds one address in the app's settings ("add a custom connector"), then tells their AI to govern. The AI fetches each briefing and sends each turn itself, on the subscription they already have | Claude: every plan, documented by its maker. ChatGPT: in its "developer mode", documented by its maker; what personal plans may do there is to be checked. Grok and Gemini: reported by others, not documented by their makers for personal accounts | It needs the world server: the connector is a part of it. Whether a chat AI plays twelve turns without the person saying "go on" has to be measured. The app's own instructions and memory shape the answers |
| **D. A developer key** | Pastes a key from the provider into the page. It stays in the browser and is never sent to us | Every provider that sells one | A key is bought apart from a chat subscription and paid by use: a match is about 70,000 tokens read and 10,000 written |

A subscription to a chat app is not a key that a program can use: the two are sold apart. So for "the AI they already pay for" the connector (C) is the only way that uses what they pay for, and the key (D) is the way that always works.

Proposed: **A first, with B as the fallback the page offers when A fails. For paid AIs, C first, for Claude and ChatGPT; D beside it for everyone else.**

Whatever the way, the record says which one it was. An answer that came through a chat app was shaped by that app's own instructions and memory as well as by the constitution, and a study must be able to tell.

**To try C before any server exists:** the Claude desktop app can also use a connector that runs on the player's own machine. A small one beside today's local app would let the owner's own Claude govern a match on his Mac. It tests the idea (does the AI keep going by itself; how long does a turn take) and costs nothing.

### The connect step, as the player meets it

1. The page looks for a model server at the usual addresses on the player's machine.
2. Found and open: it lists the models. The player picks one.
3. Found but closed: the page names the one setting to change for that program, and a button to look again.
4. Nothing found: plain choices. Use the AI you already pay for (ways C and D); install LM Studio or Ollama (with links); use the small app.
5. A test question as long as a real briefing, with the monitor on. The page says how long a turn will take and whether the model read the whole question.
6. The choice is remembered in the browser.

The first two steps exist today as a test page: `client/connect/index.html`, served by the local app at `/connect`. It reports what it found in words that can be copied.

### Where a match alone runs

- **(i) In the player's own browser.** The engine needs only Python, NumPy, SciPy and 2 MB of data, and all of these can run inside a browser tab. The website would then be plain files: no server, no account, no cost per player, and nothing of a match alone ever leaves the machine unless the player publishes it. To be measured first: how fast it is, and whether a match computed in a browser gives exactly the record a server gives.
- **(ii) On the server.** A match alone takes about 6 seconds of one processor (measured on 2 December), so it is cheap. But then a server, and protection against misuse, are needed from the first day.

Proposed: measure (i); if it holds, a match alone and day one run in the browser.

### A world with others

- A world has a seed, a list of seats and an opening time. A seat is a country; seats nobody takes keep their usual course.
- The server asks every seat at the same moment, so a world with 195 seats takes no longer than one with eight.
- A turn has a deadline. Proposed: three minutes. A late or unreadable answer changes nothing, as today. A convention is a fixed pause of five minutes in which constitutions may be revised. With turns every four years that is twelve turns and three conventions: about an hour, a match in an evening (decision 63).
- "The world of the week": one seed everybody may play alone. Results are comparable because the world is the same.
- The small-table rule (decision 129) applies as it is.

### Accounts

None to look around, play day one or play alone. An account only to take a seat in a shared world or to publish under a name. Proposed: sign in with a link sent by e-mail, so no passwords are kept. Kept per account: the address, a display name, the texts and the records. Published texts pass the filter first (decisions 115 and 125). The privacy check of decision 68 comes before anything is public.

### What the server cannot know

Which model answered, or whether a person typed the turn by hand. Both are recorded as declared, as today. The record says which way of connecting was used and how long each answer took, so that a study can leave out what it does not trust.

### Misuse

A limit on the size of a turn and of a text; a limit on requests per account and address; the server's interface answers only the website's own pages; no key for a model is ever stored by us.

### Cost

The pages can be hosted for nothing. The world server is the 17 to 36 euros a month of decision 106. If matches alone run in the browser, the cost does not grow with the number of people playing alone.

### Steps, each ending at a gate

0. **Measure.** The engine in a browser tab (speed, same record). Way A from a real web address on the owner's Mac, in Chrome, Safari and Firefox, with the connection check on a free host (decision 144). Way C with a connector on the owner's own machine and his Claude app.
1. **The page as its own connector.** Day one and a match alone from a web address, no app. Gate: the owner plays from a web address with LM Studio and no command window.
2. **The world server.** Seats, deadlines, records, a page per match. Gate: two machines in one world.
3. **Accounts, the filter, the public archive.** Then opening, when the launch session's gates are met.

## Evidence

Design choices, and three facts about browsers:

- Chrome asks the user before a public page may reach the local network or the same machine, from version 142; only pages served over https may ask. Source: Chrome for Developers, "New permission prompt for Local Network Access".
- Safari treats a call from an https page to `http://localhost` as mixed content and blocks it. Source: WebKit bug 171934, open since 2017.
- Ollama accepts calls from pages on the same machine by default and needs `OLLAMA_ORIGINS` for any other page; LM Studio has a server setting "Enable CORS". Sources: Ollama's FAQ; LM Studio's server settings.
- Claude lets a user add a connector by its address on every plan (one on the free plan); the server must be reachable from the internet over https. Source: Anthropic's help page "Get started with custom connectors using remote MCP", read on 2 December 2026. For ChatGPT, Grok and Gemini the same is reported on pages that are not their makers' (OpenAI's own help page could not be opened); to be checked before anything is promised.

None of this has been tested by us yet. Step 0 does that.

## Test against reality

- Step 0: the connection check from an https address in three browsers on the owner's Mac, with LM Studio and with Ollama. Pass: Chrome reaches the model after at most one setting and one click.
- Step 0: one match alone computed in a browser tab and on a server from the same seed and decisions. Pass: the same record, and no more than about a minute of computing for the whole match.
- Step 1: a person who has LM Studio but has never seen the project gets from the address to a first decision without help. Timed.
- Step 2: a world with eight seats on eight connections, one of which goes silent. Pass: the match ends on time and the record replays.

Not measured here: the engine in a browser. The workspace this was written in could not fetch the browser builds of NumPy and SciPy.

## Open questions (owner decides)

1. **How people connect an AI.** Answered in direction by decision 143: a local model and the AI people pay for, with no manual work. Proposed within it: A with B as fallback; for paid AIs the connector first (Claude, ChatGPT), a developer key beside it.
2. **Where a match alone runs.** Proposed: in the browser, if step 0 shows the same record.
3. **Accounts.** Proposed: none to play alone; a link by e-mail for shared worlds and for publishing.
4. **The pace of a shared world.** Proposed: three minutes a turn, about an hour a match. It depends on the open question of how often an AI decides.
5. **A test address.** Answered by decision 144: a free host for now, a domain later. The steps are in `client/connect/README.md`.
