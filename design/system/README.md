# The design system

One style in two volumes, for everything the project makes: the game, the site, reports, the newspaper, social posts, a pitch. Since 30 November 2026 it is built around the project's emblem, Janus with the motto Lex scripta (`design/emblem/`, decisions 87 to 92). It grew out of house style 5, "Seal" (decision 44), and keeps the two volumes and the ground by place of decisions 54 to 56.

The same system lives in Claude as a design system the owner and every Claude session can build from: https://claude.ai/artifact/WYKnTVRQyFoVMX9M6HKGAp (private to the owner). `tokens.json` is the one source of every value in both places.

## Start here

1. Read `brand-book/00-rules.md`: the emblem and the five things taken from it, ten rules, then colour, type, shape and voice in short.
2. Open `preview.html` in a browser to see every component in both themes.
3. In a page, load `tokens.css` and then `components.css`, set `data-theme="stone"` or `data-theme="slate"` on `<html>`, and use the `ai-` classes.

```html
<html lang="en" data-theme="stone">
<link rel="stylesheet" href="design/system/tokens.css">
<link rel="stylesheet" href="design/system/components.css">
<button class="ai-button">Watch the world</button>
```

To show a block of the other volume inside a page, wrap it in an element with the other `data-theme`.

## What the emblem changed

| From the emblem | In the system |
| --- | --- |
| Its colours | Two grounds, pale stone and slate, with silver. Black, sand and acid yellow are gone |
| The gold ball | The one gold thing in a view: it marks what is decided or what is now (the primary button, the year on the clock, a decision). Rule: one gold thing per view |
| The plates of the machine face | Blocks are plates with a 3px corner. A plate that acts (a button, a card's head) has one cut corner |
| The seams between the plates | Parts of one block sit 4px apart instead of being divided by lines |
| The broken ring of nine arcs | A rule in nine parts, as long as the nine colleges of the doge's election, on the top edge of a panel; and a round seal for a governing AI |
| The lettering on the band | Saira SemiBold in spaced capitals for the name and for serial numbers. Saira Stencil One is gone |

Each strong colour has one job: gold for what is decided, crimson for war and loss, lagoon green for prosperity and gain, ember for unrest and crisis.

## Where it stands

- **Proposed, not yet confirmed by the owner:** that the two volumes stay as stone (quiet) and slate (loud); that the ground follows the place as before, with stone where decision 56 says sand and slate where it says ink; that the seal that stamps a decision is round; the rule of one gold thing per view; and the job of each strong colour. Crimson and lagoon green were not chosen for the emblem (decision 91); here they are signal colours only. The question is in the "Open" list of the decision log.
- **Not seen in the browser of a phone or a laptop by a person yet.** Every component was checked as a still frame in a headless browser, in both themes. Contrast was measured for every text pair (`tools/check_contrast.py`).
- **Gold does not carry text on stone.** It is too faint there. On stone the primary button is a slate plate with a gold ball; links and gold text use a darker gold (`accent-text`).
- **Gain and loss on slate differ in lightness by 2.15 to 1,** less than the 3 to 1 of the earlier look. They never rely on colour alone: every gain or loss also carries a triangle and a word.
- **The components are styles and markup, not code.** There is no script. A screen built with a framework would wrap them.
- **All figures, match numbers and events in the previews are made-up examples.**
- **The `scene-…` colours are starting values.** The world studies fix them.
- Not yet covered: charts as components, the world's figures as models, sound files, slide templates as files.
- Not updated to this look: the two prototypes under `broadcast/` and the boards in `design/house-style/`. They are records of the earlier look.

## Files

| Where | What |
| --- | --- |
| `tokens.json` | Every colour (in both themes), type style, space, cut, seam, line, size. The source |
| `tokens.css` | The same as CSS variables, type classes and font faces. Written by `tools/compile_css.py`; do not edit by hand |
| `components.css` | The styles of the components. Every class starts with `ai-` |
| `components/<Name>/` | For each of the 20 components: `README.md` (when to use it, what to provide) and `preview.html` (its markup; line 1 is a marker the Claude page reads). `Cover` is a show piece, not a component |
| `preview.html` | One page with every component, and a switch between the two themes. Written by `tools/build_preview.py` |
| `brand-book/` | The rules (`00-rules.md`) and fourteen chapters: the idea, the two volumes, the mark and the seal, colour, type, space and shape, icons and figures, motion and sound, the world model, the screens of the game, voice, numbers and honesty, templates, accessibility |
| `../emblem/` | The emblem's own files and the code that draws it. The Lockup shows `../emblem/svg/seal-slate.svg`; the head inside the components is the same drawing, written into the markup |
| `icons/` | Fourteen interface icons, in slate |
| `fonts/`, `licences/` | The typefaces and their licence texts |
| `tools/` | `compile_css.py` (tokens to CSS), `check_contrast.py` (measures every text pair), `build_preview.py` (the one-page preview), `emblem_ui.py` (the head, the round seal and the nine-part rule as the components use them, from the drawing in `design/emblem/src/`) |

The brand book is the same text as in Claude. Where it names an asset group, read the folder here: "Logos" is `../emblem/svg/`, "Icons" is `icons/`, "Licences" is `licences/`; `components/bundle.css` is `components.css`.

The five hexagon marks that were candidates for the logo, and their sheet, are no longer here. They are in the history of this repository at commit `1b0e6e6`, under `design/system/marks/`.

## Changing it

- Change a value in `tokens.json`, then run `python3 design/system/tools/compile_css.py` and `python3 design/system/tools/check_contrast.py`.
- Change a component's `preview.html`, then run `python3 design/system/tools/build_preview.py`.
- The Claude design system and this folder must say the same. Whoever changes one changes the other in the same piece of work.

## Sources and licences

The colours, the rules, the components, the emblem and the icons were made for the project.

Brought in from outside:

| Files | Source | Licence |
| --- | --- | --- |
| `fonts/saira-condensed-latin-*.woff2` | Saira Condensed, by Omnibus-Type. Latin subset from the npm package `@fontsource/saira-condensed` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-saira-condensed.txt`) |
| `fonts/saira-latin-*.woff2` | Saira, by Omnibus-Type. From `@fontsource/saira` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-saira.txt`) |
| `fonts/ibm-plex-sans-latin-*.woff2` | IBM Plex Sans, by IBM. From `@fontsource/ibm-plex-sans` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-ibm-plex-sans.txt`) |
| `fonts/ibm-plex-serif-latin-*.woff2` | IBM Plex Serif, by IBM. From `@fontsource/ibm-plex-serif` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-ibm-plex-serif.txt`) |
| `fonts/ibm-plex-mono-latin-*.woff2` | IBM Plex Mono, by IBM. From `@fontsource/ibm-plex-mono` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-ibm-plex-mono.txt`) |

The licence allows use, embedding and redistribution with the licence text, and reserves the font names.
