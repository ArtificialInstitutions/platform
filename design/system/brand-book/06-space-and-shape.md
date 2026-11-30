# Space and shape

## Space

Everything sits on a 4px grid. Use the nine steps from `space-1` (4px) to `space-9` (96px); do not invent values between them.

| Use | Step |
| --- | --- |
| Icon and its label | `space-1` or `space-2` |
| Inside a tag or small control | `space-3` |
| Inside a field; between form rows | `space-4` |
| Inside a plate; the gutter | `space-5` |
| Between groups in a panel | `space-6` |
| Between sections | `space-7` |
| Around a title block | `space-8` |
| The margin of a cover | `space-9` |

Pages use 12 columns on a laptop and 4 on a phone, with a gutter of `grid-gutter`. Text pages are at most `page-max` wide.

## Shape

The shapes come from the machine face of the emblem.

- **Plates.** Every block is a plate: a solid fill with corners rounded by `radius-plate` (3px). `radius-0` is for tables, rules and full-width bands. `radius-full` is for the ball, a status dot and the knob of a switch.
- **Seams.** A block made of several plates leaves a `seam` (4px) between them, and the ground shows through. The country card, the event card and the stamp are built this way. Use a seam where you would have drawn a dividing line between two parts of one block.
- **The cut.** One corner, bottom right, cut at 45 degrees by `cut-s`, `cut-m` or `cut-l`. Only on plates that act or announce: buttons, the block behind the emblem, covers, social cards. Panels and tables are not cut.
- **Lines, not shadows.** `line-hair` between rows, `line` around controls, `line-heavy` for the nine-part rule. There is no shadow, blur or glow anywhere in the interface. Gradients exist only inside the emblem's own pictures.
- **Plates are solid.** A plate over the world is fully opaque. No glass, no transparency.

## The nine-part rule

A rule of nine segments, `line-heavy` tall (`ai-nine`). It is the top edge of a panel and the rule over a headline. In `text` by default; in `accent` on the one loud panel of a view. See "The emblem and the seal" for where its proportions come from.

## The ball

A gold circle of `ball-size` (12px), or 10px on a button. It marks now on the year clock and the next step on the primary button. On a ground it takes `ball`; on a plate filled with `text` it takes `ball-on-text`. Give it a ring of the ground's colour where it sits on a line, as in the emblem. One per view.

## The hazard stripe

Bands of `slate` and `ember`, 10px wide, at 45 degrees, 12px tall. It marks a crisis in the match and sits on the top edge of the block that reports it. It is never gold, and never used as a border, a background or a divider.

## The broken ring as decoration

The ring of nine arcs, large and faint (about a quarter strength), cut off by the edge of the page. The only decoration of the quiet volume: on a report's cover and behind a chapter opening. Never behind text, never as a full pattern.
