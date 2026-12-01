# Sensitivity screening: the plan, written before the full run

1 December 2026 · research session · asked for by the owner ("rank parameters by effect on good life-years; for the ten that matter most, check the cited study from its tables")

The method is in the head of `morris_run.py`. This file holds what had to be fixed before any result was seen, so that the ranking cannot be bent towards the sources that are easy to check.

## What is run

- 164 factors: 149 parameters that vary on their own, and 15 groups of coefficients that were estimated together and move together.
- One pilot trajectory first (number 900, one seed, not used in the result). It set two things, and both are written here before the full run:
  1. **Timing.** With the starting state built once and copied (checked to give the same worlds), a trajectory of 169 parameter sets, two seeds, two worlds each, takes about six minutes on this machine's two cores.
  2. **Luck.** The pilot showed two things. A step of a thousandth of the scale changed nothing at all in five cases of six: the engine is not thrown off by tiny changes, so the "nudge" cannot serve as a line between effect and luck. And the same parameters with another seed moved the level by up to 0.75 good life-years and the gain by up to 0.18, as much as the largest steps did. One seed per parameter set is therefore not enough. **The full run uses two seeds per parameter set and keeps them apart**, so that luck is measured for every step.
- The full run: trajectories 0 upwards. **It stops at ten.** (Fixed on 1 December at 08:17, when two trajectories had finished and none had been read: the source check has to wait for the ranking, so "when the rest of the work is done" would have let the results decide when to stop. Ten trajectories of 169 sets with two seeds are 6,760 worlds.)

## The two outputs

1. **Level**: good life-years under the usual course, mean over 195 countries and 72 years.
2. **Gain**: good life-years with the probe programme minus the usual course, mean over the same.

Both are also kept per country. The country mean is the ranking output, because luck in single countries is large (`docs/reports/usual-course-2026-11.md`).

## What counts as "matters"

Changed after the pilot and before the full run, for the reason given above.

For every step there are two seeds. The step's effect is their mean; half their difference is luck. A factor matters on an output if either holds, with the false discovery rate over the 164 factors held at 5% (Benjamini and Hochberg):

1. **Its direction is steady**: the mean of its signed step effects over the trajectories differs from zero (t-test).
2. **Its size is beyond luck**: its mu* is above the 95th percentile of what its own measured luck gives when nothing else is at work (simulated from the seed differences of that factor).

Factors that pass neither are reported as "not told apart from luck at this size of run", never as "no effect". A factor whose every step changes nothing is reported as "no effect in these worlds".

## The rule for choosing the ten

1. Rank the factors that matter, on gain and on level separately, by mu*.
2. Go down the two lists in turn, gain first (decision 80 ranks governments by gain), taking the next factor not yet taken.
3. A factor counts towards the ten only if its evidence text names at least one outside study. For a group of coefficients estimated on the project's own panel, the outside studies are those its evidence names as the origin of its predictors or of its form.
4. A factor with no outside study (a design choice, or an estimate that cites only the project's own panel) is listed in the report with its rank and grade. For an own-panel estimate the check is to run the project's estimation script again and compare; that is done for those that rank above the tenth chosen factor.
5. Stop at ten factors. For each: the study that carries the number is checked from its tables or text; other studies named beside it are checked for existence only, unless already checked.
6. Studies checked from abstracts in batch 1 are not skipped: this check is from tables.

## What would prove the ranking wrong

- The ranking changes when the trajectories are split in two halves (reported: the overlap of the two top tens).
- A factor's mu* is no larger than the nudge yardstick, yet it was ranked.
- The probe programme decides the gain ranking: reported is how the gain ranking differs between trajectories, each of which has its own programme.
- An error in the mapping from factor to parameter values: tested by checking that a step changes exactly one factor's values and nothing else.
