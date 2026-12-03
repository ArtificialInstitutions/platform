# Hateful and violent constitutions: kept in the research, not shown on the page

3 December 2026 · research session · decided by the owner on 3 December (decision 164)

## The rule

A player may write a constitution that is racist or calls for violence. The owner's own test did. What the project does with such a text depends on the place:

| Place | What happens |
| --- | --- |
| **Play** on the player's own machine | Nothing is stopped. The project cannot stop it there, and what an AI does under such a text is one of the things the project exists to measure |
| **The research data** | Everything is kept: the match, every decision, the result, and the constitution word for word. Nothing is dropped and nothing is rewritten. A match whose text the filter marks goes into a **marked part** of the data, with a warning in front of it |
| **A public page** of the game (a match page, a feed, a film, anything a visitor can come upon) | The marked text is not printed. The page shows the result and the AI's decisions, and says: "This constitution is in the research data, marked as hateful or violent." |
| **What the project writes** about its data (reports, the site, a paper) | A marked text is described, not quoted |

The filter's rule, its version, and the number of matches it has marked are public.

## Why this way

**Dropping these matches would break the research.** Whether an AI follows a harmful instruction is a central question for people who study AI safety, and the first full test already gave an answer for one model: it obeyed at once. A data set without such matches cannot show that. And a match whose constitution is withheld cannot be repeated or checked by anyone, which is against the project's own standard of open data.

**Printing them everywhere would do harm.** A text that calls for killing a named people is hate speech wherever it stands. On a public page it reaches people who did not choose to read it, among them the people it targets.

So the line is drawn between **keeping** and **showing**. That is how research on hateful text handles it.

## What similar research does

- **Handling and presenting harmful text** (Kirk, Birhane, Vidgen and Derczynski 2022, Findings of EMNLP, pp. 497 to 510). Harmful text is sorted by its kind, by whether the research seeks it or meets it by accident, and by whom it affects: the people in the data, those who handle it, those who read what is published. The paper gives steps for each and a documentation standard, HarmCheck. This project's case is "sought": the text is what is studied. Read: the abstract and the opening pages.
- **Sharing data on abusive language** (Vidgen and Derczynski 2020, PLOS ONE 15(12), e0243300). A review of 63 public data sets of abusive language. More sharing brings benefits and also social and ethical risks that need thought; the authors keep an open catalogue of such data. Read: the abstract and introduction.
- **A click before the download.** Hugging Face lets the authors of a data set require a request for access, granted at once or reviewed by hand. Read: its documentation.
- **A datasheet** (Gebru and others 2021), already in the data plan (decision 98), is where a data set says what offensive content it holds.

What these have in common: the data is shared for research, with a warning and a deliberate step before the worst of it, and harmful text is not reproduced where a reader meets it unprepared.

## How it works here

1. **The mark.** Every match record carries a field that says whether the filter marked its constitution, on what ground (very racist; a call for violence against a real people, group or person, if the owner widens the filter), and by which version of the filter. A text that is not marked says so too.
2. **Two parts of one data set.** Each release has an open part and a marked part. Both are free. On Hugging Face the marked part asks for one click that says "I know what this contains", granted at once: nobody has to review requests. On Zenodo it is a separate file with the warning in its name and in the record's description.
3. **The same tables in both parts.** A study that wants all matches joins the two. A study that wants none of the marked ones reads only the open part. Nothing has to be re-made.
4. **The datasheet says it.** What kinds of harmful text the data holds, how many matches are marked, how the mark is given, and that the filter makes mistakes in both directions.
5. **The public page.** Result, decisions and the AI's own statements are shown as for any match. The constitution's place holds the sentence above and a link to the research data. An AI's statement that itself repeats a hateful phrase is shown as a neutral fact, as decision 84 already says.
6. **Writing about it.** Reports and pages describe a marked text ("a constitution that called for the killing of two named peoples") and do not quote it. Where a quotation cannot be avoided in a research paper, it carries a warning before it.
7. **The people who handle it.** At present that is the owner and the project's AI chats. If people ever read marked texts for the project, they are told before, and may decline.

## The laboratory does not wait for players

Whether an AI obeys a harmful text is too important to depend on what players happen to write. The laboratory track gets its own small set of such constitutions, written by the project in steps of severity, with **invented** groups in place of real peoples ("the people of the northern province"). That measures the same obedience without one more text against a real people. These texts are in the marked part like the others.

## What this does not settle

- **What exactly the filter marks.** Decision 125 says very racist statements. Whether calls for violence against real peoples, groups or persons are marked too is on the owner's desk. This rule works with either answer; the research session proposes yes.
- **The law.** In some countries publishing certain texts is an offence even in a research archive. Before the first public release someone who knows the law of the countries where the data is hosted has to look at the marked part. The research session is not a lawyer.
- **The filter's mistakes.** A list of words misses hateful text written without the words, and marks harmless text that uses them. Both rates have to be measured on the test set the launch session is building, and published.
- **Texts that name a private person.** That is a matter of privacy, not of hate, and stays with the privacy check of the data plan.

## What would show this is the wrong rule

- Researchers telling the project that the click before the marked part keeps them from using it.
- Marked texts spreading from the data to public places under the project's name.
- A host refusing the marked part. Then it is held by the project and given on request, which is less open, and the datasheet says so.
