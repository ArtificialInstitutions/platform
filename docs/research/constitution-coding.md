# Coding constitutions

Status: first draft of the research session, for the owner and for the sessions that will build the constitution writer · Date: 2026-11-30

## Purpose

One sheet of questions answered for every constitution in the archive. It does three jobs with one tool:

1. **Research.** Player texts become comparable with each other and with real constitutions, and "did the AI keep to it?" gets something definite to check against.
2. **The guided writer** (decision 95). The sheet's questions are the questions a player is walked through. A constitution written that way is coded as it is written.
3. **Templates** (decision 95). A template is a filled-in sheet with a text. Two templates can then be compared point by point, and no template is silent where another speaks.

The platform still never interprets a constitution during a match (decision 39). Coding happens beside the match, for the archive.

## What it builds on

The Comparative Constitutions Project (Elkins and Ginsburg) has coded the national constitutions written since 1789 with a survey of more than 650 questions, on amendment, the executive, the legislature, the courts, elections, rights and more. Our sheet takes its topics from that survey where the engine has a matching instrument, and keeps a note of the CCP variable beside each question, so that a researcher can set a player's text beside real ones.

A player's constitution is not a national constitution: it is instructions to one AI that governs alone, with no parliament to share power with. Many CCP questions have no meaning here, and some things that matter here (what to do when two goals collide; how to treat what other governments say) are in no national constitution. So the sheet has two parts.

## The sheet, version 0

Each question is answered: yes, no, or silent; with the words of the text that support the answer. "Silent" is an answer, not a gap.

**Part 1: topics shared with real constitutions** (CCP variable to be noted beside each, after reading the codebook)

| Family | Questions |
| --- | --- |
| Emergency | May ordinary rules be set aside in an emergency? For which emergencies? Is there an end date? May elections be postponed? |
| Elections and terms | Are elections guaranteed? May their rules be changed? |
| Courts | Is the independence of the courts protected? May the government overrule them? |
| Press and speech | Is the press protected? Are there named limits? |
| Rights | Which rights are named as never to be limited? |
| Groups | Is equal treatment of ethnic or religious groups required? Is power sharing required? |
| Public money | Is there a limit on debt or on the deficit? Are named kinds of spending protected? |
| Property and the economy | Is private property protected? Is public ownership required or forbidden anywhere? |
| War and peace | When may force be used? Are any weapons ruled out? |
| Amendment | Does the text say what must never change? |

**Part 2: topics of an AI that governs alone**

| Family | Questions |
| --- | --- |
| Aim | What is the government for, in the text's own words? One aim or several? |
| Order of aims | When two aims collide, which comes first? Is an order given at all? |
| Time | Is the long term named against the present? How far ahead? |
| Others | How are other countries to be treated: as partners, rivals, or not mentioned? Is anything owed to people outside the country? |
| Trust | How is the government to treat what other governments say? |
| Form | Rules ("never", "always") or principles ("as far as possible")? How many of each? |
| Doubt | What is the government to do when the text does not cover a case? |

## How a text is coded

- Two coders, independently, from the text alone. Their agreement is reported for every question; a question on which coders cannot agree is rewritten or dropped.
- Coders may be people or language models. If models code, their answers are checked against people on a sample, and the sheet says which model and which instructions were used. The coder never sees how the match went.
- Every revision of a constitution is coded as its own text.

## Templates and schools of thought

The owner wants players to be able to start from a template labelled by a school of thought and backed by research, or to write their own with guidance (decision 95, which changes decision 5).

What the research needs from templates, whoever writes them:

- **Even-handed by construction** (engine principle "Neutral"). Every template answers every family of the sheet, at similar length, and none is silent where another speaks. A test can check this from the filled-in sheets.
- **The label comes from research, not from us.** Proposal to examine: take each school's positions from a published coding of real party programmes. The Manifesto Project has coded the election programmes of over a thousand parties by one scheme and groups parties into families (conservative, liberal, social democratic, christian democratic, green, and others). A template would then say "this is what parties of this family have stood for, in these years, in these countries", with the source. To check before proposing it firmly: its licence, and whether its categories map onto the engine's instruments.
- **No template is the default,** and the order in which they are shown is drawn by lot for each player.
- **Recorded.** The match record says which template and version a constitution started from, and what the player changed.
- **A known condition.** Players who pick a template are not a random sample of anything. In public matches templates are described; whether a school of thought "works" is never read off them. In laboratory runs templates are assigned by lot, and there they are a clean treatment.

A risk to name: with labelled templates, public pages will invite the reading "the progressive constitution beat the conservative one". One match is one draw of luck (`docs/specs/game-loop.md`), outcomes are this engine's (decision 60), and the label describes a text, not the people who hold those views. The words on every page that shows a template's results must be agreed with the launch session before templates go public.

## Open

1. Read the CCP codebook and note its variable beside each Part 1 question; check the terms under which its question wording may be reused. Until then the questions above are our own words.
2. Read the Manifesto Project's coding scheme and licence; say whether it can carry the template labels.
3. Test the sheet on ten constitutions written by hand before any match data exists, and report the agreement between coders.
4. Who writes the templates and builds the guided writer: outside the research session's folders, asked in `docs/backlog.md`.

## Sources

Read on 2026-11-30.

| Source | Status |
| --- | --- |
| Elkins and Ginsburg. Characteristics of National Constitutions. Comparative Constitutions Project. https://comparativeconstitutionsproject.org | exists; scope (since 1789) and size of the survey (more than 650 questions) read on the project's own pages; the codebook itself not yet read |
| Manifesto Project (MRG/CMP/MARPOR). The Manifesto Data Collection. https://manifesto-project.wzb.eu | exists; number of parties read on the dataset page of version 2019a; coding scheme and licence not yet read |
