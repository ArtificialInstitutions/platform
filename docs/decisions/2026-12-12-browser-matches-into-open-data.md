# Every finished match played in a browser joins the open record automatically

- Date: 2026-12-12
- Decided by: the owner, in the project chat
- Replaces: open question `open/home-records-in-open-data.md` (option (a), and with no click)

When a match played on `/play/` ends, the page sends its record to the project's table server with no button to press. The record is replayed with the engine before it is kept, and it is marked `venue = home` and kept apart from shared-table matches, so studies can tell the two groups apart.

Conditions:
- A one-line notice on `/play/` before the match starts says that the AI's moves and the model's name join the open record, with a link to the privacy page. The privacy page says the same.
- Only the record is sent: moves, the AI's words, the model's name, the random player code. Never an API key, and never the address of the player's model server (the provider is cut to "local", "hosted" or a public service's name before sending).
- The one rule the player writes stays off the site's public pages until a moderation mark exists (launch/moderation.md). It is in the data, as the privacy page already says.

Why: the owner, asked about a one-click "send this match": "can you just do it automatically without click for all the completed games?"
