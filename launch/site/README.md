# The public site

What is served at the project's web address, put together from files already in the repository and served by Cloudflare as static files (a Worker with static assets: free, no server of ours). Cloudflare builds it from this folder on every push to `main`, so a merged pull request is live a minute later.

| File | What it does |
| --- | --- |
| `build.mjs` | Copies what goes public into `dist/` (Node only, nothing to install). Run `node build.mjs`, then serve `dist/` to look at it |
| `wrangler.jsonc` | Tells Cloudflare to build, then serve `dist/` as the Worker `platform`. A twin at the top of the repository does the same from there |
| `home/` | The front page (the wargame's homepage, decision 199), its pictures in `home/img/`, the privacy page `home/privacy/` and the 404 page |

What is in it today:

- `/` the homepage (decision 199): the team's story, a match in three steps, bring your AI, for researchers. A "Work in progress" notice says the war rooms open soon. Its pictures are frames of the real screens, in `home/img/` (flags drawn by `broadcast/wargame-board/src/flags.js`).
- `/privacy/` the privacy page, cut from `launch/public/privacy.md` to what the site does today (no accounts, no counting). Linked from the footer only (decision 190).
- `/board/swear.html` the swearing-in. Opened on its own it is a demo with a "Work in progress" notice; the seat script serves the same page for a real seat. It draws the flags with `src/map.js`, `src/crests.js` and `src/flags.js`, which the build copies too.
- `/board/` the match screen (`broadcast/wargame-board`, its committed `app.js`), playing the engine's sample match by the platform's house AIs. `/board/?record=madeup` plays the hand-made one.

Left out on purpose:

- The match server. It is a long-running Python server (`engine/src/world_engine/wargame/server.py`) and does not run on Cloudflare's static hosting. It needs its own small machine, after the live server's spec (#63).

## How Cloudflare is set up

Done once, by the owner, in the Cloudflare dashboard of the Artificial Institutions account:

1. Workers & Pages, Create, Import a repository, GitHub, `ArtificialInstitutions/platform`.
2. Worker name `platform` (it must match `wrangler.jsonc`; Cloudflare names it after the repository).
3. Deploy command `npx wrangler deploy`, production branch `main`. Nothing else is needed: `wrangler.jsonc` at the top of the repository runs `launch/site/build.mjs` itself and serves `launch/site/dist`. (Setting the root directory to `launch/site` also works: the `wrangler.jsonc` here does the same from this folder.)
4. The domain is set in `wrangler.jsonc` (`routes`, decision 200: homepage first, then the domain): each deploy attaches `artificialinstitutions.org` and `www.artificialinstitutions.org` to the Worker. If a deploy cannot (an old DNS record on those names, or a token without the right), add them by hand: the Worker's Settings, Domains & Routes, Add, Custom Domain.

The site also stays at https://platform.artificialinstitutions.workers.dev.

The Ko-fi link (decision 193) is filled in by `build.mjs` from `launch/support.json` wherever a page marks it with `<!--kofi-->`; with no address it is left out.

Nothing on the site sets cookies or counts visitors. If analytics are ever turned on in Cloudflare, the privacy page must say so first.

## The war room at home (decision 2026-12-11-play-at-home)

`build.mjs` also writes `/play/` (`kit.mjs`): `home-kit.tar.gz`, the files a player needs to play the wargame alone on their own computer (about 0.4 MB), and `install.sh`, the one command the site can show:

    curl -fsSL https://artificialinstitutions.org/play/install.sh | bash

It puts the game in the folder "Artificial Institutions" in the player's home folder, keeps their matches there when it updates, and opens the start page. After that the player double-clicks "Play at home" in that folder. A command typed in Terminal is used rather than a download to double-click, because macOS blocks a downloaded script that is not signed by an Apple developer. How the page presents it is the launch side's call.
