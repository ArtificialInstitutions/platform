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
4. The domain is set in `wrangler.jsonc` (`routes`, decision of the owner, 11 December: homepage first, then the domain): each deploy attaches `artificialinstitutions.org` and `www.artificialinstitutions.org` to the Worker. If a deploy cannot (an old DNS record on those names, or a token without the right), add them by hand: the Worker's Settings, Domains & Routes, Add, Custom Domain.

The site also stays at https://platform.artificialinstitutions.workers.dev.

Nothing on the site sets cookies or counts visitors. If analytics are ever turned on in Cloudflare, the privacy page must say so first.
