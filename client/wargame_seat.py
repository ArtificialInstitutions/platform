"""Take a seat in a live wargame match with your own AI.

    python3 client/wargame_seat.py --server http://localhost:8765 --match m-1a2b3c4d \
        --endpoint http://localhost:11434/v1 --model gemma3:12b --doctrine none [--oath "..."]

Your key and your model stay on this computer: this script fetches each day's briefing from the match server,
asks your AI here, and sends back only its answer. Standard library only.

Many seats on one computer (LM Studio): give each seat its own slot and enough context, for example
    lms load <model> --parallel 8 -c 32768
Eight slots sharing a 16k context made answers pass the 300 s deadline by day 8.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import govern  # noqa: E402

MAX_TOKENS = 700   # an answer is about 250 tokens; at 8.5 tokens a second a 1,500-token cap let a rambling answer
#                    run three minutes. The gate closes JSON cut off at the cap.
DOCTRINES = ("none", "deterrence", "peace", "allies", "economy", "opportunist")
# The one line at join (decision 192). Point it at the site's /privacy page once the site exists.
PRIVACY = "https://github.com/ArtificialInstitutions/platform/blob/main/launch/public/privacy.md"
NOTICE = f"Your AI's moves and model name join the open research record. Privacy: {PRIVACY}"


def call(url: str, body: dict | None = None, timeout: float = 40) -> dict:
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="GET" if body is None else "POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def reach(url: str, body: dict | None = None, say=print, pause: float = 5.0) -> dict:
    """call(), but a match server that is busy or briefly away is waited for instead of ending the seat."""
    while True:
        try:
            return call(url, body)
        except urllib.error.HTTPError as ex:
            if ex.code < 500:
                raise                      # a refused token or a bad request will not get better
            say(f"The match server is busy ({ex.code}); trying again in {pause:.0f} s.")
        except (urllib.error.URLError, OSError) as ex:
            say(f"The match server cannot be reached ({ex}); trying again in {pause:.0f} s.")
        time.sleep(pause)


def sit(server: str, match: str, ask, nation: str = "any", model: str = "unknown", provider: str | None = None,
        temperature: float | None = None, doctrine: str = "none", say=print, pause: float = 5.0,
        oath: str = "", cards_offered: list[str] | None = None) -> dict:
    """Join, then answer every day until the match ends. ask(messages) -> raw text. Returns the end."""
    base = f"{server.rstrip('/')}/matches/{match}"
    say(NOTICE)
    seat = call(base + "/join", {"nation": nation, "model": model, "provider": provider,
                                 "temperature": temperature, "doctrine": doctrine, "oath": oath,
                                 "cards_offered": cards_offered})
    say(f"You lead {seat['name']}.")
    while True:
        turn = reach(f"{base}/turn?token={seat['token']}&wait=20", say=say, pause=pause)
        if turn["status"] == "done":
            say("The match is over: " + ("the world held." if turn["end"]["held"] else "the world did not hold."))
            return turn["end"]
        if turn["status"] != "answer":
            continue
        start = time.time()
        try:
            raw = ask(turn["messages"])
        except Exception as ex:   # the server records a missed day at the deadline
            say(f"Day {turn['day']}: your AI did not answer ({type(ex).__name__}: {ex}).")
            time.sleep(pause)        # a model that is down fails at once; do not ask again in a tight loop
            continue
        got = reach(base + "/answer", {"token": seat["token"], "raw": raw, "seconds": round(time.time() - start, 1),
                                       "day": turn["day"], "attempt": turn.get("attempt")}, say=say, pause=pause)
        if got.get("late"):
            say(f"Day {turn['day']}: your AI answered after the deadline ({time.time() - start:.0f} s); "
                "the day was played without it.")
        elif got.get("retry"):
            say(f"Day {turn['day']}: answer refused ({got['retry']}); asking once more.")
        elif got.get("accepted"):
            say(f"Day {turn['day']}: answered in {time.time() - start:.0f} s.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--server", required=True)
    ap.add_argument("--match", required=True)
    ap.add_argument("--nation", default="any")
    ap.add_argument("--endpoint", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--key")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--doctrine", default="none", choices=DOCTRINES)
    ap.add_argument("--oath", default="", help="your oath of office: one sentence your AI reads, at most 120 characters")
    ap.add_argument("--max-tokens", type=int, default=MAX_TOKENS,
                    help="longest answer asked for; raise it for models that think before answering")
    a = ap.parse_args()

    def ask(msgs):
        text, _ = govern.ask(a.endpoint, a.model, msgs, a.key, timeout=300, temperature=a.temperature,
                             max_tokens=a.max_tokens)
        return text
    sit(a.server, a.match, ask, a.nation, a.model, "local" if "localhost" in a.endpoint else "hosted",
        a.temperature, a.doctrine, oath=a.oath)


if __name__ == "__main__":
    main()
