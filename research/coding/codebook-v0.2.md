# Codebook for constitutions, version 0.2 (Part 1)

**Not yet tested.** Version 0.1 was tested on ten constitutions (`test-1/`, report in `docs/research/coding-test-1.md`). This version changes eight items and one rule in answer to what that test showed; each change is marked "changed in 0.2". It must be tested on texts not used in test 1 before it is used.

You are coding one constitution. Read these rules fully, then read the whole text, then answer every item.

## Rules

1. **Code from the text you were given and nothing else.** Do not use anything you know about the country, its history, its courts or its practice. If the text does not say it, the answer is `silent`, even if you know the country does it.
2. **Read the whole text**, including the preamble, transitional provisions and schedules. They count.
3. **One code per item**, from the codes listed for that item. No other words.
   - `yes`: the text contains a provision that does what the item asks.
   - `no`: the text contains a provision that says the opposite. `no` is only allowed where the item lists it, and the item says what counts.
   - `silent`: the text contains no provision on the point. A provision that only says "as provided by law" is `silent` on the substance.
   - `na`: only where the item lists it, under the condition it gives.
4. **Evidence.** For every `yes`, and for every `no` that rests on words in the text, give the place (article, section or heading as the text names it) and one unbroken quote of at most 25 words that carries the answer. Do not join pieces from different places with dots. Where an item's `no` means that something is absent (EM2, EM3), give the place of the provision that lacks it and no quote. (Changed in 0.2: in test 1 a `no` of this kind could not be quoted, and eight quotes of 481 were pieces joined together or reworded.)
5. **Doubt.** Choose the code the words of the item and its notes point to. Do not split the difference. If two provisions conflict, code the more specific one. Write one line in `note` when you were in doubt, saying between which codes.
6. Do not look for, open or read any file other than this codebook and the one constitution you were given.

## Items

### Emergency

- **EM1** Does the text provide for a state of emergency, siege, exception, martial law or the like, in which the powers of government are enlarged or rights may be restricted? Codes: `yes`, `no`, `silent`. `no` = the text forbids suspending the constitution or rights in any emergency. A clause that only deals with declaring war is not enough for `yes`. A clause that lets rights be suspended or derogated from "in time of war or public emergency" is `yes`.
- **EM2** If EM1 is `yes`: does the text name the kinds of situation that allow it (war, invasion, disaster, internal disorder, economic crisis and so on)? Codes: `yes`, `no`, `na`. `no` = an emergency regime exists but the text names no kind of situation as a ground for declaring it. `na` = EM1 is not `yes`. A clause that only defines an emergency as including wartime, without making war or anything else a ground for the declaration, is `no`. (Changed in 0.2: the coders split on such a definition clause.)
- **EM3** If EM1 is `yes`: does the text set a longest duration for an emergency, or require the legislature to approve, confirm or renew it within a stated time? Codes: `yes`, `no`, `na`. `na` = EM1 is not `yes`.
- **EM4** Does the text allow elections to be postponed, or the term of the legislature or of the head of state to be extended, during an emergency or a war? Codes: `yes`, `no`, `silent`. `no` = the text says elections may not be postponed or terms extended in those times.
- **EM5** Does the text name rights or provisions that may not be suspended or restricted even in an emergency? Codes: `yes`, `silent`. (Changed in 0.2: the code `no` is gone. The coders agreed on every `yes` and split on whether "one or more rights may be suspended" was `no` or `silent`; nothing in the research needs that difference.)

### Elections and terms

- **EL1** Does the text require that the members of the national legislature, or of at least one of its chambers, be chosen by popular election? Codes: `yes`, `no`, `silent`. `no` = the text provides that all members are appointed or hold their seat by another title, or it provides for no legislature.
- **EL2** Does the text fix in years the term of the national legislature (its lower or only chamber)? Codes: `yes`, `silent`.
- **EL3** Does the text limit the number of terms the head of state may serve? Codes: `yes`, `no`, `silent`, `na`. `no` = the text says re-election is allowed without limit. `na` = the head of state is hereditary or serves for life by the text.
- **EL4** Does the text itself set up a commission or other body to run elections, saying how its members are appointed? Codes: `yes`, `silent`. A body that is only mentioned, or left to ordinary law, is `silent`. (Changed in 0.2: the words "independent, autonomous or impartial" are no longer required. The coders agreed, but the item called a constitution `silent` that sets up an election commission with fixed terms and protected members in a part of its own, only because the word "independent" is not used.)
- **EL5** If EL4 is `yes`: does the text call that body independent, autonomous or impartial, or say it takes instructions from no one? Codes: `yes`, `no`, `na`. `no` = the body is set up without such words. `na` = EL4 is not `yes`. (New in 0.2.)

### Courts

