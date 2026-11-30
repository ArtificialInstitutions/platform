# Space and shape

## Space

Everything sits on a 4px grid. Use the nine steps from `space-1` (4px) to `space-9` (96px); do not invent values between them.

| Use | Step |
| --- | --- |
| Icon and its label | `space-1` or `space-2` |
| Inside a tag or small control | `space-3` |
| Inside a field; between form rows | `space-4` |
| Inside a card or panel; the gutter | `space-5` |
| Between groups in a panel | `space-6` |
| Between sections | `space-7` |
| Around a title block | `space-8` |
| The margin of a cover | `space-9` |

Pages use 12 columns on a laptop and 4 on a phone, with a gutter of `grid-gutter`. Text pages are at most `page-max` wide.

## Shape

- **Square.** `radius-0` on every block, field and button. `radius-full` only for a status dot or the knob of a switch.
- **The cut.** One corner, bottom right, cut at 45 degrees by `cut-s`, `cut-m` or `cut-l`. Only on things that act or announce: buttons, the mark's block, cards in the loud volume, covers. Panels and tables are not cut.
- **Lines, not shadows.** `line-hair` between rows, `line` around controls, `line-heavy` on top of a panel. There is no shadow, blur, glow or gradient anywhere in the interface.
- **Blocks are solid.** A block over the world is fully opaque. No glass, no transparency.

## The hazard stripe

Bands of `ink` and `acid`, 10px wide, at 45 degrees, 12px tall. It marks a crisis in the match and sits on the top edge of the block that reports it. It also opens a social card. It is never used as a border, a background or a divider.

## Contour lines

Thin lines in `ink` (1.2px, about half strength), flowing like the height lines of a map. The only decoration of the quiet volume: on a report's cover and behind a chapter opening. Five to seven lines; never a full pattern.
