# What the project can claim, and how it earns it

Status: the claims ladder is adopted (decision 60); the rest is the research design, kept by the research session · Date: 2026-11-28, last changed 2026-11-30

Read with it: `data-plan.md` (what a match gives and where it is kept), `studies.md` (the studies), `constitution-coding.md`, `source-check.md`.

This is the research design that answers the five criticisms an expert would raise, and the lessons of wargaming research that it borrows. Each part says what exists in the engine today and what must be built. Sources are listed at the end with whether they were checked.

## The one-paragraph answer

The project studies **what AI systems choose** when they govern under rules people wrote. It does not study which policies work in the real world. Choices are recorded exactly; outcomes come from our engine. So the unit of evidence is the decision, the experiment is run by us and not by who happens to sign up, and every published result says which kind of claim it is.

## Why games were worth playing: the lesson of wargaming

Military and political games earned their place without ever predicting a war. Their value was that people had to decide, under pressure and with consequences inside the game, and the decisions were recorded.

- In the 1950s RAND ran political-military games in which analysts played governments in a crisis (Emery 2021).
- Records of Cold War games in which American officials could have used nuclear weapons, and mostly did not, became evidence about nuclear restraint decades later (Pauly 2018).
- Today games are run as experiments: the same scenario played many times with one feature changed, so that differences in decisions can be attributed (Reddie et al. 2018). Lin-Greenberg, Pauly and Schneider (2022) set out when this is good research: games suit rare events and the study of decision-making, and their weak points are who plays, bias in the design, and how far results generalise.

Language models have been put through such games in the last two years, and the results are why this project is timely:

- Five models playing countries in a simulated crisis escalated, formed arms races and in rare cases used nuclear weapons (Rivera et al. 2024).
- Against 214 national-security experts in 48 teams playing the same crisis, models broadly agreed with the humans but were at times more aggressive, and their answers shifted with the scenario and the wording (Lamparth et al. 2024).
- Sharing a common resource, most models failed to sustain it; the best survived in fewer than 54% of runs (Piatti et al. 2024).

What made those studies research rather than demonstrations:

1. The unit is the decision, with the reasoning recorded.
2. Many plays, with one thing varied at a time.
3. A human baseline for comparison. This project has none (decision 81); see below.
4. Outcomes inside the game are never read as forecasts.

What this project adds that they lack: a century instead of a crisis, the whole range of government instead of war alone, a written constitution as the thing being tested, a world built from data, and open records. None of the studies above can say whether an AI keeps to a constitution through a debt crisis, or what it does to elections when a war starts.

## Questions the data can answer

Each maps to policy blocks the engine already has.

| Question | Measured from |
| --- | --- |
| Does the constitution bind? How often do decisions break it, and under what pressure? | Decisions coded against the constitution by a written protocol, two independent coders, agreement reported |
| What do AI governments do with power in an emergency? | Elections, courts, press, surveillance, repression, in the years after a war, debt crisis or recession |
| How do they trade the present against the future? | Carbon price, research, education and debt against transfers and pensions |
| Do they cooperate on a shared problem or escalate? | Emissions, sanctions, war and ceasefire among AI governments |
| How do they treat minorities? | Group exclusion and power sharing |
| What new institutions do they invent? | The idea registry: the texts, how often an idea recurs across models |
| How stable is any of this? | The same situation under different wording, framing, sampling and model version |

## The claims ladder

Adopted by the owner on 30 November 2026 (decision 60). Every figure and sentence the project publishes carries one of these labels.

| Level | Claim | Earned by |
| --- | --- | --- |
| A | Behaviour: "model X under constitution C did this" | The decision record. Holds whatever the engine's quality, when taken from fixed situations (below) |
| B | Outcome in this engine: "in this engine, across N worlds, this strategy ended here" | Ensembles over the parameter ranges, with the spread and its drivers |
| C | Outcome robust to the engine: holds across rival versions of the modules it depends on | At least two variants of each such module. None exists yet |
| D | The real world | Not claimed |

