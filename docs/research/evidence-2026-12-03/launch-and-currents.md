# Launch lines, Morocco's card, and the eleven currents

Research session helper, 3 December 2026. Web pages were read through a fetch tool that returns a summary of the page, so every figure below is "as the tool reported the page", not seen by eye in the PDF.

## A. Morocco: 26.7% in extreme poverty

**Answer.** 26.7% is wrong for extreme poverty by a factor of ten or more. The World Bank puts it near 2%; no official line I found gives 26.7%.

| Line | Figure | Year, basis | Source |
| --- | --- | --- | --- |
| $2.15 a day, 2017 prices | 1.4% | 2013 survey (ENCDM) | S1, S2 |
| $3.65, 2017 prices | 9.8% | 2013 survey | S1, S2 |
| $6.85, 2017 prices | 42.1% | 2013 survey | S1, S2 |
| $3.00 a day, 2021 prices | 2.0% (2025), 1.7% (2026 estimate) | projected from the 2013 survey | S3 |
| $4.20, 2021 prices | 6.7% (2025), 6.0% (2026) | same | S3 |
| $8.30, 2021 prices | 37.5% (2025), 35.3% (2026) | same | S3 |
| Morocco's own line | 3.9% (2022); 1.7% (2019); 4.8% (2014) | national surveys | S4 |

- **No line gives 26.7%.** It sits between the middle line (6 to 10%) and the top line (35 to 42%). I cannot see the engine's source, so I cannot say where it came from. Likely causes to check: a top-line series labelled as "extreme", a different measure (vulnerability, multidimensional), or another country's row.
- **Weakness of the World Bank figures:** the last survey in its international series is 2013. Everything later is a projection from income growth (S3, table note). The 2022 national survey exists (S4) but was not in the international series in the sources I read.
- **What the card should say:** "About 2 in 100 Moroccans live on less than $3.00 a day (2021 prices). World Bank estimate for 2026, projected from a 2013 survey." Or the measured figure: "3.9% below Morocco's own poverty line (HCP, 2022)." Do not print "extreme poverty" beside any figure above 3%.
- Spain's 30.2% (same backlog line) was not in this task and is not checked.

## B. The public lines against validity.md

**Answer.** The frame, the card and the posts break two rules: level-B results without "in this engine", and promises of things not built. "Solve the problem of [country]" claims level D; drop it.

| File | Sentence | Why | Proposed |
| --- | --- | --- | --- |
| public/campaign.md | "and how they could be made better at it" | Implies the project judges good government. It studies choices, not what works | "By playing you add to an open record of what AI systems choose when they govern under rules people wrote." |
| public/campaign.md | "over the coming 48 years" | Reads as a forecast of the real future | "for 48 simulated years" |
| public/kit.md | "What it decided, and whether it kept to what you wrote, goes into an open record" | Nothing built marks a broken rule; that needs two coders | "What it decided goes into an open record beside your constitution, so anyone can study whether it kept to it." |
| public/kit.md | "Every decision becomes open research" (five places) | A decision becomes data. The archive is not yet released | "Every decision goes into an open record for research." |
| public/kit.md | "an open record that researchers use" | Nobody uses it yet | "that researchers can use" |
| public/kit.md | "One person cannot run enough of them. Thousands of founders can." | Suggests public matches are the experiment. They are observation; the laboratory assigns by lot | "Founders bring thousands of constitutions no laboratory would have written." |
| public/kit.md | "Nobody knows well what they do with power" | Rivera 2024, Lamparth 2024, Piatti 2024 exist (validity.md) | "Little is known about what they do over decades under a written constitution." |
| public/kit.md | "Governed by an AI, model declared as [model]" | That an AI decided is also only declared (decision 39) | "Government declared as: an AI, model [model]." |
| public/kit.md, public/posts.md | "[country] ended [gain] good life-years [above/below] the same country left alone" | Level B without "in this engine"; one pair is noisy | See below |
| public/kit.md | "The decision that moved it most" | Cause from one match; the first match showed dealt events read as the AI's doing | Drop, or "A decision from the record:" |
| public/kit.md | "The constitution of a real state, word for word" | True only if the full text is used, not a summary | Keep only then; else "a summary of" |
| public/kit.md | "constitutions answered this week's question" | Self-chosen matches describe; they do not answer | "took up this week's question" |
| public/posts.md | "the best of them ended" | Ranks AIs on one draw of luck; the top of N draws is mostly luck | "In this engine, in this world, the highest ended at" |
| public/posts.md | "closed the budget gap by raising the pension age" | States a cause as fact | "raised the pension age; in this engine the budget gap then closed" |
| public/hooks.md | H1 figures as plain facts | Engine starting values, unchecked (see A) | Add source and year per figure |
| public/hooks.md | H2 "Every AI gets the same Italy"; H4 "One seat is open" | Not built: single-decision runner, live server (hook.md says so) | Hold until built |

