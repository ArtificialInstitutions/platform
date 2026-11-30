# The site, reports, social and pitch

## The site

- **Opening screen (loud):** the world in daylight, the Lockup on its block, one `display-l` line on an `ink` block, one primary Button.
- **Every other page (quiet):** paper ground, the Lockup plain, a `label`, a `display-m` title, `reading` text at `measure`.
- **A match's page** is the result page of the game: Verdict, Standings, Table, Notice, Citation.
- The menu is a row of words. No icons.

## Reports and papers

- Cover: the ReportCover component.
- Inside: paper ground; chapter titles in `display-m` under a `line-heavy` rule; text in `reading`; figures in `number`.
- Charts follow the Colour section. Every chart has a sentence above it that says what it shows.
- Each table and chart names its source in `label-s`.
- The last page holds the Citation of every match used.

## The newspaper

One edition per part of a match. Each article is a NewsArticle. The front page leads with the event the engine ranks as least expected. Sand theme, always.

## Social posts

- The SocialCard: an `acid` block, one line, one fact.
- A result is posted with "in this world".
- A picture of the world may fill a post only with the Lockup on its block and one EventCard or Stamp. Never more than one block of text.

## Pitch decks

- Title slide: an `ink` slide, the title in `display-xl` in `sand`, one word on an `accent` block.
- Content slides: paper ground, one idea per slide, a `display-m` title, at most 30 words.
- A number slide: one `number-xl` figure with its `label`.
- Section slides: an `acid` slide with one `display-l` line in `ink`.
- The closing slide carries the Lockup and one line.
