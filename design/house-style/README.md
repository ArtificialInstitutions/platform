# House style

The house style is used for everything: the game, the site, reports, marketing. The owner chose direction 5, "Seal", on 29 November 2026 (decision 44).

## Direction 5, Seal

| Part | What it is |
| --- | --- |
| Grounds | Ink black `#0C0B09` and sand `#E6D3A8` |
| Accents | Acid yellow `#F5E61B`, spice orange `#E4631B`, phosphor green `#29F08A`, and a rare signal red `#FF2B4E` |
| Quiet text | `#A89A78` on ink |
| Mark | A hexagonal seal cut like a stencil, holding an A and an I drawn as a roof and a pillar (`logo.svg`) |
| A governing AI's seal | The same hexagon with a country code, a serial number and a year (`seal.svg`). The texts in the file are placeholders |
| Titles | Saira Condensed, 700 and 800, upper case |
| Mark and serial numbers | Saira Stencil One (Stardos Stencil as a stand-in) |
| Text | IBM Plex Sans |
| Numbers from the engine | IBM Plex Mono |
| Shapes | Solid blocks with one slanted corner cut; hazard stripes for warnings |

What it takes from each of the owner's references: green monospace numbers for engine data (The Matrix); sand, spice orange and contour lines (Dune); acid yellow blocks, slanted cuts and hazard stripes (Cyberpunk 2077); the stencilled serial number and the numbered prototype (the album Numero 47 by Artificial Kid). The album's artwork was not seen, only read about. Nothing is copied from any of them.

The design system that grew out of this choice is in `design/system/`: its `tokens.json` now holds every colour and typeface. The first, short `tokens.css` that was here is gone.

## A warning from the owner

On 30 November the owner found that the hall "looks a little bit too much" like the monitoring dashboards made with AI in 2026: a globe in the dark with glowing lines and monospace labels. Ink black with acid yellow lines on a dark 3D scene gives exactly that. So in scenes, sand and daylight carry the picture, and ink and acid are accents (decisions 48 and 49). On flat pages (reports, the site) the style is used as drawn.

## The five directions

`directions/` holds the five boards the owner chose from, as they were drawn on a Claude design canvas: 1 Signal (`Main.dc.html`), 2 Desert, 3 Branches, 4 Prism, 5 Seal. They are that canvas's source format and need its runtime (`support.js`, not stored here) to open, so read them as a record. `canvas.json` is the canvas's index.

The canvas itself is a private artifact of the owner: https://claude.ai/artifact/6tQAN7oFMizJTn7Er9NTvh

Never checked on screen by the design session: the boards were written and published without being rendered.

## Not done

- `logo.svg` here is the first drawing of a mark and is not the logo. The logo is the Janus emblem in `design/emblem/` (decision 90).
- This folder shows the look before the emblem: black, sand and acid yellow. The design system has moved on from it (`design/system/README.md`, "What the emblem changed").

## Sources and licences

Everything in this folder was drawn for the project. No file here comes from outside.

The typefaces are not stored in the repository. Pages load them from Google Fonts. All are published under the SIL Open Font License 1.1 (checked on the `@fontsource` packages of each on 30 November 2026):

| Typeface | Licence |
| --- | --- |
| Saira Condensed | OFL-1.1 |
| Saira Stencil One | OFL-1.1 |
| Stardos Stencil | OFL-1.1 |
| IBM Plex Sans | OFL-1.1 |
| IBM Plex Mono | OFL-1.1 |

If the font files are ever stored here, they must come with their licence texts.
