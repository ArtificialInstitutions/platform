# The public site

What is served at the project's web address, put together from files already in the repository and served by Cloudflare as static files (a Worker with static assets: free, no server of ours). Cloudflare builds it from this folder on every push to `main`, so a merged pull request is live a minute later.

| File | What it does |
| --- | --- |
| `build.mjs` | Copies what goes public into `dist/` (Node only, nothing to install). Run `node build.mjs`, then serve `dist/` to look at it |
| `wrangler.jsonc` | Tells Cloudflare to build, then serve `dist/` as the Worker `platform`. A twin at the top of the repository does the same from there |
| `home/` | The front page (decision 2026-12-11-lean-homepage), the Background page `home/about/`, the privacy page `home/privacy/`, the 404 page, their pictures in `home/img/` and the shared look in `home/site.css` (decision 2026-12-11-warning-yellow) |
| `bunker.html`, `bunker.css` | "Buy me a bunker": the drawing and its link, written once and put by `build.mjs` wherever a page says `<!--bunker-->`, or `<!--bunker:compact-->` for the smaller one over a playing match. `bunker.css` is its style, loaded by `site.css` and on its own by `/play/` and `/board/` |

What is in it today (decision 2026-12-12-site-structure): four links at the top of every page, Play, Watch, Research, Background, and the bunker beside them.