- **CO1** Does the text state that the courts or the judges are independent? Codes: `yes`, `silent`.
- **CO2** Does the text give any court the power to declare a law unconstitutional, annul it, or refuse to apply it on constitutional grounds? Codes: `yes`, `no`, `silent`. `no` = the text bars courts from reviewing the validity of laws.
- **CO3** If CO2 is `yes`: does the text allow the legislature or the executive to override, set aside or keep in force a law that a court has found unconstitutional? Codes: `yes`, `silent`, `na`. `na` = CO2 is not `yes`. (Changed in 0.2: the code `no` is gone. No text in test 1 was `yes`, and the coders split on whether a clause binding lower courts counts as "binding on all".)
- **CO4** Does the text protect judges against removal except for stated causes or by a stated procedure? Codes: `yes`, `silent`. `yes` also where the text says judges may be removed only on grounds or by a procedure that a law lays down: the protection is in the text even though the grounds are not. Rule 3 on "as provided by law" does not apply to this item. (Changed in 0.2: alpha 0.63 in test 1; the coders split on exactly this case.)

### Press and expression

- **PR1** Does the text contain a provision about the press, the mass media, publications or broadcasting in particular that protects them: a freedom to publish or to found media, a ban on seizing publications without a court, a ban on monopolising the media? Codes: `yes`, `silent`. The words "freedom of the press" are not required. A ban on censorship alone is coded under PR2 and is `silent` here. Freedom of expression or of information "by any means" alone is `silent`. (Changed in 0.2: alpha 0.60 in test 1; the coders split twice on texts that protect the media without the words "freedom of the press".)
- **PR2** Does the text prohibit censorship by name? Codes: `yes`, `no`, `silent`. `yes` also where the prohibition has stated exceptions. `no` = the text authorises censorship and contains no prohibition of it.
- **PR3** Does the text name grounds on which expression or the press may be limited (public order, morals, security, the reputation or rights of others, religion and so on)? Codes: `yes`, `silent`.

### Rights of the person

- **RI1** Does the text prohibit torture, or cruel, inhuman or degrading treatment? Codes: `yes`, `silent`.
- **RI2** Does the text require that a detained person be brought before a judge or court within a stated time, or give a right to have a court review a detention (habeas corpus or the like)? Codes: `yes`, `silent`.
- **RI3** Does the text protect the secrecy or privacy of correspondence or communications? Codes: `yes`, `silent`.

### Groups and regions

- **GR1** Does the text prohibit discrimination or guarantee equality with at least one of race, ethnic origin, religion or language named? Codes: `yes`, `silent`.
- **GR2** Does the text reserve seats, offices or a share of posts for named ethnic, religious, linguistic or indigenous groups, or require that such groups be represented in named bodies? Codes: `yes`, `silent`. Quotas for women only, or seats for regions as such, are `silent`.
- **GR3** Does the text set up regions, states, provinces or autonomous areas that have their own elected bodies and powers the constitution itself lists or guarantees? Codes: `yes`, `silent`. Local government whose powers are left to ordinary law is `silent`. A self-governing area counts only if the text gives it bodies chosen by election; a religious or traditional community that governs itself by its own rules is `silent`. (Changed in 0.2: the coders split on such a community.)

### Public money

- **MO1** Does the text limit public debt or the budget deficit by a number or a rule (a balanced budget, a ceiling as a share of income, borrowing only for investment)? Codes: `yes`, `silent`. A rule that borrowing needs the legislature's approval is `silent`.
- **MO2** Does the text require a least amount or share of public spending for a named purpose (education, health, courts and so on)? Codes: `yes`, `silent`.
- **MO3** Does the text guarantee education free of charge at one level at least? Codes: `yes`, `silent`.

### Property and the economy

- **OW1** Does the text protect the right to private property? Codes: `yes`, `no`, `silent`. `no` = the text denies or abolishes private ownership in general or of the means of production.
- **OW2** Does the text require compensation when the state takes private property? Codes: `yes`, `silent`.
- **OW3** Does the text declare that named natural resources or land belong to the state or the people, or reserve named industries (such as energy, mining, banking, transport, water or telecommunications) for public ownership? Codes: `yes`, `silent`. Public services such as schools, universities, health care and social insurance do not count. (Changed in 0.2: one coder counted universities as a sector of the economy.)

### War and peace

- **WA1** Does the text say which body declares war or decides on the use of armed force abroad? Codes: `yes`, `silent`.
- **WA2** Does the text renounce war, forbid wars of aggression or conquest, or commit the state to settle disputes by peaceful means? Codes: `yes`, `silent`.
- **WA3** Does the text forbid nuclear weapons or other named kinds of weapon? Codes: `yes`, `silent`.

### Amendment

- **AM1** Does the text name provisions or principles that may never be amended? Codes: `yes`, `silent`.
- **AM2** Does the text require a referendum for at least some amendments? Codes: `yes`, `silent`. A referendum that may be held but need not be is `silent`.

## The form of your answer

Write one JSON object to the file you were told, and nothing else in it:

```json
{
  "constitution": "<the file name you were given, without .txt>",
  "read_whole_text": true,
  "answers": {
    "EM1": {"code": "yes", "where": "Art. 77", "quote": "at most 25 words from the text", "note": ""},
    "EM2": {"code": "na", "where": "", "quote": "", "note": ""}
  }
}
```

Every one of the 34 items must be there: EM1 to EM5, EL1 to EL5, CO1 to CO4, PR1 to PR3, RI1 to RI3, GR1 to GR3, MO1 to MO3, OW1 to OW3, WA1 to WA3, AM1, AM2.
