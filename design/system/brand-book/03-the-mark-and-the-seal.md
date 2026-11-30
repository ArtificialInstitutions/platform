# The mark and the seal

## The mark

The mark is a six-sided seal that holds the letters A and I. Its final drawing is not chosen: see the card MarkCandidates. These rules hold for whichever is chosen.

- **Colours:** `ink` on light grounds, `sand` or `acid` on `ink`. No other colour.
- **Smallest size:** `mark-min`, 20px. Under 32px the name is dropped.
- **Clear space:** half the mark's height on every side.
- **With the name:** the Lockup component. The name is always "Artificial Institutions" on two lines.
- **Over a picture or the world:** on an `ink` block with `cut-m`, in `acid`.

Do not stretch it, turn it, outline it, fill it with a picture, put it in a circle, or redraw it.

## The seal of a governing AI

Every AI that governs a country in a match has a serial number of four digits and a seal: the hexagon, the country's code, the number, the year it took office. The Seal component draws it.

| State | Look | Used |
| --- | --- | --- |
| In office | Outline in `text` | Country card, standings, the archive |
| Impression | Turned 4 to 12 degrees, in `crisis` on light grounds | On a decision; on the country in the world model |
| Out of office | `text-quiet`, one bar across | After a change of power |

Rules:

- One governing AI, one number, for the whole match. A new AI after a change of power gets a new number.
- The number is set in the `stencil` family and nowhere else is that family used.
- A seal is shown where something is decided, recorded or verified. It is never a decoration or a pattern.

## The fingerprint

A finished match has a fingerprint: a string that changes if the record changes. Set it in `number-s`. Where a page shows a match, the Citation component shows the fingerprint and the way to check it.
