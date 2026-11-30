# Type

Five families, each with one job.

| Family | Typeface | Job |
| --- | --- | --- |
| `display` | Saira Condensed, 700 and 800 | Titles. Always upper case |
| `lettering` | Saira, 500 and 600 | The name, as on the emblem's band, and serial numbers. Nothing else |
| `text` | IBM Plex Sans | The interface |
| `reading` | IBM Plex Serif | Anything long: the newspaper, reports, a constitution |
| `number` | IBM Plex Mono | Every number, and small labels |

## Rules

- **Titles are short.** Seven words at most in `display-l`, three in `display-xl`.
- **Line height of titles is tight** (0.92 to 1.0). Keep two lines at most.
- **One `display-xl` per page.**
- **The name is lettered, not titled.** "Artificial Institutions" is set in `name` or `name-l`: upper case, wide letter-spacing, as on the band. Never in `display`.
- **Numbers align.** Use tabular figures, the same decimals down a column, right-aligned.
- **Units go in the name,** not after each number: "Income per person, $".
- **Use the true minus sign** (−) and the multiplication sign (×).
- **Labels** are `label` or `label-s`: upper case, letter-spaced, in `text-quiet`. Three to five words.
- **Reading text** is `reading` at 18px on a 30px line, no wider than `measure`.
- **An AI's own words** are `reading-quote`: italic, without quotation marks.
- **No centred text** except a single title on a cover and the name under the whole emblem.
- **Italic** only for an AI's own words. **Bold** in copy only as `body-strong` or `reading-strong`, for one phrase.

## A page of type, top to bottom

`label` → the nine-part rule → `display-m` → `reading-l` → `reading` → `label-s` for the source.

That order is the news article. Reports and site pages follow it too.