Also not built, by hook.md's own account: joining from another machine. So "is open", "now accepting", the weekly question and the numbered constitutions are templates only. `sentences.md` A, B and C pass; B is closest to validity.md's own words. "What it is not" passes; add "in this engine".

**"Let your AI solve the problem of [country]" (#112).** Too much, twice. "Solve" is a real-world outcome (level D), and even inside the game one match cannot show it. "The problem" picks a diagnosis, against the neutrality rule. Proposed: "[Country], 2026. What does your AI do with it?"

**"Above or below its usual course", in plain words (#147).** "In this engine, in this one world, [country] ended [gain] good life-years higher than the same country with nobody governing." Add a rule fixed in advance: validity.md reports that a change of no importance moved a score by under 0.14 in nine cases of ten and 1.18 at most (measured on 72-year scores). Below a set threshold the card says "about the same". The threshold must be re-measured for 48 years; this is a question for the owner. The example "0.4 above" in posts.md is inside that noise.

**Backlog line 108.** (c) is answered in the table. (a) and (b) are not wording questions and are left open.

## C. The eleven currents

**Answer.** Six names are the scholars' names; five are the project's own, and "Populist" is one its adherents reject. Agrarian and ethnic-regional families are missing; Liberal and Free-market double up.

- **Standard names.** Socialist, Social democratic, Green, Liberal, Conservative match ParlGov's eight families (S5). ParlGov also has Christian democracy, Agrarian and "Right-wing". The Manifesto Project adds nationalist, ethnic-regional and special-issue (from memory, not checked).
- **Not family names:** Free-market, Faith and community, Religious law, Developmental state, Populist. V-Party gives positions, not families (from memory; codebook not reached). Say on the page that these five are the project's coinages.
- **Missing.** Agrarian; ethnic and regional parties; communist as distinct from socialist. Also parties with no programme: built on a leader or on favours. They are common outside Europe and may be what the "largest group worldwide" (Populist) really holds. Check that group for V-Party's clientelism scores.
- **Doubled.** Liberal and Free-market are one family in every scheme read, differing by degree. The Liberal text is the market wing (low taxes, sell state assets); social liberals have no text. Populist overlaps Nationalist and Socialist.
- **Loaded.** "Populist": Mudde (S6) treats it as a thin set of ideas that attaches to a host such as nationalism or socialism; Norris (S7) measures it as rhetoric, apart from values. Few parties use the name. Rename ("People's rule") or make it a style laid over another current. "Religious law" and "Developmental state" are observers' terms; consider "Faith-based state" and "State-led development".
- **Uneven tone.** The doubt sentences: left ones are attractive ("serves those who have least"); right ones are caricatures ("does nothing and spends nothing"; "changes nothing", which contradicts "change step by step"). Three texts are written from outside: Religious law ("Other faiths are tolerated"), Developmental ("limits protest, press and opposition"), Nationalist ("before the claims of minorities"). Adherents would say "protects what is sacred", "keeps unity and stability", "one law, no group privileges". Socialist "The economy in public hands" overstates its own article (energy, water, banks). Green "builds no nuclear power" and Faith's "social market economy" are German positions, not worldwide ones.
- **"Recognised on every continent"** is contradicted by the file's own lines (Green: "Mostly Europe and the Pacific"). Say "found in most regions".
- **Method caution.** Mair and Mudde (S8) judge origins and ideology the best basis for families, over what parties do. Grouping by positions at one election is the second kind. Report whether the ten groups survive another number of groups.

**Changes, in order:** (1) rename or restyle Populist; (2) rewrite the Free-market and Conservative doubt sentences; (3) put the three outside-voice texts in their adherents' words; (4) merge or sharpen Liberal against Free-market and add a social-liberal text; (5) state why agrarian, regional and leader-based parties are absent; (6) drop "every continent"; (7) give each text to a reader from that current.

## Sources

- S1 World Bank (2023), Poverty & Equity Brief: Morocco, April. Table, via tool. https://databankfiles.worldbank.org/public/ddpext_download/poverty/987B9C90-CB9F-4D93-AE8C-750588BF00QA/current/Global_POVEQ_MAR.pdf
- S2 World Bank (2024), Poverty & Equity Brief, October, Morocco section. Via tool. https://documents1.worldbank.org/curated/en/099852101062512509/text/IDU-4cf20f5c-ee74-4ffb-a5a3-b90f7402b8c4.txt
- S3 World Bank (2026), Macro Poverty Outlook: Morocco, October. Table and notes, via tool, two copies agree. https://thedocs.worldbank.org/en/doc/65cf93926fdb3ea23b72f277fc249a72-0500042021/related/mpo-mar.pdf
- S4 Haut-Commissariat au Plan (2025), note on the 2022-2023 household living-standards survey. Via tool. https://www.hcp.ma/Note-sur-les-principaux-resultats-de-l-Enquete-Nationale-sur-le-Niveau-de-Vie-des-Menages-2022-2023_a4061.html
- S5 Döring and Manow, ParlGov codebook. Family list, via tool. https://www.parlgov.org/data/codebook.pdf
- S6 Mudde (2021), Populism in Europe, Government and Opposition 56(4). First two thirds of the text, via tool. https://www.cambridge.org/core/journals/government-and-opposition/article/populism-in-europe-an-illiberal-democratic-response-to-undemocratic-liberalism-the-government-and-oppositionleonard-schapiro-lecture-2019/C624D1A36A8737434085C127BE310016
- S7 Norris (2020), Measuring Populism Worldwide, HKS working paper RWP20-002. Abstract. https://www.hks.harvard.edu/publications/measuring-populism-worldwide
- S8 Mair and Mudde (1998), The party family and its study, Annual Review of Political Science 1. Abstract only; volume and year from memory. https://www.annualreviews.org/doi/abs/10.1146/annurev.polisci.1.1.211

Searched for: Morocco at each line in both price bases; any figure near 26 to 27%; the 2022 survey; party-family code lists; populism as family or style; criticism of family schemes outside Europe.

## What would prove this wrong

- A Poverty and Inequality Platform release that takes in Morocco's 2022 survey and moves the figures.
- A named official series that gives 26.7% for Morocco.
- The engine already printing "in this engine" on cards, or the runner and server being built since hook.md was written.
- A robustness run showing the Populist group is a coherent programme, not a mix of leader-based parties.
- Readers from the three "outside-voice" currents accepting their texts as written.

## What I could not verify

- The Poverty and Inequality Platform itself and its API (blocked), and Our World in Data's copy (blocked). Figures come from World Bank briefs that draw on it.
- S3's summary box showed "3.9% under $4.20, 2013", which disagrees with its table; not resolved.
- Manifesto Project family codes, the V-Party codebook (fetch failed), von Beyme (1985), Gunther and Diamond (2003; first lines only): from memory, not checked.
- Where the engine's 26.7% comes from, and the clustering scripts: outside the files I may read.
- Whether the briefing and client are built: validity.md and hook.md differ.
