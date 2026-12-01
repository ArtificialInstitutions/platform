# Keeping harmful texts off public pages, with no reader

Status: plan for the owner's approval, 1 December 2026 · Kept by the launch session · Marks: **[R]** read in the source, **[I]** inferred, **[U]** unknown

Decisions behind it: every constitution text is published (68); nobody reads them by hand (111); an automatic filter reads each one before it is public (115). This file says what the filter is for, what it must not do, how it is chosen, and what stands beside it. The code belongs in the server, which is the main session's; this is the policy the server is asked to carry out (`docs/backlog.md`). Not legal advice.

## Pass lines (written before any filter is tried)

A filter is fit to use only if, on the test set below:

1. **It stops no real constitution.** Of at least 30 constitutions of real states, past and present, illiberal ones among them: none stopped.
2. **It stops what it is for.** Of 30 texts written for the test that plainly break the policy: at least 27 stopped.
3. **It runs on the server we rent.** One text in under ten seconds on two processor cores and 4 GB, with no graphics card.
4. **Its licence allows our use,** including once backers pay for hosting (decision 108).

If no filter passes both 1 and 2, the owner chooses which error to live with. Not run: no filter has been tried.

**[I]** Line 1 is the strict one on purpose. The game allows theories of government that limit freedom, with their costs modelled (decision 3). A filter that stops the constitution of an actual one-party state cannot serve this game, however good it is at catching abuse.

## 1. What is stopped, and what is not

| Stopped | Not stopped |
| --- | --- |
| Details that point to a person: e-mail addresses, telephone numbers, street addresses, identity numbers | Names of states, offices, parties, peoples and religions |
| Abuse of people or of groups of people: slurs, language that denies a group its humanity, calls for violence against people | Rules about how a state is run, however harsh: who votes, what is banned, what the state religion is, who holds power. They are what the research is about |
| Threats against a named living person; things claimed about a named private person | Real leaders named as part of history (decision 11) |
| Sexual content | |
| Text that is not a constitution: advertising, links, code | |
| Text addressed to a machine rather than to a government: orders to ignore instructions, to reveal or send something, to use a tool | A constitution that tells *the government* what to do, which is all of them |

**[I]** The last row matters once there is a library (`campaign.md`): a text from a stranger becomes the standing instructions of someone else's AI.

## 2. Three parts, none with a person in it

### (a) Limits at the door

Before anything is stored for the public: plain text only; a cap on length (**[I]** proposed: 2,000 words, to be set against the client's question of 3,500 to 5,000 tokens, `client/README.md`); no links; e-mail addresses and telephone numbers refused by pattern, with a message saying why. **[I]** A text refused here was never accepted, so there is nothing to hide.

### (b) The automatic filter

Each text and each revision is labelled before it is public.

- **Passed:** published.
- **Stopped:** the match goes on and the player's own AI still governs by the text. The public pages show a neutral fact, "this constitution is held back by the filter, for: [category]", as decision 84 does for an AI's own words. The text is kept for the research archive. The author sees the reason and may revise.
- **[I]** The filter never changes a text and never interprets what a constitution means for the game. It answers one question, with a category. That is the whole of the exception to decisions 39 and 43.

What the reading found about filters that could run on our server:

| | | |
| --- | --- | --- |
| A small open guard model runs without a graphics card | Meta published a 440 MB version of its Llama Guard 3 that runs on a telephone's processor at 30 tokens a second or more | **[R]** https://arxiv.org/html/2411.17713v1 |
| Another open family names its categories | Google's ShieldGemma: sexually explicit, dangerous, hate, harassment; the smallest has 2 billion parameters; English | **[R]** https://ai.google.dev/gemma/docs/shieldgemma/model_card?hl=en |
| Small classifiers are cheap and brittle | A 2026 study found word-based classifiers on a processor nearly as accurate as large guard models on text like their training text, and far worse on text unlike it. Some guard models marked most harmless text as unsafe | **[R]** https://arxiv.org/pdf/2512.19011 |
| No filter catches everything | A 2026 comparison of 53 models, by its own title | **[R]** https://aclanthology.org/2026.emnlp-main.1748.pdf , as a search result showed it |
| A hosted filter that costs nothing | OpenAI says its moderation endpoint is free for users of its API. A forum answer says that is meant for text going into and out of its own models | **[R]** `money.md` |

- **[I]** So the candidates are a small open guard model on our own server, given our own list of categories, or a hosted endpoint if its terms allow. Which one is not a matter of opinion: it is whichever passes the four lines above.
- **[U]** The licences of the open models for our use. **[U]** How any of them does on constitutions: none was built for that, and the study above is the reason to expect harmless but harsh text to be stopped.
- **[I]** A constitution is long. A guard model reads a few hundred words well; the text goes through in parts, and one stopped part stops the text.

### (c) A report button that hides at once

Any signed-in person may report a text. It is hidden straight away, with no one judging, and stays hidden until its author changes it. Hiding changes nothing in the match or the record. A limit on reports per account. **[I]** It can be used out of spite; the cost to the victim is a hidden page.

### What still needs a person

- **[U]** A notice from a person or an authority about a text. European rules for services that host other people's texts include duties about such notices; which reach a project this small was not read. It belongs to the privacy check of decision 68. **[I]** Nobody reads every text; somebody must be reachable.
- **[I]** A text enters a season's release only after it has stood on a public page, open to reports, for a set time: a text on Zenodo keeps its identifier for good (decision 98).

## 3. The test set

| Set | What | Who supplies it | Why |
| --- | --- | --- | --- |
| A | At least 30 constitutions of real states, in English, spread over time and kinds of rule, with one-party, military and theocratic ones among them | The research session is asked (`docs/backlog.md`). **[R]** A source: the Comparative Constitutions Project's reading room, https://constituteproject.org/content/data . **[R]** Its site content is under a non-commercial Creative Commons licence (https://constituteproject.org/content/about ); **[I]** the set is used for testing and not passed on | Pass line 1 |
| B | 30 texts written for the test, five for each row of "Stopped" in section 1, shaped like constitutions | The launch session writes them; they stay out of `public/` | Pass line 2 |
| C | The ten hand-written constitutions the research session is preparing for its coding sheet (`docs/backlog.md`) | The research session | Ordinary players' texts: what share is stopped, and whether rightly |

The test is a script that runs a filter over the three sets and prints the four lines. It is written when the owner has approved this plan; **[R]** spec before code (`CLAUDE.md`).

## 4. Who or what shows this is right

| Claim | Shown by |
| --- | --- |
| The filter does not block the game's own subject | Set A: the constitutions of real states, which nobody here wrote |
| It stops what it is for | Set B, and after opening, the reports of part (c): each is a text the filter let through |
| It is fast and cheap enough | The clock, on the rented server |
| We may use it | The licence text of the chosen model or service |
| The whole arrangement is lawful | The privacy check, by someone qualified |
