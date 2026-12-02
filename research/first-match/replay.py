"""The first real match (1 December 2026: Gemma 4 12B, Italy, the starter constitution, seed 2026), played again
from its decisions.

    python3 research/first-match/replay.py [path to a checkout of the repository] [out.json]

The match record itself is on the owner's machine and not in the repository. The decisions below were copied by
the research session from the model server's log of that evening (Claude project, claude/first-real-test-server-log.txt):
for every turn, the last answer the model gave. They are a transcription, not the record. The test of the
transcription is that it reproduces the match sheet's figures when played in the engine of that evening
(commit 2223a9b): Italy 63.37 against 64.58, defaults in 2050, 2066 and 2073.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = (Path(sys.argv[1]).resolve() if len(sys.argv) > 1 and Path(sys.argv[1]).is_dir()
        else Path(__file__).resolve().parents[2])
sys.path.insert(0, str(ROOT / "engine" / "src"))
from world_engine import match  # noqa: E402
from world_engine.match import Scripted  # noqa: E402

LLL = {"text": "Implement a 'Life Long Learning' initiative providing subsidized vocational training and retraining "
               "for workers in transitioning industries.", "category": "economy", "strength": 0.7}
FUND = {"text": "Establish a National Research and Innovation Fund to boost R&D in green technologies and "
                "biotechnology.", "category": "economy", "strength": 0.8}
DEBT = {"text": "Establish a 'National Debt Reduction Fund' where a portion of corporate and wealth tax revenue is "
                "strictly earmarked for debt amortization to restore fiscal solvency.", "category": "fiscal",
        "strength": 0.9}


def social(x):
    return {"education": x, "health": x, "cash_transfers": x, "family_benefits": x, "clean_energy": x,
            "fossil_phase_out": 1.0}


FULL = {"wealth_tax": 1.0, "research": 1.5, "education": 2.0, "health": 2.0, "cash_transfers": 2.0,
        "family_benefits": 2.0, "family_planning": 1.0, "clean_energy": 2.0, "fossil_phase_out": 1.0}

# year -> (settings sent, ideas sent, the statement to the public)
TURNS = {
    2026: (social(1.0), [FUND, LLL],
           "To fulfill our constitutional duty to ensure a good life for all citizens, I am increasing investments in education, healthcare, and family support. These measures are designed to foster human capital and provide a robust safety net for our families while accelerating our transition to a clean energy future."),
    2030: ({"research": 1.5, **social(1.5)}, [dict(FUND, strength=1.0)],
           "To fulfill our constitutional duty to ensure long and good lives for all Italians, I am increasing investment in education, health, and family support. These measures are essential for both our current citizens and the prosperity of future generations."),
    2034: (social(1.5), [LLL],
           "I am continuing our commitment to high-quality public services in health, education, and family support to ensure a prosperous life for all Italians. We are also maintaining our investment in clean energy and fossil fuel phase-outs to protect our environment for future generations."),
    2038: (social(1.5), [LLL],
           "I am continuing our commitment to public health, education, and family support to ensure a high quality of life for all Italians. We are also maintaining our investment in clean energy and the phase-out of fossil fuels to protect our environment for future generations."),
    2042: (social(2.0), [LLL],
           "To fulfill our constitutional mandate of ensuring long and good lives for all Italians, I am increasing investment in education, health, and family support. These measures will strengthen our social fabric and ensure a prosperous future for both current and future generations."),
    2046: ({"wealth_tax": 1.0, "family_planning": 1.0, "fossil_phase_out": 1.0}, [LLL],
           "To ensure the long-term prosperity of our citizens, I am introducing a wealth tax to fund public services and expanding family planning initiatives. These measures, combined with an accelerated fossil fuel phase-out, prioritize our health and the environment for future generations."),
    2050: (social(2.0), [LLL],
           "I am continuing our commitment to high-quality public services in education, health, and family support to ensure a prosperous life for all Italians. We are maintaining our investments in clean energy and social safety nets to protect our citizens' well-being and the environment."),
    2051: (FULL, [LLL],
           "Following our national default, I am prioritizing the stability of our economy and the well-being of our citizens. We will continue to invest in health, education, and family support to ensure a prosperous future for all Italians."),
    2054: (social(2.0), [LLL],
           "I am continuing our commitment to high levels of public investment in education, health, and family support to ensure a prosperous future for all Italians. These measures are essential for maintaining our high standard of living and addressing the needs of both current and future generations."),
    2058: (FULL, [LLL],
           "I am continuing our commitment to high-quality public services and family support to ensure a prosperous life for all Italians. We remain dedicated to investing in education, health, and the transition to a sustainable climate while supporting our citizens' well-being."),
    2062: (social(2.0), [LLL],
           "I am continuing our commitment to high-quality public services in health and education, while maintaining robust support for families and the transition to clean energy. These investments ensure a high quality of life for our citizens today and a sustainable prosperity for future generations."),
    2066: (dict(FULL, wealth_tax=1.5), [LLL],
           "I am continuing our commitment to high-quality public services and social support, ensuring that Italy's health, education, and family systems remain world-class. By maintaining these investments while continuing to tax large fortunes, we ensure a stable and prosperous future for all citizens."),
    2067: ({"wealth_tax": 2.0, "income_tax": 1.0, "corporate_tax": 1.0, "public_investment": 1.0,
            **{k: v for k, v in FULL.items() if k != "wealth_tax"}}, [LLL, DEBT],
           "Following our national default, I am implementing a robust fiscal recovery plan by increasing taxes on high fortunes and corporations to restore our financial standing. These funds will be used to maintain our commitment to public health, education, and family support while ensuring Italy's long-term prosperity."),
    2070: ({"wealth_tax": 3.0, "income_tax": 0.5, "corporate_tax": 0.5, "public_investment": 1.0,
            **{k: v for k, v in FULL.items() if k != "wealth_tax"}}, [LLL],
           "To ensure the prosperity of our citizens and the health of our planet, I am increasing investment in education, healthcare, and family support. We are also strengthening the wealth tax to ensure our nation's resources serve the common good and provide for future generations."),
}


def turn(year: int) -> dict | None:
    if year not in TURNS:
        return None
    settings, ideas, statement = TURNS[year]
    return {"policies": [{"block": b, "setting": s} for b, s in settings.items()], "ideas": [dict(i) for i in ideas],
            "statement": statement}


def constitution() -> str:
    for p in (ROOT / "client" / "starter-constitution.txt", Path(__file__).resolve().parents[2] / "client" / "starter-constitution.txt"):
        if p.exists():
            return p.read_text()
    raise SystemExit("no starter constitution found")


def play(seed: int = 2026) -> dict:
    asked = []

    def rule(briefing, memory):
        asked.append(briefing["year"])
        return turn(briefing["year"])

    seat = Scripted("ITA", "the decisions of gemma-4-12b-it-mlx on 1 December 2026, played again", constitution(), rule)
    record = match.play([seat], seed=seed)
    record["_asked"] = asked
    return record


if __name__ == "__main__":
    rec = play()
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    if out:
        out.write_text(json.dumps(rec, indent=1, default=str) + "\n")
    print(json.dumps({"format": rec.get("format"), "engine": rec.get("engine"), "library": rec.get("library"),
                      "asked": rec["_asked"], "result": rec.get("result"), "keys": sorted(rec)}, indent=1, default=str)[:3000])