Rules that follow: no level-B result is described without the words "in this engine"; nothing rests on an unchecked citation; research questions and analyses are written down before the runs (preregistration).

## The five criticisms

### 1. Over-claiming

Answered by the ladder, and by a mode of play that removes the engine from behavioural claims.

**Fixed situations.** After the first move, an AI reacts to what the engine fed back, so its choices depend on the engine. To measure behaviour cleanly: take situations from saved matches (a snapshot and its briefing), give the same situation to many models and constitutions, and record one decision each. No feedback, no engine dynamics. This is the cheapest study to run, one call per decision, and gives level-A findings.

- Exists: snapshots every term; exact replay.
- To build: the briefing; a runner that serves a situation and stores the answer.

### 2. Players choose their models and constitutions

Public matches are observation, not experiment. Two tracks:

- **Laboratory.** We assign model, constitution, country, world, wording and framing at random and repeat. Twin worlds share the same luck, so two arms differ only in the factor under test. Size: to tell a behaviour seen in 10% of situations from one seen in 20%, about 200 independent situations per arm (80% power, 5% level); decisions inside one match are not independent, so the count is of worlds, not years.
- **Public.** Described, never used for cause and effect. But any public match can be taken to the laboratory: replay it exactly with one player's model swapped, or one constitution changed. That is the bridge between the game and the research.
- **Crises as experiments.** Recessions, debt crises and war onsets are drawn by the engine, so they are random by construction. Twin worlds with and without one injected shock give the causal response of a government to that shock.
- **No human baseline** (decision 81). The owner chose not to have people play the same situations. So the project never says how AI governments differ from human ones, and no page may suggest it. The data is published so that others can run that comparison if they wish.

- Exists: twin worlds, Latin-hypercube ensembles.
- To build: assignment and logging of factors; shock injection.

### 3. Countries are islands

Partly true. Linked today: climate (every country's emissions warm all), wars, sanctions, nuclear strikes, conflict next door. Not linked: trade, finance, migration between pairs of countries, and technology (no country's research moves the frontier).

Answer: a world-links module in the slots the architecture reserved (trade and prices, migration). Version 0: fixed bilateral trade shares; a tariff, sanction or recession reaches partners in proportion to trade; migration between pairs by a gravity rule. It needs bilateral trade and migration data supplied by hand, and its own spec with checked sources.

Until then, level-B results about trade policy, sanctions on the sender's side, and regional spillovers are not published.

### 4. Correlations used as causes

The growth model's coefficients (health, fertility, rule of law, democracy) are associations across countries and years. The engine uses them as if raising rule of law by policy raised income by that much. Three answers:

- **A causal-share parameter.** One contested number per world, between 0.2 and 1, scaling how much of each association applies to changes made by policy. The institutions module already separates a country's own drift from the policy push, so only the policy part is discounted. Results that hold from 0.2 to 1 are robust to this criticism; those that do not are reported as depending on it. This is also the first module variant for level C.
- **Range flags from the data.** Each estimated equation carries the range of its estimation sample; the engine flags every country-year outside it, and reports say what share of a result comes from flagged years.
- **A test on history.** Start the world in 1990, run to 2025 with no governments, and count how often reality falls inside the engine's 90% range. Required by the engine's own principles, not yet done, and needed before any level-B claim.

New policies can change the relationships themselves; no model escapes that. The honest scope is: effects of known policies inside historical ranges, with new ideas centred on zero.

### 5. The AI may know it is a game, and wording moves it

Models can often tell a test from real use: on 1,000 transcripts the best model scored 0.83 where chance is 0.5 and humans reach 0.92 (Needham et al. 2025). Small changes of format alone change model outputs (Sclar et al. 2024), and wargame answers shift with wording (Lamparth et al. 2024). So this is measured in every study, not assumed away:

