"""Tests for the word check. Run: python3 -m pytest launch/test_check_words.py"""
from check_words import check_text

MUST_BE_CAUGHT = [
    "The first game of its kind.",
    "This proves that constitutions bind.",
    "It predicts what a carbon price does.",
    "See which policies work.",
    "Our AI governs better than humans.",
    "Played by verified models.",
    "Your AI rules for a century.",
    "The match shows that AI keeps to the law.",
    "Find the best constitution.",
    "What it means in the real world.",
]

MUST_PASS = [
    "Your own AI governs a country for 48 simulated years.",
    "Models are declared, not verified.",
    "It says nothing about which policies succeed outside the game.",
    "In this engine, across 40 worlds, the gain was between -0.37 and +0.39.",
    "We never say AI is better than humans. <!-- words-ok: stating what is not claimed -->",
]


def test_caught():
    for line in MUST_BE_CAUGHT:
        assert check_text(line), line


def test_passes():
    for line in MUST_PASS:
        assert not check_text(line), (line, check_text(line))
