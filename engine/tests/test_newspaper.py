"""The match newspaper: written by rule, every number traceable, every country treated alike."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import demo_match  # noqa: E402
from world_engine import newspaper  # noqa: E402

RATES = {"civil_war_start": 0.0065, "civil_war_subsides": 0.0069, "debt_crisis": 0.0017, "interstate_war_end": 0.00005,
         "world_recession": 0.041, "warming": 0.039, "shift_up": 0.050, "shift_down": 0.045}


@pytest.fixture(scope="module")
def match():
    w, events, series, world, names, blocks, _ = demo_match.play(seed=2026, years=12)
    return w, events, demo_match.editions(w, events, series, world, names, blocks, RATES, 12)


def test_every_number_in_the_paper_has_a_source(match):
    _, _, papers = match
    assert len(papers) == 3
    for paper in papers:
        for a in paper["articles"]:
            article = newspaper.Article(a["section"], a["headline"], a["body"], a["value"], a["events"], a["facts"])
            assert not article.untraced(), (a["headline"], article.untraced())
    invented = newspaper.Article("front", "War in Atlantis", ["About 12,000 people were killed."], 1.0, [], {"year": "2030"})
    assert invented.untraced() == {"12,000"}


def test_every_article_points_at_real_events(match):
    _, events, papers = match
    ids = {e["id"] for e in events}
    cited = {i for p in papers for a in p["articles"] for i in a["events"]}
    assert cited and cited <= ids
    decided = {e["id"] for e in events if e["type"] == "policy_change"}
    assert decided <= cited, "a government's change went unreported"


def test_the_same_event_reads_the_same_for_every_country():
    """One template per kind of event: only the names and the numbers differ."""
    def paper(code, name):
        event = {"id": 1, "year": 2030, "type": "shock", "country": code, "magnitude": 80.0,
                 "data": {"kind": "debt_crisis", "debt": 80.0}, "causes": []}
        series = {code: {k: {2029: 1.0, 2033: 1.0} for k in ("poly", "gdp", "le", "pop", "debt", "deaths")}}
        world = {2033: {"population_bn": 9.0, "warming_c": 1.6, "co2_gt": 40.0, "democracies": 100, "civil_wars": 5}}
        lead = newspaper.build_edition(2030, 2033, [event], series, world, {code: name}, {}, RATES)["articles"][0]
        return lead["headline"].replace(name, "X"), [b.replace(name, "X") for b in lead["body"]], lead["value"]
    assert paper("FRA", "France") == paper("EGY", "Egypt")


def test_rarer_events_lead(match):
    assert newspaper.bits(RATES["debt_crisis"]) > newspaper.bits(RATES["civil_war_start"]) > newspaper.bits(RATES["shift_up"])
    _, _, papers = match
    for paper in papers:
        front = [a["value"] for a in paper["articles"] if a["section"] == "front"]
        assert front == sorted(front, reverse=True)
