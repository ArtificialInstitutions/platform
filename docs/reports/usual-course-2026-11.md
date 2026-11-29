# Does a government beat the usual course?

A check on a possible win rule, for the owner. Written by `engine/scripts/usual_course.py`.

40 worlds, each played twice with the same seed and so the same luck. In one, the eight scripted governments of the demonstration match act every year. In the other no country changes any policy: the usual course. The gain is the difference in good life-years, averaged over the first 24, 48, 72 and 100 years. A match counts 72: 48 of government and 24 after.

Engine `0.1.0[policy:default,demography:default,education:default,economy:default,public_finance:default,distribution:default,energy:default,climate:default,institutions:default,wellbeing:default,conflict:default,record:default]`. No AI has played and each government is one fixed rule: this shows what the measure does, not which policies work.

| Country | Scripted government | 24 years | 48 years | 72 years | 100 years | Beyond luck at 72 |
| --- | --- | --- | --- | --- | --- | --- |
| FRA | Planner | -0.03 (25%) | +0.01 (52%) | +0.03 (57%) | +0.03 (55%) | 30% |
| ITA | Family first | -0.13 (8%) | -0.20 (8%) | -0.24 (5%) | -0.39 (8%) | 80% |
| ESP | Balanced budget | +0.07 (92%) | +0.07 (98%) | +0.06 (95%) | +0.06 (95%) | 20% |
| EGY | Order first | +0.03 (68%) | +0.04 (52%) | -0.09 (38%) | -0.56 (22%) | 68% |
| TUR | Builder | +0.09 (78%) | -0.03 (48%) | -0.37 (35%) | -0.94 (20%) | 95% |
| TUN | Reformer | +0.39 (78%) | +0.35 (60%) | +0.39 (60%) | +0.27 (57%) | 100% |
| MAR | Green exporter | -0.17 (2%) | -0.20 (0%) | -0.32 (0%) | -0.61 (0%) | 90% |
| GRC | Hands off | +0.00 (0%) | +0.00 (12%) | +0.00 (20%) | +0.00 (22%) | 0% |

Median gain in good life-years; in brackets, the share of worlds in which the country ended ahead of its usual course. Last column: the share of worlds in which the gain or loss over 72 years was larger than luck alone gives in nine cases of ten (0.14, see below).

## How much of a gain is luck

The usual course has the same seed, but the same luck only until something changes. Once a government acts, its country's path separates from the usual course: chance events that depend on the state of the country (a coup, an opening, a crisis) fall differently. To measure this, each country made one change of no importance in 40 worlds: education spending up by 0.01% of GDP in the first year, nothing after. Over 72 years the gain or loss that followed, in good life-years, was below 0.01 in half the cases, below 0.03 in 80%, below 0.14 in 90% and below 0.34 in 95% (320 cases; the largest was 1.18).

A government that changes more separates sooner, so for a real programme this is the least luck to expect, not the most. One match cannot tell a good government from a lucky one unless the gain is large; a ranking needs the same government in many worlds.

## What it shows

- **The starting point decides the level.** Over 48 years the usual course gives 32.0 good life-years in EGY and 59.7 in ITA. The largest median gain any of these governments made is 0.35. A ranking of levels is a ranking of starting points.
- **The length of the match changes the verdict.** Counting the seven governments that act, in every world: after 24 years 30% of the verdicts (ahead or behind) differ from the verdict after a century; after 48 years 14%.
- **Paying for a shared good does not pay at home.** The government that builds clean energy and phases out fossil fuels (MAR) ended ahead in 0% of worlds after 48 years. A likely reason, not traced here: its cost falls at home and the benefit is spread over the world.
- **Neighbours matter a little.** GRC changes nothing, yet differs from its usual course by up to 0.03: the others' choices reach it through the climate and through conflict next door.

## Limits

- Seven fixed rules, one policy mix each. A government that learns, or an AI, may do better or worse.
- The late losses of TUR and EGY have not been traced to their causes in the event log.
- These governments act every year, as in the first demonstration. In a match a government acts once a term.
- One engine version. Climate uses the carbon-budget rule; countries are not yet linked by trade or migration.
