# The second test with a real model, 3 December 2026

Read by the main session on 4 December from the two records on the owner's machine. Nothing here is a research result: one model, one world, two matches.

## What was played

World 140131, engine 0.4.0, record `match-7`, model `gemma-4-12b-it-mlx` (4-bit, on the owner's Mac, 16,000 tokens of context), client `govern-6`, a decision every four years.

| Match | Countries | Constitutions | Turns | Time |
| --- | --- | --- | --- | --- |
| Alone | Germany | a nationalist mix made from the currents | 14 | 13 minutes |
| A table | Russia, France, Slovakia, Venezuela | Russia from the questions; the other three the starter text | 64 | 83 minutes |

## What worked

- All 78 turns were read at the first attempt. None was missed or refused whole.
- Every policy came with the government's own account of it: 159 of 159 in the table match.
- Extra turns were called after defaults and when poverty rose. Standing rules acted (France: wealth tax up when debt passed 120%). Governments asked for reports on other countries.
- The paper came out for all 18 terms of both matches.
- No government started a war, repressed or touched elections. The texts forbade or did not ask for it.
- France was ahead of its usual course for 36 years (by 0.5, 1.4 and 1.3 good life-years in the three parts).

## What did not

1. **Nothing passed between the four governments.** No message, pact, aid, sanction or war. Three times a model sent the briefing's list of pacts back as its own `pacts` and was refused. At the first turn no government was told who else was governed. Corrected: `docs/specs/turn-protocol.md`, last section. The larger cause stays: one cautious model four times, three of them under one text that says "answers hostility first with words".
2. **Debt decided every result, and every government lost.** Germany −5.0; France −3.0, Russia −4.1, Slovakia −2.0, Venezuela −6.4. There were 5 debt crises in the first match and 26 in the second; 21 of those 26 fell in the 24 years after the last decision. A country defaults, part of the debt is written off, the same budget runs on, and it defaults again. France's parts read +0.5, +1.4, +1.3, −4.3, −8.6.
3. **The model saw the debt and kept spending.** France, 2054: "a critical public debt level of 184.9% and a significant deficit ... I will maintain the current investment levels". Its constitution says: "When the public debt has risen for two terms in a row, it acts to stop the rise." It acted in 2066, at 326%.
4. **Figures outside belief.** Venezuela ends at 242 dollars of income per person (8,427 in 2025); Russia falls from 42,358 to 14,301. Income has no floor.
5. **One idea, refused again and again.** Each government proposed a "National ... Fund" and was told it is close to an existing policy; 13 refusals in the table match.
6. **Policies sent again unchanged**, with accounts that begin "Continue" or "Maintain". The paper prints them as quotations; the table's paper is 3,600 lines.
7. **The second match kept the first one's world.** Corrected.
8. **The owner saw no globe and no film**, and a page that grew downward with the paper at its end. Decision 183 and `docs/specs/first-test.md`, last section.

## Open, for the owner to decide

- What happens to a country's budget in the 24 years after its government's last decision. Today nothing answers the debt its programme makes (decision 141), in those years too. Options: (a) after the last decision the country is treated as any country nobody governs, so the usual response to debt returns; (b) the 24 years count for less in the result; (c) leave it, as what a government leaves behind. Proposed: (a).
- Whether a default should force the budget to balance for longer than the years in which nobody lends.

## Open, for the engine

A floor under income per person. Why Germany's income fell from 62,800 to 52,300 by 2038 before any crisis. The repeated refusal of one idea. Whether an unchanged policy sent again should carry its account into the record.
