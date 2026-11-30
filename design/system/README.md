# The design system

One style in two volumes, for everything the project makes: the game, the site, reports, the newspaper, social posts, a pitch. It grows out of house style 5, "Seal" (decision 44), and follows the owner's choices of 30 November 2026 (decisions 54 to 57).

The same system lives in Claude as a design system the owner and every Claude session can build from: https://claude.ai/artifact/WYKnTVRQyFoVMX9M6HKGAp (private to the owner). `tokens.json` is the one source of every value in both places.

## Start here

1. Read `brand-book/00-rules.md`: ten rules, then colour, type, shape and voice in short.
2. Open `preview.html` in a browser to see every component in both themes.
3. In a page, load `tokens.css` and then `components.css`, set `data-theme="sand"` or `data-theme="ink"` on `<html>`, and use the `ai-` classes.

```html
<html lang="en" data-theme="sand">
<link rel="stylesheet" href="design/system/tokens.css">
<link rel="stylesheet" href="design/system/components.css">
<button class="ai-button">Watch the world</button>
```

To show a block of the other volume inside a page, wrap it in an element with the other `data-theme`.

## Where it stands

- **The mark is not chosen.** Five candidates are in `marks/` (`candidates.png` shows them side by side). The Lockup uses candidate A as a working mark. The question is in the "Open" list of the decision log.
- **Not seen in the browser of a phone or a laptop by a person yet.** Every component was checked as a still frame in a headless browser, in both themes. Contrast was measured for every text pair (`tools/check_contrast.py`).
- **The components are styles and markup, not code.** There is no script. A screen built with a framework would wrap them.
- **All figures, match numbers and events in the previews are made-up examples.**
- **The `scene-…` colours are starting values.** The world studies fix them.
- Not yet covered: charts as components, the world's figures as models, sound files, slide templates as files.

## Files

| Where | What |
| --- | --- |
| `tokens.json` | Every colour (in both themes), type style, space, cut, line, size. The source |
| `tokens.css` | The same as CSS variables, type classes and font faces. Written by `tools/compile_css.py`; do not edit by hand |
| `components.css` | The styles of the components. Every class starts with `ai-` |
| `components/<Name>/` | For each of the 20 components: `README.md` (when to use it, what to provide) and `preview.html` (its markup; line 1 is a marker the Claude page reads). `Cover` and `MarkCandidates` are show pieces, not components |
| `preview.html` | One page with every component, and a switch between the two themes |
| `brand-book/` | The rules (`00-rules.md`) and fourteen chapters: the idea, the two volumes, the mark and the seal, colour, type, space and shape, icons and figures, motion and sound, the world model, the screens of the game, voice, numbers and honesty, templates, accessibility |
| `marks/` | The five candidates for the mark, each in ink, sand and acid |
| `icons/` | Fourteen interface icons, in ink |
| `fonts/`, `licences/` | The typefaces and their licence texts |
| `tools/` | `compile_css.py` (tokens to CSS), `check_contrast.py` (measures every text pair), `marks.py` (the drawings of the marks and of the seal) |

The brand book is the same text as in Claude. Where it names an asset group, read the folder here: "Icons" is `icons/`, "Logos" and "Mark candidates" are `marks/`, "Licences" is `licences/`; `components/bundle.css` is `components.css`.

## Changing it

- Change a value in `tokens.json`, then run `python3 design/system/tools/compile_css.py` and `python3 design/system/tools/check_contrast.py`.
- The Claude design system and this folder must say the same. Whoever changes one changes the other in the same piece of work.

## Sources and licences

The colours, the rules, the components, the marks and the icons were made for the project.

Brought in from outside:

| Files | Source | Licence |
| --- | --- | --- |
| `fonts/saira-condensed-latin-*.woff2` | Saira Condensed, by Omnibus-Type. Latin subset from the npm package `@fontsource/saira-condensed` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-saira-condensed.txt`) |
| `fonts/saira-stencil-one-latin-400-normal.woff2` | Saira Stencil One, by Omnibus-Type. From `@fontsource/saira-stencil-one` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-saira-stencil-one.txt`) |
| `fonts/ibm-plex-sans-latin-*.woff2` | IBM Plex Sans, by IBM. From `@fontsource/ibm-plex-sans` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-ibm-plex-sans.txt`) |
| `fonts/ibm-plex-serif-latin-*.woff2` | IBM Plex Serif, by IBM. From `@fontsource/ibm-plex-serif` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-ibm-plex-serif.txt`) |
| `fonts/ibm-plex-mono-latin-*.woff2` | IBM Plex Mono, by IBM. From `@fontsource/ibm-plex-mono` 5.3.0 | SIL Open Font License 1.1 (`licences/OFL-ibm-plex-mono.txt`) |

The licence allows use, embedding and redistribution with the licence text, and reserves the font names.
