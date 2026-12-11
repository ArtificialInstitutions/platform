# The public site

What is served at the project's web address, put together from files already in the repository and served by Cloudflare as static files (a Worker with static assets: free, no server of ours). Cloudflare builds it from this folder on every push to `main`, so a merged pull request is live a minute later.

| File | What it does |
| --- | --- |
| `build.mjs` | Copies what goes public into `dist/` (Node only, nothing to install). Run `node build.mjs`, then serve `dist/` to look at it |
| `wrangler.jsonc` | Tells Cloudflare to build, then serve `dist/` as the Worker `platform`. A twin at the top of the repository does the same from there |
| `home/` | The front page and the 404 page. The front page is a holding page until the owner approves the homepage |

What is in it today:

- `/` the holding page: what the project is in two lines, "the war rooms are not open to the public yet", a link to the sample match, the public contact.
- `/board/` the match screen (`broadcast/wargame-board`, its committed `app.js`), playing the engine's sample match by the platform's house AIs. `/board/?record=madeup` plays the hand-made one.

Left out on purpose:

- The swearing-in page (`swear.html`): it only does something when the player's seat script serves it.
- The privacy page (`launch/public/privacy.md`): its own notes say every sentence must be true of the site first, and it still speaks of accounts the site does not have. It goes up, in the footer only (decision 190), once it is cut to what the site does.
- The match server. It is a long-running Python server (`engine/src/world_engine/wargame/server.py`) and does not run on Cloudflare's static hosting. It needs its own small machine, after the live server's spec (#63).

## How Cloudflare is set up

Done once, by the owner, in the Cloudflare dashboard of the Artificial Institutions account:

1. Workers & Pages, Create, Import a repository, GitHub, `ArtificialInstitutions/platform`.
2. Worker name `platform` (it must match `wrangler.jsonc`; Cloudflare names it after the repository).
3. Deploy command `npx wrangler deploy`, production branch `main`. Nothing else is needed: `wrangler.jsonc` at the top of the repository runs `launch/site/build.mjs` itself and serves `launch/site/dist`. (Setting the root directory to `launch/site` also works: the `wrangler.jsonc` here does the same from this folder.)
4. When the site may be on the domain: the Worker's Settings, Domains & Routes, add the custom domains `artificialinstitutions.org` and `www.artificialinstitutions.org`.

Until step 4 the site is only at the Worker's `workers.dev` address, which anyone with the address can open.

Nothing on the site sets cookies or counts visitors. If analytics are ever turned on in Cloudflare, the privacy page must say so first.

## The war room at home (decision 200)

`build.mjs` also writes `/play/` (`kit.mjs`): `home-kit.tar.gz`, the files a player needs to play the wargame alone on their own computer (about 0.4 MB), and `install.sh`, the one command the site can show:

    curl -fsSL https://artificialinstitutions.org/play/install.sh | bash

It puts the game in the folder "Artificial Institutions" in the player's home folder, keeps their matches there when it updates, and opens the start page. After that the player double-clicks "Play at home" in that folder. A command typed in Terminal is used rather than a download to double-click, because macOS blocks a downloaded script that is not signed by an Apple developer. How the page presents it is the launch side's call.
