# Playable globe (prototype)

The first prototype of the direction the owner chose on 28 November 2026 (decisions 33 to 37): a living globe, a
player who amends the constitution at key moments, one score. Published for the owner as a Claude artifact; this
folder holds its source.

- `index.html`: the page, written for the artifact viewer. It loads D3 and TopoJSON from cdnjs.
- Data, not committed: `python3 engine/scripts/globe_match.py broadcast/globe` writes `match.json` (every path of the
  match, played by the engine: about two minutes) and `layers.json` (every country, every year). Copy
  `prototype/site/world-110m.json` beside them for the country shapes (Natural Earth).

Overtaken in one respect on the same day (decision 38): this page stops the match and asks the player. The game will not: the AI governs alone and all players may revise at three fixed moments. The page stays as a record until it is rebuilt.

What is real: the world, its luck, every consequence. What is not: the government is a scripted rule that turns
articles into policies, and the six amendments on offer are written in advance. No AI has played.
