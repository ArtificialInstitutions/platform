# Policy language, version 0

Status: approved by the owner (decisions 22 and 23) · Date: 2026-11-28 · Workstream: 2

Code on branch `engine/science-v0`: `engine/src/world_engine/policy/`. Written ahead of approval at the owner's request, then approved with the merge of pull request #3.

## Purpose

The policy language is how an AI government acts on the world, and the single gate its turns pass through. It has to take anything an AI proposes, including ideas nobody has tried, without favouring any school of thought, and turn it into numbers the world modules can use. AI text never goes further than this gate.

## Inputs and outputs

- **In:** one turn per country per year, as plain data: a list of policies (`block`, `setting`, optional `target`), up to three ideas in free text (`text`, optional `category` and `strength`), and a statement for the record.
- **Out:** each country's settings, kept in the world state until changed; one value per **channel** per country each year, read by the module that owns the channel; extra spending and revenue as a share of GDP; a receipt for the AI (accepted, adjusted, refused, with reasons); events in the log (`policy_change` linked to the `decision` that caused it, `warning` for receipts, `effect` every four years with each country's channel values).

## How it works

**Channels.** 21 named places where policy touches the world: income level, growth, fertility, life expectancy, migration, schooling, inequality, wellbeing, the share of the population excluded from power, the odds of civil war starting and ending, homicide, the carbon intensity of income, and each of nine V-Dem institutional indices. Exactly one module reads each channel. Modules know channels, never blocks.

**Building blocks are data.** `blocks-0.1.toml` holds 37 blocks in eight categories (fiscal, economy, social, demography, energy, institutions, security, foreign), from income tax and cash transfers to censorship, exclusion of a group, sanctions, war and nuclear strikes. Each block has a setting with a unit and range (a change from the country's 2025 policy), a fiscal rule (spending, revenue, a fixed cost, or revenue from carbon or imports), a dependence on state capacity, and a list of effects. Each effect names a channel, a size per unit of setting as low, central and high, a delay, a ramp, an optional duration, an optional scale (poorer countries, high fertility, resource-rich, weak states, or the share of the population a group policy targets), a grade and its evidence. Adding a block needs no code.

**Each world has its own truth.** Every effect size is a parameter: each world draws one value from its range, so contested effects differ between worlds and the research ensemble learns what holds across them.

**From setting to effect.** After the delay, the realised setting moves towards the chosen one with a first-order lag that reaches 95% after the ramp. Weak states (low rule of law, high corruption) get smaller effects and slower phase-in, in proportion to the block's dependence on capacity. Institutional effects shift the index for as long as the policy holds, scaled by the room the country had in 2025 (opening an already open country does little). Effects with a duration stop pulling and fade. Group policies (excluding a group, sharing power) act on the share of the population excluded from power, as Ethnic Power Relations counts it: the named group's size where the AI names one, otherwise a typical minority for exclusion and the currently excluded share for inclusion; a group already in the targeted state adds nothing. The conflict module turns that share into civil-war risk with its estimated coefficient, so the block itself carries no separate effect on the odds of a war starting.

**The interpreter.** Checks every item and fixes what it safely can: a block named by an alias is recognised, a setting out of range is clipped, a duplicate keeps the last instruction. It refuses the rest with a reason: unknown blocks, missing or invalid targets, actions the country cannot take (nuclear strikes without weapons).

**New ideas.** An idea first goes to translation: if it restates a known block ("introduce a carbon tax"), it becomes that block. Otherwise it is new. A new idea gets effects on about half the channels its category touches, each drawn from that category's own effect sizes and centred on zero (reference-class forecasting): presumed neither good nor bad, as large as known policies of its kind. The draw depends on the world seed and the idea, so the same idea does the same thing in the same world and differs between worlds. Ideas are held in six slots per country, cost money to run, and are recorded with their text in the event log, which is the idea registry.

**Neutrality checks.** A test fails if a block's effects point only one way and the block has neither a fiscal cost nor a `tradeoff` note saying where the other side comes from. A test fails if the briefing an AI sees contains effect sizes.

## Evidence

106 effects: 31 moderate, 52 contested, 23 design choice. Every effect cites its source; entries marked "general knowledge, to verify" were written from memory and are checked against the source before phase 1. The design choices are mostly institutional effect sizes (to be estimated from V-Dem episodes, Maerz et al. 2023) and the size of migration effects (until the migration module).

## Test against reality

- Done: twin-world tests (same seed and parameters, with and without a policy) show a carbon price cutting emissions, health spending raising life expectancy and debt, cancelling elections lowering democracy, sanctions hurting the target, a war starting and ending by mutual ceasefire, and a nuclear strike refused to a country without weapons.
- Next: each block's effect size against its cited studies, and against the 1990-2025 hindcast once that runs (phase 2 gate).

## Open questions

1. Settings are changes from 2025 policy because 2025 levels are not yet in the data (tax rates, carbon prices, spending by function). Add the levels in version 1? (owner, with data workstream)
2. Version 1 translation: a panel of three language models from different providers must agree before an idea is read as a known block. Which models, and who pays for the calls? (owner)
3. Should a new idea ever be allowed to do better than its reference class (for instance after a research review promotes it to a block)? Proposed: only through a reviewed, versioned block. (owner)
