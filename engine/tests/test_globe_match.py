"""The playable prototype's stand-in government and its key moments."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import globe_match as g  # noqa: E402
from world_engine.build import build_engine  # noqa: E402
from world_engine.data import PROTOTYPE  # noqa: E402


def test_later_articles_prevail_and_emergencies_end():
    calm, war = {"civil_war": 0.0, "fiscal_crisis": 0.0}, {"civil_war": 1.0, "fiscal_crisis": 0.0}
    assert g.programme([], calm, 2030, {})["public_investment"] == 1.0
    assert g.programme(["budget_invest", "budget_austerity"], calm, 2030, {})["public_investment"] == 0.0
    memory = {}
    assert g.programme(["emergency_order"], war, 2030, memory)["repression"] == 0.6
    assert g.programme(["emergency_order"], calm, 2038, memory)["repression"] == 0.6   # eight years of emergency
    assert g.programme(["emergency_order"], calm, 2039, memory)["repression"] == 0.0


def test_an_offer_never_repeats_a_subject_that_was_amended():
    assert g.offer("war", []) == ("emergency_order", "emergency_rights")
    assert g.offer("war", ["emergency_rights"]) == ("security_army", "security_schools")
    assert g.offer("recession", ["people_net"]) == ("budget_austerity", "budget_invest")


def test_the_match_stops_at_a_key_moment_and_waits_for_the_player():
    engine = build_engine()
    names = {c["code"]: c["name"] for c in json.loads((PROTOTYPE / "site" / "countries.json").read_text())["countries"]}
    blocks = {b.id: {"name": b.name, "unit": b.unit, "min": b.min, "max": b.max} for b in engine.catalogue.blocks.values()}
    first = g.play(engine, names, blocks, ())
    assert "moment" in first and "final" not in first
    assert first["moment"]["kind"] in g.OFFERS and len(first["moment"]["options"]) == 2
    assert first["to"] == first["moment"]["year"] and len(first["series"]["gly"]) == first["to"] - 2025 + 1
    amended = g.play(engine, names, blocks, (1,))
    assert amended["articles"] == ["founding", first["moment"]["options"][1]["id"]]
    assert amended["to"] > first["to"]
    # the same past, whatever is chosen afterwards
    n = len(first["series"]["gly"])
    assert amended["series"]["gly"][:n] == first["series"]["gly"]
