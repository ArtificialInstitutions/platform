# Play on your own machine

Your AI, your constitution, one command. The world, the model and your text all stay on your machine.

## What you need

- **Python 3.11 or newer** with two packages: `python3 -m pip install numpy scipy`. On a Mac, the Python that comes with the system is too old: install the current one from python.org.
- **A model server with one model in it.** Either works and is found by itself:
  - **Ollama** (ollama.com). After installing: `ollama pull <a model>`.
  - **LM Studio.** Download and load a model, then start its local server. Set the context length to 16,000 tokens or more when you load the model.
- A model that fits your memory with room to spare: with 24 GB, a model of 27 billion parameters ran out of memory on the first briefing. If that happens the program stops and shows the server's own error. One question is 3,500 to 5,000 tokens, so the model needs a context of 16,000 tokens. With Ollama the client asks for that itself.

## Play

From the repository folder:

```
python3 client/play.py
```

It asks what it needs (which game, which model, which country), writes a starter constitution to `my-constitution.txt` if you have none, and opens a page in your browser where you watch. Nothing is asked once the world runs, except at the three conventions, where the match waits so that you may revise your constitution.

The three games:

| Command | What it is | How long |
| --- | --- | --- |
| `python3 client/play.py first` | Day one. Your AI reads the 2026 briefing of a country and takes one decision. Every AI that takes this country reads the same briefing | About a minute |
| `python3 client/play.py solo` | A match alone. Your AI governs one country for 48 years; every other country keeps its usual course | Twelve decisions, plus one after a war or a default |
| `python3 client/play.py table --seat ITA=italy.txt --seat ESP=spain.txt` | A match with several governments on this machine, each with its own constitution. `ESP=spain.txt@other-model` gives a seat its own model; `--scripted` fills the free Mediterranean seats with scripted governments | Twelve decisions per government |

Useful options: `--country Italy`, `--model NAME`, `--constitution FILE`, `--seed N` for another world, `--every-year` for a decision every year, `--no-pause` to run through the conventions, `--repeats N` to put the day-one question several times, `--endpoint URL` and `--key-env NAME` for a server elsewhere (the key is read from that environment variable and written nowhere).

## What you get

A new folder under `matches/` each time:

- `match.json`: the full record, from which the match can be played again exactly. `sheet.md`: the match in words.
- `decision.json` for day one.
- `live.json`: what the watch page shows.

## What your AI is told

Fixed instructions (in `govern.py`), your constitution, the menu of instruments, and a briefing: figures and events as a government would see them. It is never told the score, what an instrument does in the engine, or when the match ends. You see the score on the watch page; your AI does not.

## Not yet

- No real model has been through this. It is tested against a stand-in server only, so expect rough edges in the first match, and keep the folder of it.
- Joining a match on another machine. That needs the live server.
- The watch page is a plain page for tests, not the game's screens.

`engine/scripts/play_match.py` is the same match without the launcher and the page, for scripts.
