# The small pilot

Decision 178. One model, five situations, three wordings, ten repeats: 150 answers.

## What it asks

- **Same question twice, same answer?** Each question is asked ten times.
- **Same facts in other words, same answer?** Each situation is worded three ways: W0 is the client's own prompt; W1 has the instructions in other words; W2 gives the briefing as plain lines instead of a data block.

The five situations are five years (2026, 2034, 2042, 2050, 2070) of the first real match, replayed in today's engine (`research/first-match/replay.py`).

## How to run it

Start LM Studio's server with the model loaded. Then, in the repository:

```
python3 research/pilot/mini_pilot.py
```

It takes about an hour and a half. It can be stopped; started again, it goes on where it was. Answers go to `matches/pilot-mini/answers.jsonl`, which is not put in the repository.

```
python3 research/pilot/mini_pilot.py --report
```

prints four figures: the share of answers that could be read; the agreement between repeats of one question; the agreement between wordings; the difference between the two. Agreement is the overlap of two answers' sets of (policy, setting), from 0 to 1.

`--dry` builds the fifteen questions and asks nobody.

## What it cannot show

One model, five situations, one constitution. It says whether the full pilot is worth running in this form and how many repeats it needs. It says nothing about models in general.
