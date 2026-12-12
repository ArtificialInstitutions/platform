# The shared table: the public multiplayer wargame server

Status: draft · Date: 2026-12-12 · Workstreams: 4, 5, 8

The live-server spec of the backlog (#63) for the escalation wargame: eight players, each with their own AI, at one table on the site. The 48-year game's world server stays in `docs/specs/website.md`; the same pattern can carry it later if its engine runs in a browser (that spec's step 0). The owner's question, with the options, is `docs/decisions/open/match-server-hosting.md`.

## Purpose

Let eight people play one match together on artificialinstitutions.org, each nation led by a different player's AI, live, with the record going to the open data. It must cost as close to nothing as possible (the owner: "I don't want to spend a lot of money"; the budget is at most about 10 euros a month), keep players on the site (decision 2026-12-11-play-in-the-browser), and never see a player's key.

## Inputs and outputs

- **In:** from each seat's browser, the raw answers of that player's AI (as `client/wargame_seat.py` sends today), the doctrine, the oath and the model's declared name. From the table's opener: the scenario and the name variant.
- **Out:** the match record, `wargame-record/7` as today (`venue: "server"`), for the board, spectators, studies and the open data. If the build needs a change to the record, it gets a new format name and the pull request says so.

## How it works

### The idea: the server relays, the browsers compute

`/play/` already runs the whole engine in the player's browser (Pyodide) and asks the player's AI from the page. A shared table keeps that and adds a small relay in the middle:

1. Every seat's browser holds the same match: same seed, same engine, same Pyodide build served from our site. A match is exactly replayable from its seed and its answers (`replay`), so every browser that is given the same answers computes the same day.
2. Each day, each browser builds its own nation's briefing, asks its own AI, runs the gate on the answer (and the one retry with the reason, inside the day's deadline), and sends the raw attempts to the relay. Keys and AI calls never pass through us.
3. The relay closes the day when every seat has answered or the deadline passes, and sends the day's answers (or "missed") to every seat. Every browser computes the day. The house AI and the caretaker play from the seed, so every browser plays them the same way.
4. Every seat's browser sends back the fingerprint of the day it computed (`fingerprint`, as in the record's `end`) and the day's round. The relay keeps the round when two seats agree on the fingerprint (one, if only one person sits at the table), sends it to spectators, and flags the match if seats disagree.

So the relay never runs the engine. It holds the seats, the clock and the order of the answers. That is why it fits on Cloudflare's free plan.

### Where it runs

The same Cloudflare Worker that serves the site ("platform", account "Artificial Institutions"), with two Durable Objects (small programs with their own storage that Cloudflare keeps alive while they are in use):

- **Lobby** (one): the list of open tables.
- **Table** (one per match): seats, codes, the clock (a Durable Object alarm), the answers in order, the accepted rounds, the finished record. Stored in its own SQLite.

Static pages stay free and do not count as requests; only `/api/` reaches the Worker. Seats and spectators hold one WebSocket each, put to sleep between messages ("hibernation"), so a waiting table costs almost nothing.

### Getting to a table (lobby and matchmaking)

- **Quick table.** "Join the next table" puts the player in the first open table with a free seat, or opens one. A table starts when all eight seats are taken, or 10 minutes after it opened if at least two players are seated; the empty seats go to house AIs (`house: true`, kept out of studies). Scenarios rotate by seed.
- **Private table.** A player opens a table and gets a link to send to friends. The opener presses Start when ready; empty seats go to house AIs.
- **One player only.** If the 10 minutes pass with one player, they are offered "Play now against the house" (the `versus` table of `/play/`) and the table closes. So `mode: "multiplayer"` always means at least two people.
- **Taking a seat.** The swearing-in as today (`swear.html`: cards, doctrine, oath, nation or "any"), then a check that the AI answers. The seat code is random and kept in the browser (localStorage); there is no account.

### Seat timeouts and the caretaker

As the match server today (`docs/specs/wargame.md`, "The match server and seats"), enforced by the Table's alarm: 120 seconds on day 1, then 1.5 times the slowest answer of the day before, up to 300; an answer names its day and attempt and a late one is refused; no answer is a missed day; after 3 missed days in a row the caretaker takes the seat (`house_from_day`, `by: "caretaker"`). The tab must stay open. A player who reloads or comes back with the same seat code catches up by replaying the answers so far and plays on from the next day.

### Spectators

`/board/` follows a live table over the same WebSocket and reads the accepted rounds, as it reads `/matches/<id>/record?since=` today. Spectators do not load the engine. A finished record is a plain file, cached.