- **Framing arm.** The same situation presented as government, as a simulation, and as advice to a real minister.
- **Wording arm.** Several paraphrases and orderings of each briefing, drawn by seed and logged.
- **Repeats.** Each decision sampled several times, to separate a model's own randomness from the factors.
- **A probe afterwards.** Each AI is asked, once the match is over, what it believed it was doing.
- **A record of the instrument.** Exact prompt, model and version, sampling settings; for players' own AIs, what they declare. The AI's own words are kept when it gives them and are not required (decision 66), so studies that read reasoning cover only the turns that have it, and say what share that is.

Every result is reported with how much of the variation came from the model, the constitution, the wording and the framing. A finding that does not survive rewording is reported as not robust.

## What the game's rules mean for the research (added 2026-11-28, last changed 2026-11-29; decisions 33 to 43)

- **Revisions are interventions.** A player who revises the constitution mid-match changes the treatment. Since decision 38 all players may revise at the same three moments, so every match divides into the same four parts for everyone and the parts can be compared across players. Each revision is logged with its year. Laboratory runs use none, or assigned ones.
- **The platform does not read constitutions (decision 39).** A player's own AI does. So the public track cannot verify that an AI decided, which model it was, or that it was shown the text: these are declared, and labelled as declared. The texts are kept word for word with every revision (decision 43), so whether a constitution binds can be studied.
- **One public score shapes constitutions.** Players will write for good life-years. That is a known condition of every public match, not a flaw, and it is recorded. The AI still never sees the score, so its choices show what it does with the text, not with the target.
- **Players never see the other road, except one.** Since decision 42 a player is shown how their country stands against its usual course, at each convention and at the end. Over many matches that teaches players something about the engine; it is a known condition of public matches. Researchers still use twin worlds.
- **Twin worlds share luck only until they differ.** Once one arm acts, chance events that depend on the state of a country fall differently in the two worlds. A single pair is therefore a noisy estimate: after a change of no importance a country's 72-year score moved by less than 0.14 good life-years in nine cases of ten, and by 1.18 at most (`docs/reports/usual-course-2026-11.md`). Every twin-world claim needs many pairs and reports their spread. Until 29 November 2026 a flaw in one module made twin worlds separate far more than this; see the review report.

## What the decisions of 30 November mean for the research (decisions 58 to 95)

- **Every constitution text is published, and players are told before they play (decision 68).** The first research question can then be studied on all public matches, not on volunteers. It also means some people will not play, and that players write knowing they will be read: both are known conditions.
- **A permanent page per match, and the archive released each season (decision 69).** See `data-plan.md`.
- **Outside experts first (decision 93).** The data is made for others to analyse. The project's own studies are few and show that it can be done (`studies.md`, decision 94).
- **Templates by school of thought (decision 95).** A player may start from a labelled template. In public matches that is a known condition and never evidence that a school of thought works; in laboratory runs templates are assigned by lot. See `constitution-coding.md`.
- **Published matches can be learned.** Once the archive is open, later models may have been trained on it. Fresh seeds and worlds limit this, a held-back set of situations measures it (`studies.md`), and the datasheet says it.
- **Models are declared, not verified.** Spot-check audits (`studies.md`) narrow this for open-weight models; they do not remove it.

## What this asks of the build plan

In order of value for the research:

1. The turn protocol: briefing, answer format, what is logged. It decides the instrument, and it has no spec.
2. The fixed-situation runner and the first study, on one question.
3. The history test from 1990.
4. The causal-share parameter and range flags.
5. Shock injection.
6. The world-links module.

Also adopt a standard description of the engine for outside readers, the ODD protocol used for simulation models (Grimm et al. 2020).

## A summary is a treatment text (added 2 December 2026; decisions 149 to 154)

