"""The engine's citations and the literature registry must agree.

Citations written from memory are how wrong ones get in (a study that says the opposite, a number from a
different table, authors who never wrote together). Every study the engine names therefore needs an entry in
science/literature.json saying whether it was found and whether the claim was checked; a new citation without
an entry fails here.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "science"))
import write_sources  # noqa: E402

STATUSES = {"claim checked", "exists", "unchecked"}


def test_every_cited_study_is_in_the_registry():
    cited, registered = set(write_sources.citations()), write_sources.registry()
    assert not cited - set(registered), f"cited without a registry entry: {sorted(cited - set(registered))}"
    assert not set(registered) - cited, f"in the registry but no longer cited: {sorted(set(registered) - cited)}"


def test_registry_entries_are_complete():
    for key, entry in write_sources.registry().items():
        assert entry["status"] in STATUSES, key
        assert entry["title"] and entry["where"], key
        if entry["status"] != "unchecked":  # a check leaves a trace: when, and where the publication was found
            assert entry.get("checked") and entry.get("url", "").startswith("https://"), key


def test_checked_evidence_is_not_marked_from_memory():
    """An effect that says 'checked' names at least one study whose claim was checked."""
    reg = write_sources.registry()
    for where, text in write_sources.evidence_texts():
        if "checked 20" in text.lower():
            found = [c for c in write_sources.citations_in(text) if reg.get(c, {}).get("status") == "claim checked"]
            assert found, f"{where} says checked but cites no checked study"
