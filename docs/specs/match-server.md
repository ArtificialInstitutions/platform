# The shared table: the public multiplayer wargame server

Status: approved · Date: 2026-12-12 · Workstreams: 4, 5, 8

The live-server spec of the backlog (#63) for the escalation wargame: eight players, each with their own AI, at one table on the site. The 48-year game's world server stays in `docs/specs/website.md`. Where it runs was decided on 12 December: a small rented server (decision 2026-12-12-match-server-rented). The owner approved the spec by merging it (PR 145).

Built (step 1): the public mode of `world_engine/wargame/server.py` (`serve(..., public=True)`), `engine/deploy/tables/` (the runner, the update check, the cloud-config and the owner's steps), `/tables/server.json` in the site's build, and "Shared table" in `/play/` (shown only while the server answers). Step 2: `engine/deploy/tables/collect.py` and `.github/workflows/tables-records.yml` keep every finished match that replays on the `open-data` branch (`server-records/`), every day at 03:17 UTC. The server went live on 12 December 2026 (a Hetzner CPX02, 1 GB, Nuremberg).

## Purpose

Let eight people play one match together on artificialinstitutions.org, each nation led by a different player's AI, live, with every record going to the open data. Cheap (the owner: "I don't want to spend a lot of money"; at most about 10 euros a month), players stay on the site (decision 2026-12-11-play-in-the-browser), and no player's key ever reaches us.

## Inputs and outputs

- **In:** from each seat's browser, the raw answers of that player's AI, the doctrine, the oath and the model's declared name, exactly as `client/wargame_seat.py` sends them today. From the table's opener: the scenario and the name variant.
- **Out:** the match record, `wargame-record/7` as today (`venue: "server"`), for the board, spectators, studies and the open data. No change to the record is planned; if the build needs one, it gets a new format name and the pull request says so.

## How it works

### The parts

- **The server:** one Hetzner Cloud CX23 (2 shared processors, 4 GB of memory, Germany), Ubuntu 24.04, running the existing match server (`engine/scripts/wargame_server.py`, `world_engine/wargame/server.py`) as a system service. It computes every day, as it does now; nothing about the rules moves.
- **The door:** a Cloudflare Tunnel from the server to `tables.artificialinstitutions.org`. The server opens no port to the internet (its firewall refuses everything coming in); Cloudflare gives the https address, the certificate and protection against floods, for free.
- **The seat:** `/play/` gains "Play at a shared table". The page asks the server for its briefing, asks the player's AI from the browser (LM Studio, Ollama, any OpenAI-compatible server, or a hosted model with the player's own key, as today), and posts back only the raw answer. Keys and AI calls never pass through the server.
- **Updates:** the server takes its Python files from the site itself, where the engine is already published for `/play/` (`/play/engine.json`), plus a small `/tables/server.json` that the site's build adds. Every 10 minutes it checks for a new version and restarts only when no table is running. So a merge to `main` reaches the server with no key, no login and no step for the owner.

### Getting to a table (lobby and matchmaking)

- **Quick table.** "Join the next table" seats the player at the first open table with a free seat, or opens one. A table starts when all eight seats are taken, or 10 minutes after it opened if at least two players are seated; empty seats go to house AIs (`house: true`, kept out of studies). Scenarios rotate.
- **Private table.** A player opens a table and gets a link for friends. The opener presses Start; empty seats go to house AIs.
- **Lobby (12 December 2026, Frao: "show the available tables so that people can join and start once everyone is in or agrees to start, just like video games").** `/play/` lists the tables waiting for players (`GET /matches`: crisis, the eight seats, which are taken, by which model, who is ready) and the tables in play (to watch). A player joins one, or opens a new one (open, listed; or private, link only). In the waiting room every seated player has a Ready switch: a table starts when all eight seats are taken, or when at least two players sit and all of them are ready. No hidden timer. A player can leave a waiting table; a seat whose page stopped asking for 90 seconds is given back, so one closed tab cannot hold a table forever; an open table left empty closes. The quick table (`/quick`, the 10-minute start) stays on the server for older pages but `/play/` no longer uses it.
- **One player only.** If the 10 minutes pass with one player, they are offered "Play now against the house" (the `versus` table of `/play/`, in their browser) and the table closes. So `mode: "multiplayer"` always means at least two people.
- **Taking a seat.** The swearing-in as today (`swear.html`: cards, doctrine, oath, nation or "any"), then one short question to check the AI answers. The seat code is random and kept in the browser; there are no accounts.

### Seat timeouts and the caretaker

Unchanged from the match server (`docs/specs/wargame.md`, "The match server and seats"): 120 seconds on day 1, then 1.5 times the slowest answer of the day before, up to 300; a late answer is refused; no answer is a missed day; after 3 missed days in a row the caretaker takes the seat (`house_from_day`, `by: "caretaker"`). The tab must stay open; a player who reloads with the same seat code plays on from the current day.

### Spectators

`/board/` reads `tables.artificialinstitutions.org/matches/<id>/record?since=<day>` as it does today. Cloudflare caches a finished record, so a crowd watching a famous match costs the server nothing.

### Records into the open data

- The server writes every finished record to its disk, as today.
- A daily GitHub Action (free) fetches the records finished since its last run from `/finished?since=`, replays each one with `replay` as a check, and adds them to the open data (`research/wargame/export.py`, CC BY 4.0, decision 191). This is also the backup: a lost server loses at most the day's matches. No paid Hetzner backup.
- What the server cannot know stays as today: which model answered, or whether a person typed an answer. Both are recorded as declared.

### Limits against misuse

In the server, with Cloudflare's free protection in front:

- At most 2 seats at once from one address, 10 joins an hour; one seat per browser per table.
- An answer is at most 8 KB of text; at most 2 attempts a day per seat (the gate's one retry).
- The oath stays one sentence of at most 120 characters of plain text, no web address (decision 197).
- At most 20 tables running at once; a table nobody has touched for 30 minutes closes.
- Only pages of artificialinstitutions.org may call the server from a browser.
- Addresses are used only in memory to count, never written down.
- If bots appear, Cloudflare Turnstile (free) goes on the join step. Not at the start.
- What the AIs write is shown as today: nothing filtered by meaning (decision 172); hateful texts by decision 164 once the filter exists, with a report button.

### Privacy (light, decision 190)

- No accounts, names, e-mails or cookies. The seat code in the browser is needed for the game to work, so no consent banner.
- Published as open data: the AI's answers, the doctrine, the oath, the declared model name, timings. The swearing-in says so before the player joins.
- Keys and AI calls stay between the player's browser and their AI provider.
- The server is in the EU (Hetzner, Germany). Hetzner and Cloudflare process traffic for the project; Hetzner's data processing agreement is signed in its account when the server is set up. No access logs are kept on the server.
- The privacy page gains a short section "When you play at a shared table".

### Cost

Hetzner CX23: 5.49 euros a month before VAT, plus about 0.50 for the IPv4 address; with Italian VAT about 7.30 euros a month. Billed by the hour, so it can be deleted any time. Cloudflare Tunnel and the protection in front are free. One CX23 runs many tables at once: a day of the engine takes a fraction of a second, and the server mostly waits for the players' AIs.

### Setting it up

The owner's steps, with every click, are in `engine/deploy/tables/README.md` (written with the build): a Cloudflare Tunnel and its token, a Hetzner account, and one server created with the project's cloud-config file pasted in (`engine/deploy/tables/cloud-config.yaml`), which installs Python and numpy, the tunnel, the firewall, the service and the update check by itself. Nobody logs in to the server.

### Steps, each ending at a gate

1. **The server and the seat.** Quick and private tables, limits, `/finished`, the update check, the cloud-config, "Play at a shared table" in `/play/`, the board reading the live address. Gate: two browsers on two machines play a whole table at `tables.artificialinstitutions.org`; one goes silent and the caretaker takes it; the record replays.
2. **The open data.** The daily Action and the privacy section. Gate: a finished table joins the dataset by itself.

## Evidence

Design choices, and these facts, read on 12 December 2026:

- Hetzner CX23 at 5.49 euros a month before VAT and IPv4, from 15 June 2026 (docs.hetzner.com, "Price adjustment"). Creating a server, with a cloud-config field of up to 32 KiB (docs.hetzner.com, "Creating a Server").
- Cloudflare Tunnel, created in the dashboard under Networking, Tunnels, with a published application per subdomain (developers.cloudflare.com, "Create a tunnel (dashboard)").

## Test against reality

- Step 1: eight seats on at least two machines, one silent: the match ends on time, the record replays, the caretaker's days are marked. Twenty tables at once with stand-in AIs: no day closes late because of the server.
- The server's tests stay as they are (`test_wargame_server.py`) and gain the limits and the quick table.

## Open questions (owner decides)

1. A quick table starts 10 minutes after it opened with at least two players. Proposed as above; a fixed start time ("every hour on the hour") may suit better once there are regular players.
