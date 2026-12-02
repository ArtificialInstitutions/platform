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

## Texts with no condition on their use

The owner wants texts the project could also use if it ever earns money. Three kinds, marked in `index.json`:

- **`english: original` (55 texts).** English is a language in which the country adopted its constitution, so the text is the constitution itself and nobody's translation. Marked by the main session from general knowledge on 2 December 2026. Each still has to be checked against the country's own official publication, and the copy here is Constitute's rendering of it.
- **`own` (1 text so far: Germany).** The project's own translation, from the official text in its own language, of the articles the cut keeps. The official original is in `originals/`, the translation in `own/`. A translation by the main session, an AI; not an official translation and not checked by a second reader. Germany's official text comes from `github.com/bundestag/gesetze`, which takes it from gesetze-im-internet.de; official texts of law are free of copyright in Germany (section 5 of its copyright act).
- **Everything else** is Constitute's English, for non-commercial use.

The articles of an `own` text were chosen by running the cut on Constitute's English text and then taking those articles from the original. Where a game offers an `own` text it is used as it is, with no further cut.

Still missing for a text with no condition: every country not marked `original` and without an `own` text, 139 in all. For each, the official text in its own language is needed. The main session's workspace reaches only GitHub and the package registries; of the large countries only Germany's official text was found there.

## Summaries (`digests/`; `index.json` marks each text that has one)

The owner asked for the closest written document to a constitution for every country, summarised where the text cannot be used, without making it too difficult. A digest is 350 to 800 words in the project's own words: one or two sentences for each of the ten families of the cut, and one on the aim, with article numbers. For the United Kingdom, which has no single text, it draws on the statutes usually named as constitutional; for Sweden and Israel, on their fundamental and basic laws.

- Written by the main session, an AI, from the text in `texts/` and from general knowledge of the constitution. No second reader. Every article cited was looked up in the text and its opening words read against the sentence that cites it. The United Kingdom's cites statutes; Myanmar's cites no numbers, because the text in `texts/` lost its section numbers; Sweden's, Israel's, Denmark's, Tonga's and Bosnia and Herzegovina's numbers and Hungary's lettered articles could not be looked up by the check and were written from knowledge of those texts.
- A digest is as dated as the text it draws on. Russia's text ends in 2014 and lacks the amendments of 2020.
- What the game tells the player about a summary is `summary_method` in `index.json` (decision 154): how it was made, why, its limits, what a match under it shows, and whether it has had a second reading. The research session reads all 139 a second time and writes the final words.
- Second reading (decision 154, `docs/research/summaries-reading.md`): two AI readers working apart held every sentence against the text. The 281 sentences both faulted were replaced on 2 December by the sentences the report proposes; for Equatorial Guinea, Tonga, Suriname, Congo, Comoros and Gabon also the 27 faulted by one reader; Turkmenistan's heading now names the constitution of 2008. Not yet done: the 374 provisions both readers found left out; the standing of 69 texts, to be confirmed from a source; holding the length between 450 and 650 words, as the report proposes (twelve are now over 700).
- A summary is the project's own work and carries no condition on its use. It is also less than the text: what it leaves out, the AI never sees.
- Done for every text that is neither written in English nor translated by the project: 139. The first lines of a summary say when the document is not an ordinary constitution in force: a transitional charter (Sudan, Libya, Somalia, Palestine), a basic law by decree (Saudi Arabia, Oman, Brunei), a text suspended or replaced since (among them Afghanistan, Mali, Burkina Faso, Niger, Chad, Guinea, Gabon, Tunisia, Syria, Kyrgyzstan), or a country with several constitutional laws and no single text (United Kingdom, Sweden, Israel, Austria).
