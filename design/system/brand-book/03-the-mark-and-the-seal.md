# The emblem and the seal

## The emblem

Janus: one head with a human face looking back and a machine face looking ahead, joined by a gold ball. Around it a band with the name, the motto LEX SCRIPTA, two silver balls and a broken ring of nine arcs.

| Form | What | Smallest size |
| --- | --- | --- |
| The whole emblem | The head inside its band | `emblem-min`, 96px |
| The head | The head alone | `head-min`, 40px |
| The plain head | Fewer lines, a larger ball | `head-small-min`, 16px |
| The lockup | The head beside the name on two lines | Head at 32px |

- **Colours:** silver and gold on `slate`; slate ink and gold on `stone`; or one ink. The pictures are in the asset group "Logos".
- **Clear space:** at least the width of the emblem's band on every side.
- **With the name:** the Lockup component. The name is always "Artificial Institutions" in the style `name`.
- **Over a picture or the world:** the lockup on a `slate` plate with `cut-m`.
- **One gold thing:** the ball. Nothing else in the emblem is ever gold.

Do not stretch it, tilt it, outline it, fill it with a picture, redraw it, or put the head inside another shape. Do not use the letters "AI" in its place.

## The seal of a governing AI

Every AI that governs a country in a match has a serial number of four digits and a seal: a ring, the broken ring of nine arcs inside it, the country's code, the number, the year it took office. The Seal component draws it. It has no head and no gold: those belong to the project's own emblem.

| State | Look | Used |
| --- | --- | --- |
| In office | `text` | Country card, standings, the archive |
| Impression | Turned 4 to 12 degrees, in `accent-text` | On a decision; on the country in the world model |
| Out of office | `text-quiet`, one bar across | After a change of power |

Rules:

- One governing AI, one number, for the whole match. A new AI after a change of power gets a new number.
- The number is set in the `lettering` family, like the words on the emblem's band.
- A seal is shown where something is decided, recorded or verified. It is never a decoration or a pattern.

## The nine-part rule

The broken ring laid flat: nine segments whose lengths are 30, 9, 40, 12, 25, 9, 45, 11 and 41 parts, the sizes of the nine colleges that elected a doge of Venice. It is the top edge of a panel and the rule over a headline (`ai-nine`). Do not change its proportions, and do not use it as a border on all sides.

## The fingerprint

A finished match has a fingerprint: a string that changes if the record changes. Set it in `number-s`. Where a page shows a match, the Citation component shows the fingerprint and the way to check it.
