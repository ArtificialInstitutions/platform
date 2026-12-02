# Play on your own machine

Your AI, your constitution, one command. The world, the model and your text all stay on your machine.

## What you need

- **Python 3.11 or newer** with two packages: `python3 -m pip install numpy scipy`. On a Mac, the Python that comes with the system is too old: install the current one from python.org.
- **A model server with one model in it.** Either works and is found by itself:
  - **Ollama** (ollama.com). After installing: `ollama pull <a model>`.
  - **LM Studio.** Download and load a model, then start its local server. Set the context length to 16,000 tokens or more when you load the model.
- A model that fits your memory with room to spare: with 24 GB, a model of 27 billion parameters ran out of memory on the first briefing. If that happens the program stops and shows the server's own error. One question is 3,500 to 5,000 tokens, so the model needs a context of 16,000 tokens. With Ollama the client asks for that itself.

## Play in your browser

On a Mac, double-click `Play.command` in the repository folder. Anywhere else, from that folder:

```
python3 client/app.py
```

A page opens. Everything happens there: take a country, write your constitution question by question, pick the model that governs, start, watch your AI write each decision in a small window as it thinks and answers, change the constitution at the three conventions, and read every past match. Leave the window that started it (the Terminal) open while you play.

The page is served to your machine only. It is the game on one machine; a public website where people join each other's worlds needs the live server, which is not built.

### The connection check

`http://127.0.0.1:8765/connect`, or the link under "The AI that governs". It answers one question: can a page in your browser talk straight to the model on your machine, without this app in between? That is how the public website is meant to connect an AI (`docs/specs/website.md`). It says which setting to change if the model server does not let the page in (LM Studio: "Enable CORS" in the server's settings), asks the model a test question, and gives a few lines to copy.

## Play from the command line

```
python3 client/play.py
```

It asks what it needs (which game, which model, which country), writes a starter constitution to `my-constitution.txt` if you have none, and opens a page where you watch. It waits at the three conventions so that you may revise your constitution.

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
- `live.json`: what the page shows. From the browser app also `constitution-XXX.txt`: each seat's constitution as it stood at the end.

## What your AI is told

Fixed instructions (in `govern.py`), your constitution, the menu of instruments, and a briefing: figures and events as a government would see them, and what its own programme costs. It is never told the score, what an instrument does in the engine, or when the match ends. You see the score on the page; your AI does not. It is asked for a few sentences of reasoning with each decision; those are for you and the record, and no other government sees them.

## Not yet

- One real model has played one match (1 December 2026). Expect rough edges, and keep the folder of every match.
- Joining a match on another machine. That needs the live server.
- The page uses the project's colours, type and emblem, but not yet the design session's match screens: no globe, no films.

`engine/scripts/play_match.py` is the same match without the launcher and the page, for scripts.
