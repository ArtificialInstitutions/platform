# The emblem

The logo of Artificial Institutions is an emblem: Janus, with the motto LEX SCRIPTA. The owner chose it on 30 November 2026 (decisions 87 to 92 in `docs/decision-log.md`).

![The emblem on slate and on stone, the head alone at several sizes, and the head beside the name](preview.png)

## What it shows

- **One head, two faces.** A human face looks back, a machine face looks ahead. The human half is drawn in curves, the machine half in plates.
- **A gold ball joins them.** It is the Venetian *ballotta*, the small ball used to vote and to draw lots. The English word "ballot" comes from it.
- **The band** carries the name and the motto. *Lex scripta* is Latin for written law. "Script" comes from the same word, so the motto also points at the text a player writes for their AI.
- **Two silver balls** sit on the band. Venice drew gold and silver balls from urns.
- **A broken ring** runs inside the band. Its nine arcs are as long as the nine colleges of the election of the doge of Venice: 30, 9, 40, 12, 25, 9, 45, 11 and 41 members.
- **Janus** is the Roman god of doors and beginnings. A legend of Genoa makes him the city's founder.

The elections of the old republics are a hint in the emblem, not its subject (decision 89). Nobody needs to know them to read it.

## Files

Everything in `svg/` is made by `src/build.py`. Change the source, not the files.

| File | What | Use it |
| --- | --- | --- |
| `seal-slate.svg` | The whole emblem, silver and gold, on its own slate disc | The main version. On any ground |
| `seal-stone.svg` | The whole emblem, slate ink and gold, on its own stone disc | Where the page is light |
| `seal-silver.svg` | Silver and gold, no disc | On a dark ground that is not slate |
| `seal-ink.svg`, `seal-white.svg` | One ink, no disc | Print in one colour, stamps, engraving |
| `head-silver.svg`, `head-slate.svg` | The head alone, with the gold ball | Avatars, app icons, beside the name |
| `head-ink.svg`, `head-white.svg` | The head alone, one ink | The same, in one colour |
| `head-small-*.svg` | A plainer head: fewer lines, a larger ball | At 32 px and under |
| `lockup-silver.svg`, `lockup-slate.svg` | The head beside the name, with the gold ball | Page headers, documents |
| `lockup-ink.svg`, `lockup-white.svg` | The head beside the name, one ink | The same, in one colour |

Files without a disc are see-through: the cut-outs show whatever is behind them.

## Rules

- The whole emblem needs at least 96 px. Under that, use the head.
- The head needs at least 40 px. Under that, use the plain head. The plain head works down to 16 px.
- Keep clear space around the emblem of at least the width of its band.
- There is exactly one gold thing in the emblem: the ball. Do not colour anything else gold.
- Do not redraw, stretch, tilt or outline it, and do not put the head inside another shape.
- The letters "AI" are not a logo of the project (decision 87).

## Colours

| Name | Value | Where |
| --- | --- | --- |
| Slate | `#0F1A22` | The ground of the main version; the ink of the light version |
| Silver | `#F7FAFB` to `#C9D2D8` to `#8794A0`, top to bottom | The emblem on slate. Flat silver is `#C9D1D6` |
| Gold | `#FFF3C4` to `#EDB73F` to `#99690F`, from the light spot outward | The ball on slate. Flat gold is `#E9B23B` |
| Stone | `#ECE8DD` | The ground of the light version |
| Gold on stone | `#A8700A` | The ball on stone |

Flat silver on slate has a contrast of 11.4 to 1, slate on stone 14.4 to 1, and the ball on stone 3.4 to 1 (it is a shape, not text).

Crimson and lagoon green were drawn and not chosen (decision 91). The design system takes its colours from this table since its rework (decision 92). It uses crimson and lagoon green too, as signal colours for loss and gain and never as colours of the emblem; that use is a proposal of the design session (`design/system/README.md`).

## Build

```
pip install fonttools brotli
python3 design/emblem/src/build.py
```

`src/janus.py` is the drawing, `src/kit.py` the tools it uses, `src/build.py` writes the files. The build gives the same files every time.

## Checked, and not checked

- Every file was rendered in a browser and looked at on slate, on stone and on crimson, large and at 16 to 96 px.
- Not checked: print, embroidery, engraving, and how the silver gradient looks on a low-quality screen.

## Sources and licences

- **The drawing** was made in this project by the design session, in code. It contains no outside artwork.
- **The lettering** is Saira SemiBold, by Omnibus-Type, under the SIL Open Font License 1.1. The file `src/fonts/saira-latin-600-normal.woff2` comes from the npm package `@fontsource/saira`, version 5.3.0; the licence is beside it in `src/fonts/OFL-saira.txt`. In the emblem files the letters are outlines, so the font is not needed to show them.
- **The history behind the hints:**
  - The ten rounds of the doge's election and the sizes of the colleges: Mowbray and Gollmann, "Electing the Doge of Venice: Analysis of a 13th Century Protocol", 2007 (<https://gwern.net/doc/cs/security/2007-mowbray.pdf>).
  - The ballotta, the gold and silver balls, and the word "ballot": Merriam-Webster, "The History of 'Ballot'" (<https://www.merriam-webster.com/wordplay/word-history-of-ballot>).
  - Janus as the founder of Genoa in the city's tradition: the record of a thesis at the University of Genoa on the iconography of Janus in Genoa (<https://unire.unige.it/handle/123456789/4340>).

`explored.png` shows the three emblems the owner chose from (Oath, Janus, Bocca) and the four colourways. The others are on the design canvas, not in the repository.
