# The solo modes are played in the browser, on the site

- Date: 2026-12-11
- Decided by: the owner, in the project chat (the "play at home" thread built it)

The two solo tables of decision 2026-12-11-play-at-home (against the house, and the player's AI in every seat) are played on the site itself, at `/play/`, entirely in the player's browser. There is no install command and no download on the site any more.

- The wargame engine runs in the page (Pyodide: Python and numpy compiled for the browser, served from our own site), unchanged, so a browser match is the same match as one on a server and its record replays exactly.
- The player's AI is asked from the page: a model on their own computer (LM Studio, or Ollama), or a hosted model with their own key (OpenAI, Anthropic, Google Gemini, OpenRouter). The key goes only to that provider, never to us. Safari cannot reach a model on the player's computer, so Safari players use a hosted model.
- The swearing-in, the bunker look, the flags and "Buy me a bunker" stay on the page. Records stay in the player's browser (`venue: "home"`), with the mode marked and house AIs kept apart, and can be downloaded.
- The download version (`client/home.py`, `Play at home.command`) stays in the repository for the project's own test runs.

Not yet: an AI that runs inside the browser itself, so a player needs neither LM Studio nor a key.

Details: `docs/specs/wargame.md`, "Playing in the browser"; `launch/site/README.md`.

Why: the owner, in the project chat: "But I want them to stay on the website...", and "no install command, we want people to stay in our website. So that they can still see the buy me a bunker and maybe later ads".