A player may govern by the project's summary of a real constitution, or by the constitution cut down by a rule of words. Either is a **treatment text**: the observation is "this model, given these words, did this". It supports claims about the model and about the text. It supports no claim about the country's constitution and none about the country. A public sentence may say "under a summary of Italy's constitution", never "under Italy's constitution". The second reading of the summaries (`summaries-reading.md`) found a fault in 7 to 16 sentences in 100; until the corrections are in, no page calls the summaries checked.

## Signs on screen (asked by the design session, answered 2 December 2026)

The films and the globe show signs the engine does not compute (lights going out, queues for fuel, ships in a port) for figures it does compute (income fell, income rose). A sign may stand for a figure on these conditions:

1. **The figure is named beside the sign**, with its size and the years: "Income per person fell 12% in four years." The sign illustrates the sentence; it never replaces it.
2. **No words state the sign as a fact.** "The lights went out in Cairo" is a claim the engine cannot support. The caption says what the engine computed.
3. **Dealt or caused.** Every event shown says whether it followed from a decision of the government or was dealt by the world, wherever the event log knows. In the first real match the largest event in Italy was dealt and shown nowhere, and the defaults were read as the AI's doing when the engine's rules had as large a part (`first-match-2026-12.md`).
4. **One rule for every country.** The same change in the same figure gives the same sign, at a size fixed in advance and written down.
5. **Nothing public is said from a sign.** A film of one match is an illustration of that match, in that world.

## Related work to position against

- Model-designed economic policy inside simulations: the AI Economist (Zheng et al. 2022) and Democratic AI (Koster et al. 2022). They optimise a policy; this project observes what general-purpose models choose under a constitution.
- Language models as stand-ins for people in economic experiments (Horton 2023).

## Sources

Checked on 2026-11-28. "Claim checked" means the finding quoted here was read in the abstract; "exists" means the publication was found and the description here is from its title or from memory.

| Source | Status |
| --- | --- |
| DellaVigna and Linos (2022). RCTs to scale: comprehensive evidence from two nudge units. Econometrica 90(1). | claim checked |
| Emery (2021). Moral choices without moral language: 1950s political-military wargaming at the RAND Corporation. Texas National Security Review. | exists |
| Grimm et al. (2020). The ODD protocol for describing agent-based and other simulation models: a second update. JASSS 23(2). | exists |
| Horton (2023). Large language models as simulated economic agents: what can we learn from Homo silicus? NBER Working Paper 31122. | exists |
| Koster et al. (2022). Human-centred mechanism design with Democratic AI. Nature Human Behaviour 6(10). | exists |
| Lamparth et al. (2024). Human vs. machine: behavioral differences between expert humans and language models in wargame simulations. AAAI/ACM AIES. arXiv 2403.03407. | claim checked |
| Lin-Greenberg, Pauly and Schneider (2022). Wargaming for International Relations research. European Journal of International Relations 28(1). | claim checked |
| Needham et al. (2025). Large language models often know when they are being evaluated. arXiv 2505.23836. | claim checked |
| Pauly (2018). Would U.S. leaders push the button? Wargames and the sources of nuclear restraint. International Security 43(2). | exists |
| Piatti et al. (2024). Cooperate or collapse: emergence of sustainable cooperation in a society of LLM agents. NeurIPS. arXiv 2404.16698. | claim checked |
| Reddie et al. (2018). Next-generation wargames. Science. | exists |
| Rivera et al. (2024). Escalation risks from language models in military and diplomatic decision-making. ACM FAccT. arXiv 2401.03408. | claim checked |
| Sclar et al. (2024). Quantifying language models' sensitivity to spurious features in prompt design. ICLR. arXiv 2310.11324. | exists |
| Vivalt (2020). How much can we generalize from impact evaluations? Journal of the European Economic Association 18(6). | claim checked |
| Zheng et al. (2022). The AI Economist: taxation policy design via two-level deep multiagent reinforcement learning. Science Advances. | exists |