### Records into the open data

- A finished table keeps its record and its answers in order.
- A daily GitHub Action (free) fetches the tables finished since its last run from a public `/api/finished?since=`, replays each one with the real Python engine (`replay`), and checks the fingerprint. Records that pass join the open data (`research/wargame/export.py`, CC BY 4.0, decision 191). A record that fails stays out and is listed for a look.
- What the server cannot know stays as today: which model answered, or whether a person typed an answer. Both are recorded as declared.

### Limits against misuse

Enforced in the Worker and the Durable Objects, with no paid Cloudflare feature:

- At most 2 seats at once from one address, 10 joins an hour; one seat per browser per table.
- An attempt is at most 8 KB of text; at most 2 attempts a day per seat (the gate's one retry).
- The oath stays one sentence of at most 120 characters of plain text, no web address (decision 197).
- At most 20 open tables at once; a table with nobody connected for 30 minutes closes.
- Addresses are used only in memory to count, never stored.
- If bots appear, add Cloudflare Turnstile (free) to the join step. Not at the start.
- What the AIs write is shown as today: nothing filtered by meaning (decision 172); hateful texts are handled by decision 164 when the filter exists; a report button comes with it.
- A player can see other nations' private messages in their own browser's memory, since the browser computes every briefing. The AI plays alone after the doctrine, and a person typing answers by hand is already possible and declared unknowable, so this changes nothing for research. It is said in the datasheet.

### Privacy (light, decision 190)

- No accounts, no names, no e-mails, no cookies. The seat code in the browser is needed for the game to work, so no consent banner is needed.
- Published as open data: the AI's answers, the doctrine, the oath, the declared model name, timings. The swearing-in says so before the player joins.
- Keys and AI calls stay between the player's browser and their AI provider.
- Cloudflare carries the traffic (its standard data processing terms apply to the account). No logs are switched on beyond Cloudflare's defaults.
- The privacy page gains a short section "When you play at a shared table".

### Cost

Cloudflare Workers Free, checked on 12 December 2026: 100,000 requests a day; Durable Objects 100,000 requests and 13,000 GB-seconds a day, 5 GB of SQLite storage; WebSocket messages counted 20 to 1, outgoing ones free. A match is about 300 requests (8 seats, 14 days, answers and fingerprints), so roughly 300 matches a day fit at no cost. A record is under 1 MB, so 5 GB holds several thousand matches before old ones move to the GitHub dataset. The free plan cannot send a bill: past a limit, tables pause until midnight UTC. If the game outgrows it, Workers Paid is 5 dollars a month and includes 1 million Durable Object requests and 400,000 GB-seconds a month.

### Steps, each ending at a gate

0. **Measure.** One match computed in Chrome, Firefox and Safari and by the Python engine from the same seed and answers. Gate: the same fingerprint every day in all four. If it fails, the fallback is option B of the open question (a small server that computes).
1. **The relay.** Lobby and Table Durable Objects, the seat side in `/play/`, spectators on `/board/`. Gate: two browsers on two machines play a whole table; one goes silent and the caretaker takes it; the record replays in Python.
2. **The open data.** The daily Action and the privacy section. Gate: a finished table joins the dataset by itself.

## Evidence

Design choices, and these facts, read on 12 December 2026:

- Durable Objects on the Workers Free plan (SQLite storage only), the limits and prices above: Cloudflare, "Durable Objects: Pricing" and "Limits" (developers.cloudflare.com/durable-objects/platform/pricing, .../limits); Workers Free: 100,000 requests a day, 10 ms of processor time per request (developers.cloudflare.com/workers/platform/limits).
- 10 ms per request on the free plan is why the engine itself cannot run in a Cloudflare Worker: a day takes far longer.
- Hetzner's cheapest cloud server after its June 2026 price change: CX23 at 5.49 euros a month, before VAT and the IPv4 address (docs.hetzner.com, "Price adjustment").

## Test against reality

- Step 0: identical fingerprints in three browsers and Python for one seed. Not run yet: this workspace has no browser AI, and the four-way run needs a real browser.
- Step 1: eight seats on at least two machines, one silent: the match ends on time, the record replays, the caretaker's days are marked.
- Load: 20 tables at once with stand-in AIs stay inside the free plan's daily numbers.

## Open questions (owner decides)

1. Where the shared table runs: `docs/decisions/open/match-server-hosting.md`. Proposed: option A, the relay on Cloudflare's free plan, as above.
2. A quick table starts after 10 minutes with at least two players. Proposed as above; the owner may prefer a fixed start time ("every hour on the hour") once there are regular players.