- `/` the homepage (decision 2026-12-11-lean-homepage): one screen. The map, the headline, one line, three doctrine cards with the one rule being written (the player's part), "Play in your browser", "Watch a match", "Buy me a bunker" at the top, and three small links at the foot. Anything longer is one click deeper.
- `/about/` "Background", the second layer: the 2024 study, a match in three steps, bring your AI, and a pointer to `/research/`. Its pictures are frames of the real screens, in `home/img/`.
- `/research/` "The open record": the counts, the download and, folded, what is kept, the two groups (shared tables and browser matches), Classic as the 2024 study's rules, the limits and how to cite. The counts and the download come from the dataset on Hugging Face (decision 2026-12-12-open-data-on-hugging-face), whose address is in `launch/open-data.json`; `build.mjs` puts it where a page says `{{hf_dataset}}`. Until the dataset answers with at least one match, the counts, the line under them and the button stay hidden.
- `/privacy/` the privacy page, cut from `launch/public/privacy.md` to what the site does today (no accounts, no counting). Linked from the footer only (decision 190).
- `/board/swear.html` the swearing-in. Opened on its own it is a sample (a short note points to `/play/`); the seat script serves the same page for a real seat. It draws the flags with `src/map.js`, `src/crests.js` and `src/flags.js`, which the build copies too.
- `/play/` the wargame, played in the player's own browser (see below).
- `/board/` the match screen (`broadcast/wargame-board`, its committed `app.js`), playing the engine's sample match by the platform's house AIs. `/board/?record=madeup` plays the hand-made one. `build.mjs` adds the compact bunker in its corner (not to the copy in `/play/room/`, whose strip already has one).

Left out on purpose:

- The match server. It is a long-running Python server (`engine/src/world_engine/wargame/server.py`) and does not run on Cloudflare's static hosting. It needs its own small machine, after the live server's spec (#63).

## How Cloudflare is set up

Done once, by the owner, in the Cloudflare dashboard of the Artificial Institutions account:

1. Workers & Pages, Create, Import a repository, GitHub, `ArtificialInstitutions/platform`.
2. Worker name `platform` (it must match `wrangler.jsonc`; Cloudflare names it after the repository).
3. Deploy command `npx wrangler deploy`, production branch `main`. Nothing else is needed: `wrangler.jsonc` at the top of the repository runs `launch/site/build.mjs` itself and serves `launch/site/dist`. (Setting the root directory to `launch/site` also works: the `wrangler.jsonc` here does the same from this folder.)
4. The domain is set in `wrangler.jsonc` (`routes`, decision 200: homepage first, then the domain): each deploy attaches `artificialinstitutions.org` and `www.artificialinstitutions.org` to the Worker. If a deploy cannot (an old DNS record on those names, or a token without the right), add them by hand: the Worker's Settings, Domains & Routes, Add, Custom Domain.

The site also stays at https://platform.artificialinstitutions.workers.dev.

The Ko-fi link (decision 193) is filled in by `build.mjs` from `launch/support.json` wherever a page marks it with `<!--kofi-->`; with no address it is left out, the bunker with it.

**Security headers.** `build.mjs` writes `dist/_headers`, which Cloudflare applies to every page and does not serve: a content security policy that runs only this site's own scripts (inline ones by their exact hash, computed at build), no framing by other sites, no sniffing, and a strict referrer policy. A new inline `<script>` is allowed automatically at the next build; a script from another site is not, and must not be added.

Nothing on the site sets cookies or counts visitors. If analytics are ever turned on in Cloudflare, the privacy page must say so first.

## Play in the browser (decision 2026-12-11-play-in-the-browser)

`/play/` is the wargame, played alone in the player's own browser: no install, no server of ours. The player connects their AI (LM Studio, Ollama, or any other server that speaks the OpenAI chat interface on their own computer or network, such as llama.cpp, Jan, KoboldCpp, vLLM, LocalAI, MLX or text-generation-webui; or a hosted model through OpenRouter's sign-in, decision 2026-12-13-no-pasted-keys), picks the table (against the house, or their AI in every seat) and the crisis, and the match runs in the page.

| File | What it does |
| --- | --- |
| `play/index.html`, `play/play.js` | The page: the console to set up a match, then a strip (day, status, Download record, Buy me a bunker, Leave) over the screen. It plays the days and keeps every record in the browser |
| `play/engine.js` | A worker that runs our Python engine (`client/wargame_browser.py` on `engine/src/world_engine/wargame/`) in Pyodide |
| `play/ai.js` | Asks the player's AI. No key for a hosted service is typed on the site: OpenRouter is reached through its sign-in (OAuth with PKCE), and the key it gives is kept in the tab's memory only and sent only to OpenRouter. A key typed for a model server is sent only to an address on the player's own computer or network. No model list is written in it: lists come from the server or provider, and any name can be typed. A model's thinking (`<think>` and the like) is taken out of its answer and kept beside it in the record; a model that thinks until it runs out of room is asked once more with room to think (8,000 tokens instead of 700), for the rest of the match |
| `tests/ai.test.mjs` | Tests of `ai.js` against fake model servers: `node --test launch/site/tests/ai.test.mjs` |
| `play/sw.js` | A service worker that hands the match to the swearing-in and the match screen, copied into `/play/room/`: they ask for `seat.json`, `join` and `live/<match>.json` as they would ask a match server |
| `vendor/pyodide/` | Python and numpy for the browser (12 MB, see its README for sources and licences), served at `/play/pyodide/` |

`build.mjs` also writes `/play/engine.json`, the engine's Python files in one file, from the repository at build time: the page always plays the engine on `main`.

**Shared table** (decision 2026-12-12-match-server-rented, `docs/specs/match-server.md`): when `https://tables.artificialinstitutions.org/health` answers, `/play/` also offers "Shared table": the project's server computes the match, the page asks the player's AI and posts only its raw answer, and the board follows the server's record. Quick tables (`/quick`), private tables with an invite link (`/play/?table=<match>`), and `?server=<url>` to point at another table server for tests. `build.mjs` writes `/tables/server.json` and `/tables/update.py`, from which the rented server updates itself (`engine/deploy/tables/`).

What the player's browser needs: a service worker and storage (a private window may turn them off). To reach LM Studio or Ollama, the browser must let a website talk to the player's own computer: Chrome, Edge, Firefox and Brave do (Chrome and Edge ask once); Safari does not (WebKit bug 171934), so Safari players use OpenRouter. LM Studio needs its "Enable CORS" setting; Ollama needs `OLLAMA_ORIGINS` set to the site's address. The page says both.

The download version (`client/home.py`, `Play at home.command`, decision 2026-12-11-play-at-home) stays in the repository for the project's own test runs; the site no longer offers it.
