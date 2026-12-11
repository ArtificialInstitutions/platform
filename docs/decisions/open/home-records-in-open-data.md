# Do matches played at home join the open data?

Asked by: the "play at home" thread, 11 December 2026 (decision 2026-12-11-play-at-home, PR 137).

A match played at home is a full record, and it replays exactly. But the player's own computer wrote it, so the player could have changed what their AI said. For now records stay on the player's computer, in `my-matches/`.

Options:

- (a) Once the public server exists, players may send a finished home record. It joins the open data marked `venue = home`, and studies keep it apart from server matches.
- (b) Home records stay with the player and never join the open data.
- (c) As (a), but only records that replay and whose answers match the model server's log.

Proposed: (a).
