# First test of the coding sheet: files

- `PLAN.md`: the plan, committed before any coding.
- `draw.py`, `draw.json`: the draw of ten constitutions, with the length and SHA-256 of each text used.
- `answers/A`, `answers/B`: the two coders' answers, one file per constitution, as they wrote them. Quotes in them are short passages of the constitutions.
- `alpha.py`, `results.json`: the analysis and its output.
- Report: `docs/research/coding-test-1.md`.

## The texts are not in this repository

Source: Constitute (constituteproject.org), English texts of constitutions in force, by the Comparative Constitutions Project. Constitute's data page names the sources of its translations (among them HeinOnline and Oxford Constitutions of the World, "used with permission") and states no licence for the texts, so they are not copied here.

The copy used was fetched through Constitute's public service by a third party and published as plain text: `github.com/darwinkronke/Constitution-Reader`, folder `constitutions`, commit `67ec302` (25 March 2026). That repository states no licence. To repeat the test, take the files named in `draw.json` from that commit and check their SHA-256.
