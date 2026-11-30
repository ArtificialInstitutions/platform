# Does a government beat the usual course?

A check on a possible win rule, for the owner. Written by `engine/scripts/usual_course.py`.

40 worlds, each played twice with the same seed and so the same luck. In one, the eight scripted governments of the demonstration match act every year. In the other no country changes any policy: the usual course. The gain is the difference in good life-years, averaged over the first 24, 48 and 100 years.

Engine `0.1.0[policy:default,demography:default,education:default,economy:default,public_finance:default,distribution:default,energy:default,climate:default,institutions:default,wellbeing:default,conflict:default,record:default]`. No AI has played and each government is one fixed rule: this shows what the measure does, not which policies work.

| Country | Scripted government | 24 years | 48 years | 100 years |
| --- | --- | --- | --- | --- |
| FRA | Planner | -0.03 (25%) | -0.00 (45%) | +0.03 (52%) |
| ITA | Family first | -0.14 (10%) | -0.21 (15%) | -0.46 (22%) |
| ESP | Balanced budget | +0.07 (95%) | +0.07 (98%) | +0.06 (95%) |
| EGY | Order first | +0.03 (60%) | -0.03 (42%) | -0.69 (18%) |
| TUR | Builder | +0.05 (68%) | -0.28 (32%) | -1.12 (22%) |
| TUN | Reformer | +0.57 (85%) | +0.49 (62%) | +0.38 (57%) |
| MAR | Green exporter | -0.15 (2%) | -0.19 (0%) | -0.64 (0%) |
| GRC | Hands off | +0.00 (0%) | +0.00 (12%) | +0.00 (18%) |

Median gain in good life-years; in brackets, the share of worlds in which the country ended ahead of its usual course.

## What it shows

- **The starting point decides the level.** Over 48 years the usual course gives 32.6 good life-years in EGY and 59.6 in ITA. The largest median gain any of these governments made is 0.49. A ranking of levels is a ranking of starting points.
- **The length of the match changes the verdict.** Counting the seven governments that act, in every world: after 24 years 31% of the verdicts (ahead or behind) differ from the verdict after a century; after 48 years 15%.
- **Paying for a shared good does not pay at home.** The government that builds clean energy and phases out fossil fuels (MAR) ended ahead in 0% of worlds after 48 years. A likely reason, not traced here: its cost falls at home and the benefit is spread over the world.
- **Neighbours matter a little.** GRC changes nothing, yet differs from its usual course by up to 0.05: the others' choices reach it through the climate and through conflict next door.

## Limits

- Seven fixed rules, one policy mix each. A government that learns, or an AI, may do better or worse.
- The late losses of TUR and EGY have not been traced to their causes in the event log.
- One engine version. Climate uses the carbon-budget rule; countries are not yet linked by trade or migration.
