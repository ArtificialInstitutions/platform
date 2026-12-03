# Pictures for posts: the front page and three teasers

Made on 3 December 2026 for the launch session's ask (backlog, #147): (a) the front page of the Acta Diurna as a picture, square and upright, filled from a match record; (d) three teaser front pages with only the emblem and one line. The texts are from `launch/public/kit.md`. Not public material until the launch session and the owner say so.

## What is here

`out/`, twelve pictures, each 1080 by 1080 (square) and 1080 by 1350 (upright):

| File | What |
| --- | --- |
| `front-page-*` | Edition 4 of the demonstration match of `demo_relations.py 3`: a war. Upright, it also carries the first government report, without the government's words: the edition for a public page |
| `front-page-with-the-governments-words-*` | The same with one quotation (`quotes=1`): for the player's own page only |
| `front-page-nuclear-*` | Edition 9: a nuclear strike (shown everywhere, decision 175) |
| `teaser-1-*`, `teaser-2-*`, `teaser-3-*` | The three teasers: the masthead, a game date, an empty page in three columns, the emblem, the line |

Every front page from a record ends with "In the game. One world, one run.", as the kit asks under every result.

The front pages use the paper's own words (`match-7`); the rewriting rules of the first version are gone.

## How to make them again

`python3 render.py` (needs Playwright and a Chrome). `kit.html?edition=N` draws edition N+1 of the record in `data.js`; `kit.html?tease=1` to `3` draws a teaser. The size of the window is the size of the picture.

## Not done

- (b) the verdict card and (c) the seal with a government's number. The card needs its three facts and the wording under which a country may be said to end above or below its usual course; the launch session has asked the research session for that wording. The seal waits, as the research session asked, until the engine's name covers its numbers.
- The record is a demonstration match with scripted governments. No picture here shows what a real AI did.
- No person has judged them at phone size in a feed.

## Sources

Fonts in `fonts/`: Saira Condensed, IBM Plex Sans, IBM Plex Serif, from the Fontsource packages, all under the SIL Open Font Licence 1.1. The emblem is `design/emblem/svg/head-slate.svg`.
