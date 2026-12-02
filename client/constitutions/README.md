# Real constitutions

195 constitutions in English, one text file each in `texts/`, listed in `index.json` with the country, the year of the text, its length and its SHA-256. 193 belong to a country on the game's board; Kosovo is not on the board; San Marino has no text here. Three historic texts in the source (Baden 1818, Bavaria 1808, Prussia 1919) are left out.

## Source and licence

- **Source:** Constitute (constituteproject.org), by the Comparative Constitutions Project: Elkins, Zachary, Tom Ginsburg and James Melton, *Constitute: The World's Constitutions to Read, Search, and Compare*, online at constituteproject.org.
- **Licence:** Constitute's "about" page, read on 2 December 2026: "Except for material identified as copyrighted by other parties, the content of constituteproject.org is provided under a Creative Commons Attribution-Non Commercial 3.0 Unported License."
- **What that means here:** the texts may be copied and used with this attribution, for non-commercial use. If the project ever earns money with the game, this folder has to be looked at again before that.
- **The exception.** Constitute's data page says some English translations come from HeinOnline and Oxford Constitutions of the World, used with permission. This copy does not say which texts those are. Before anything in this folder is shown on a public page, each text's translator has to be checked on its page at Constitute.

## How the copy was made

The workspace cannot reach constituteproject.org. The files are the plain-text copy that a third party fetched through Constitute's public service: `github.com/darwinkronke/Constitution-Reader`, folder `constitutions`, commit `67ec302` (25 March 2026); that repository states no licence of its own. The research session compared one passage each of three texts with Constitute's own pages on 1 December 2026 and found them the same (`docs/research/coding-test-1.md`). That is a spot check. Nothing here was changed: not a word, not a line.

The year in a file's name is the year of the latest amendment the text includes, as Constitute gives it. A constitution amended since then is not up to date here.

## How the game uses them

The player picks one, for the country they govern or any other. The page cuts it by the published rule in `client/constitution-cut.json` to the articles that touch what an AI government can act on, word for word, and shows what it left out. The whole text is never sent to the AI: most are far too long.
