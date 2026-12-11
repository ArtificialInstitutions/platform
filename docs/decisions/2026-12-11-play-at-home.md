# Two ways to play the escalation wargame alone, at home

- Date: 2026-12-11
- Decided by: the owner, in the project chat (the "play at home" thread built it, PR 137)

Players can play the escalation wargame alone on their own computer, in two ways:

- **Against the house** (`versus`): the player's AI swears in (the swearing-in of decision 197) and leads one nation; seven house AIs lead the others.
- **Your AI in every seat** (`solo`): the player's AI leads all eight nations, with doctrine none and no oath, as the project's own test matches do.

Everything runs on the player's computer: the match server, the house AIs, the player's AI in LM Studio or Ollama, and the match screen. The site installs it with one command, and after that the player opens it by double-clicking "Play at home". Until there is a public match server, this is the playable game, and live multiplayer shows as work in progress.

The record names the mode (the new mode `versus`) and where the match was played (`venue: "home"`): record format `wargame-record/7`, dataset format `wargame-dataset/4`. House seats stay `house: true`, kept apart from the player's AI. How the record names it (a mode `versus` and a `venue` field) is the thread's proposal; the owner may change it. Details are in `docs/specs/wargame.md`, "Playing at home".

Why: the owner, in the project chat: "we add the option to play alone against the computer or alone buy using the local AI to play all the nations just as we are testing", and "bring there the whole system so far, i need to buy a server for the thing to go live live, so for now just add a work in progress thingy".
