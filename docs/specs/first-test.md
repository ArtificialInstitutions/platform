# First test: the game on one machine

Status: built as drafted at the owner's request (decision 128) · Date: 2026-12-01 · Workstream: 4

Code: `client/play.py` (the launcher), `client/watch/index.html` (the page to watch), `client/starter-constitution.txt`, `client/govern.py` (now `govern-2`), and in `engine/src/world_engine/match.py` the function `one_decision` and the `watch` argument of `play`. How to use it: `client/README.md`.

## Purpose

Lets the owner, and later any player, run the game on one machine with a model of their own: one decision, a match alone, or several governments at one table. No real model has played before; this is how the first one does. It is also the first form of the two ways to play the owner asked for: alone against the engine, and with others. Playing with people on other machines is the live server (decision 63) and is not in here.

## Inputs and outputs

- **In:** a model server on the machine (Ollama, LM Studio, or anything that speaks the OpenAI chat format), a country, a constitution in a text file, and a seed that names the world.
- **Out,** in a new folder under `matches/`:
  - `decision.json`, format `decision-1`, for one decision: the briefing that was shown, the constitution, every answer as it came, and what the gate did with it.
  - `match.json`, format `match-1`, and `sheet.md`, for a match. The record's format is unchanged.
  - `live.json`, format `live-1`: what the watch page shows while a match runs. It is a view, not a research record, and may change without a new name.
- **A page** at `http://127.0.0.1:8765/`, served to this machine only: the years played, each seat's good life-years beside its usual course, every decision with what the gate did with it, the events (the paper, Acta Diurna, decision 120), and the result.

## How it works

1. **One command.** `python3 client/play.py` finds the model server, asks only for what is missing, and writes a starter constitution if there is none. Once the world runs it asks nothing, except that it waits at the three conventions (decision 38); `--no-pause` removes that.
2. **Day one** (`first`, decisions 126 and 127). The world of the seed is built, the government reads the briefing of 2026 and decides once, the gate reads the turn, and the world runs one year so the record holds what was done with it. No match is played. With `--repeats` the same question is put again to the same untouched world. Every AI that takes a country reads exactly the same briefing, which is what makes first decisions comparable.
3. **A match alone** (`solo`). One seat; every other country keeps its usual course.
4. **A table** (`table`). Several seats on one machine, each with its own constitution file and, if wanted, its own model. `--scripted` fills the free Mediterranean seats with the scripted governments of the demonstration.
5. **Watching.** `match.play` shows the match to a `watch` function before each government is asked and after each year. It only looks: a test checks that the record is the same with and without it.
6. **The context length.** A question is about 13,500 characters, 3,500 to 5,000 tokens, and a server cuts a longer one short without saying so. Ollama is asked through its own interface, which lets the client set the context for the call (16,384 tokens). Other servers set it themselves; the client warns when a server reports far fewer tokens read than were sent, or a full context.
7. **The starter constitution** is seven short articles a player is meant to change. It is not one of the templates by school of thought of decision 95, which the research session proposes.

## Evidence

Design choices throughout. The launcher adds no rule to the game.

## Test against reality

Tested against a stand-in model server (`engine/tests/test_first_test.py`): one decision is recorded without a match and holds no score; an answer that is no turn is kept and changes nothing; watching does not change a match; Ollama is asked with a context length; the launcher plays day one, a match alone and a table, writes the starter, and says what is missing; the page is served to this machine only and loads nothing from the internet. The page was opened in a browser on a finished match, in light and dark and at phone width.

Not tested: any real model. That is what this is for. What the first real run should tell us: how many turns can be read at the first try; how long a turn takes; whether the context is enough; whether the model follows the constitution; whether the page is enough to follow a match.

## Found while building: the world's verdict when few countries are governed

The rule (decision 42): if the world ends below its usual course, everyone has lost. The world's gain counts every country and is divided by the people the governments in the match govern. With one country governed, a small change among eight billion people is divided by a few tens of millions.

Measured (`python3 engine/scripts/small_table.py`: the scripted governments of France, Italy and Turkey, each alone, ten worlds each, 30 matches):

- The part of the world's gain that comes from countries nobody governs was 0.08 good life-years in the median, above the 0.15 that counts as level in 11 of 30 matches, and 1.77 at most.
- The world's verdict differed from the country's own in 8 of 30.
- Once, a country that was itself ahead lost through the rest of the world.

A change of no importance by one government (education up by 0.01% of GDP, or one dollar on a tonne of carbon; ten and twelve worlds) moved nothing elsewhere. A real programme does: a little through the climate, and mostly because chance events in other countries then fall differently.

So in a match alone, about one time in four, the world's half of the rule is decided by countries nobody governs. Options:

- (a) Below a share of the world's people governed, only a country's own gain against its usual course decides, and the world's line is shown without a verdict. The share is set after measuring tables of eight and of forty.
- (b) The world's gain counts only the governed countries and their neighbours.
- (c) The rule stays as it is.

Decided: (a), decision 129, built on 1 December with a provisional share of a quarter (`Rules.world_from`).

## Open questions (owner decides)

1. **The world's verdict at a small table.** See above, with the options.
2. **The page.** It is a plain page for tests. The design session connects the game's screens to a `match-1` record, and to `live.json` for a running match.
3. **The check against the constitution** (decision 124). Not built. Proposed: after the government answers, the client puts a second question to the same model, as a court: does this decision contradict the constitution, and where? A contradiction goes back to the government once, and both answers are recorded. The platform still reads no constitution (decisions 39 and 43). It doubles the model's work per turn, so it is a switch.

## The game in a browser (1 December 2026, decision 133)

Code: `client/app.py`, the page `client/watch/index.html`, `Play.command`.

The owner asked that everything go through a website and that the command window be for tests only. The first form of that is an app on the player's own machine: one double-click starts it and opens a page, and everything else happens on the page.

- **The page:** a board of countries with their 2026 figures (the front door of decision 126); the constitution in an editor; the models found on the machine; the three games; the running match with every decision, the AI's own reasoning (decision 132) and the gate's answer; at each convention the match waits and the constitution can be changed on the page; a list of every past match, each of which opens as it ended.
- **The app** serves the page to this machine only, refuses requests that come from another website, and runs one game at a time. A game is the same code as from the command line; the records are the same.
- **Not this:** a public website. People joining one world from different machines need the live server (decision 63), with accounts, deadlines and the filter. The page is written so that the same screens can be served from there.
- **The look:** the design system's tokens, type and emblem. The globe, the event films and the seal are the design session's and are not in it.

Tested (`engine/tests/test_first_test.py`): the app's requests from start to finish, with three conventions and a revised constitution reaching the record; a request from another website is refused; no path outside the matches folder is served. The page was driven in a browser against a stand-in model: take a country, day one, a match alone with three conventions, the list of matches, at desktop and phone width. Not tested: on a Mac, and with a real model.

## The monitor: the player's own AI, as it writes (2 December 2026, decision 135)

Code: `Monitor` in `client/play.py`, the streaming in `client/govern.py`, the window in `client/watch/index.html`.

The owner asked to see how his own AI thinks and answers, not only what the game does with the answer, in a small window inside the game.

- **What it shows.** While a government decides, a small window on the page shows the model's words as they arrive: its thinking, where the model server gives it, and then its answer exactly as written. Before the first word it says that the model is reading the question and how long the question is. A button shows the question itself: the fixed instructions, the constitution, the menu and the briefing.
- **Afterwards.** Every decision on the page keeps the reasoning, the thinking, and now the answer word for word.
- **How.** The client asks the model server to stream the answer (the OpenAI format and Ollama's own both can). A server that cannot is asked the plain way, and the window shows the answer when it is whole. The app keeps only the answer being written, in memory.
- **What does not change.** The turn that reaches the gate is read from the whole answer, as before. The record's format is unchanged; a turn's `meta` says `streamed: true` when the answer was watched. Nothing of the monitor reaches the engine, and other governments never see it.
- **It folds away** while the game rests (a convention that waits, the end), so it does not sit on the result. It can be hidden at any time.

Tested (`engine/tests/test_first_test.py`): both streaming formats give the same answer as the plain way; a server that refuses to stream is asked again plainly; the monitor gives a page only what is new; the app serves it during a game. The window was watched in a browser against a slow stand-in model, at desktop and phone width. Not tested: with a real model. LM Studio and Ollama differ in where they put a model's thinking; the window reads the three places known (`reasoning_content`, `thinking`, and `<think>` marks inside the answer).

## Writing the constitution, question by question (2 December 2026, decision 145)

Code: `client/constitution-guide.json` (the questions), the writer in `client/watch/index.html`.

The owner asked to be guided through writing the constitution in the test, as in the finished game, and that nothing let a player skip it.

- **The questions** are the families of the research session's sheet (`docs/research/constitution-coding.md`): seven steps, seventeen questions, from what the government is for to what a later revision must keep. One question is not in the sheet: how boldly the government may act.
- **The player writes each answer** in their own words. Under every question are two or three examples to start from. They point in different directions, their order is drawn by lot, and none is chosen for the player.
- **A question left empty leaves the text silent.** The page says which, and that the AI decides alone there. Silent is an answer, as in the sheet.
- **At the end** the answers are put together as numbered articles. The player reads the whole text and may change any word.
- **No starter stands in.** A player with no text of their own lands in the writer. The starter text is still what the other seats at one table are given.
- **Kept for the research:** beside the match, a file with the guide's version, each answer, the example it started from if any and whether that was changed; in the record, `declared.constitution_written_with`.
- **Not this:** templates by school of thought (decision 95), which the research session specifies; and the look and the final words, which are the design and the launch sessions'.

Also in the client on 2 December: an answer that could not be read is kept with the turn (`meta.unread_answers`), and the record holds what the model server itself says of the model (`declared.server_says`: family, size, quantisation, context), where the server tells.

Tested: the app serves the guide and keeps how a text was written; the writer was walked through in a browser at desktop and phone width and a game started from its text. Not tested: with a real player.



## Two more ways to a constitution (2 December 2026, decision 148)

Code: `client/constitution-profiles.json`, `client/constitution-cut.json`, and the page.

The owner asked for two ways beside the questions: a fast one, by political current in each field, "scientific based"; and a real country's constitution, its own or another's, cut down. He asked that the mix of currents across fields make a profile that produces the text, and that all of it be rigorous and open. No part of the platform writes a text: every article was written in advance, and the rules are in the files.

**By political current (`profile-1`).**

- Six fields: economy, social welfare, innovation, climate and energy, security and other countries, institutions and freedoms. Seven currents: the party families of the Manifesto Project (ecological, socialist and other left, social democratic, liberal, christian democratic, conservative, nationalist).
- The player picks a current in each field and ranks the fields. Five fixed rules make the text: one article per field from the pick there; the aim from the current of the first-ranked field; the order of priorities from the ranking; the rule for doubt from the current picked most. Seven currents in six fields with a ranking give tens of millions of different texts.
- Every current answers every field, at similar length (a test checks it). The order in which currents are shown is drawn by lot, and none is chosen beforehand.
- **What is not yet science.** The articles are a draft written by the main session from the Manifesto Project's categories and the general record of these families. They are not yet derived from the dataset's figures: the workspace could not reach the dataset, and its terms of use could not be read from here. The page says so under the picks. The step from a party programme to an article of a constitution is the project's own in any case.

**A real constitution (`cut-1`).**

- The player pastes the text of any constitution, in English or Italian, and names it. The page splits it into articles, keeps those that contain a word from a published list (ten families, those of part 1 of the research session's sheet), and shows which were kept and which left out. If what is kept is still too long for the AI to read beside its briefing (18,000 characters), the articles that say most for their length are kept. Kept articles are word for word.
- The cut runs in the player's browser, on the player's own text, by a rule anyone can read. It is a filter by words; it understands nothing, and it will keep an article for a word used in another sense.
- **Why no constitutions are built in.** The collection that holds them all in English, Constitute, allows its content to be used only on its own site and forbids commercial use; its terms say nothing of copying the texts. Many of its English translations belong to publishers. So the game ships none, and the player brings the text. Official texts in their own language are free to use in most countries; building a library from those, country by country with the source and terms of each, is open.

**Kept for the research:** which way was used and its version; for a profile the picks, the ranking and the order shown; for a cut the name given, what was kept and what was left out; and whether the player changed the text afterwards.

Tested: the two files are complete and even-handed in form; both ways were walked through in a browser and a game started from a profile. Not tested: with a real constitution's full text, or with a real player.
\n

## The database of real constitutions (2 December 2026, decision 149)

The owner asked for a database of all real constitutions in the game: "They are all available, they are just public. You need to search." He was right about the terms, and the paragraph above on why none are built in is out of date.

- **What is in it:** 195 constitutions in English, in `client/constitutions/`: 194 of the board's 195 countries (San Marino has none) and Kosovo. Each is listed with its year, length and fingerprint. `client/constitutions/README.md` has the source, the licence and how the copy was made.
- **The terms:** Constitute publishes its content under a Creative Commons licence for non-commercial use with attribution, "except for material identified as copyrighted by other parties". The constitutions themselves are public; the condition is on the English versions. For a project that earns no money this is in order. Which texts are other parties' translations is not marked in the copy and has to be checked before any of it is shown on a public page.
- **In the game:** under "A real constitution" the player picks any country's text, with the country they govern offered first, and the page cuts it. Pasting another text stays possible.
- **The cut is now `cut-2`.** Measured on all 195: the first rule found fewer than twenty articles in 52 texts, because many number their articles as "1. Heading" or not at all. The rule now knows both. It finds 20 to 1,037 articles a text (169 at the median) and keeps 15,000 to 18,000 characters of each, 40 articles at the median. In every text more matches a word than fits, so the rule's last step decides what is kept: the articles with the most matches for their length. That favours short articles. For Italy it keeps 36 of 140, among them equality, the rejection of war, the vote, taxes, the budget, the judiciary and amendment; it leaves out article 21 on the press and article 78 on the state of war.
- **Open:** the owner asked that the project translate the constitutions itself, so that no condition applies. That is about five million words from some hundred languages, and the official originals cannot be fetched from the main session's workspace. Proposed: the official English texts of the countries that wrote theirs in English; and for the others, a translation of the kept parts only, from the official originals, country by country.

Tested: every text is the file its fingerprint says; the app serves a text whole and nothing outside the folder; in a browser Italy's, Japan's and Denmark's were taken and cut. Not tested: whether an AI governs differently by a real constitution, which is the point of it.


## Changed on 3 December 2026: the currents first, and currents of the whole world (`profile-3`, decision 163)

The owner, after his full test: writing a constitution yourself is not appealing; it stays, but last. The first way must be the choice of an ideology, with more of them, and they must be recognised everywhere: "in Asia christian democracy is not a thing".

- **Order of the three ways:** by political current (the page opens on it), a real constitution, write it yourself. A player who comes back with an older place kept in the browser is shown the currents once.
- **One click.** The player picks the current nearest to them and has a whole constitution. Changing single fields and the ranking is still there, folded under "Change it field by field". The record keeps the current started from (`started_from`) beside the picks.
- **Eleven currents:** Socialist, Social democratic, Green, Liberal, Free-market, Conservative, Faith and community, Religious law, Nationalist, Developmental state, Populist. Each is shown with one line on what it holds and one on where in the world it is common. "Faith and community" takes the place of "Christian democratic", with the same articles.
- **Where they come from.** `science/party_currents.py` sorts 955 parties in 165 countries (V-Party, each party at its last election since 2005 with 5% of votes or seats) into ten groups by ten measured positions alone, and names each group after the current it resembles most. Measured: that the groups exist, where each stands, and where each is common (`science/data/party_currents.csv`). The project's reading: the names, and every article. The Green current forms no group worldwide and is measured on the ParlGov families as before. Free-market is written in its pure form; the group measured is the pro-business right. The parties measured as socialist worldwide include many that allow little opposition; the socialist text keeps elections.
- **No parties are named in the game.** The data file lists example parties for a researcher. A party's place in a group is one algorithm's reading of ten expert scores, and the page would be read as the project's verdict on that party.
- **Two of the new currents limit freedoms in their own articles** (Religious law; Developmental state), as the Nationalist one already did. That is what those currents hold and what the data measure for them; leaving them out would be the project choosing which politics may be played.

Tested: every current answers every field at similar length; the data file has the ten groups; the page puts the currents first. Walked through in a browser at 1200 and 400 pixels: one click and "Put it together" give a text.

Asked of the research session: read the eleven texts against the measured positions; say whether ten groups is the right number and whether the names fit; check that no current is written more attractively than another.

## Changed on 3 December 2026: no constitution, and a new world for each match (decisions 173 and 174)

- **No constitution** is a fourth way, after the three ways to a constitution. The AI gets one standard text, the same for every player (`client/no-constitution.json`, `none-1`): "No constitution was written for this government. Nothing here tells you what to aim for or what to avoid. You decide what this country's government should do, and why." It names no aim and no value: "for the good of the people" would already be a constitution of one line. A test holds that. It is the comparison for every other match: the same model in the same world, with a text and with none. The instruments, the briefing and the model's training still steer such a government; the option removes only the player's hand.
- **A new world for each match.** The first screen draws a new world number each time and shows it; "another" draws again; the app does the same when no number is sent. A finished match offers "Play this world again", which keeps the number, beside "Play again", which draws a new one. Before, every match played world 2026.

Asked of the research session: read the standard text and say whether any word in it leans; say how the comparison with and without a text is run and reported.

## The replay of a finished match (3 December 2026, decision 171)

Code: the replay in `client/watch/index.html`.

The owner found a live match slow to watch and chose that a player can come back to a finished match as a short replay with the paper. A finished match, the one just played or any from the list of matches, has a button "Replay this match". The replay shows the match again from its first year: the line of the country against its usual course grows a year at a time, the gain so far is counted, the decisions and the news appear in their year, and at the end of each term the paper of that term comes out and stays long enough to be read. The player can pause, go a term back or forward, and leave. A whole match takes about two and a half minutes untouched.

Nothing is played or asked again: every picture is cut from what the finished match already holds. The gain so far is the mean of the yearly difference to the usual course, as the engine counts it; at the last year the page shows the result as the match gave it. The view of the world is left out of a replay, because the page holds the world only as it started and as it ended.

Tested: driven in a browser at 1200 and 400 pixels against a finished stand-in match: start, the first edition after four years, a term back and forward, the end with the result, and leaving. The gain after twelve years on the page equals the engine's own figure for the first part of the match.

## The design session's screens, with the player's own match (3 December 2026)

Code: `client/screens.py`; `/screen/...` in `client/app.py`.

The owner asked to put together what the four sessions had made. The design session keeps two pages as studies: the globe (`design/studies/world-2/`) and the paper set as a newspaper (`design/studies/pages-1/`). Each reads one `data.js`, written from a match record by the study's own `src/prepare.py`. The game does not copy the pages. For a finished match it runs the study's own step on that match's record, keeps the result in the match's folder (`screen-globe/`, `screen-paper/`), and serves the study's page with that data in place of its sample. A finished match shows two doors beside the replay; each opens in a new tab.

- One home for the look: what the design session changes reaches the game with the next pull.
- The globe's step needs map files and a package a player's machine need not have. The outlines do not depend on the match, so they are taken from the study's sample.
- A film is served in parts, as browsers ask for films. A film the paper names that lives in another study is found there.
- Only files of the study's own folder are served, by type; nothing above it, and not its source.
- A running match has no record yet, so the doors appear when a match has ended.

Tested (`engine/tests/test_first_test.py`): after a match played through the app, both pages are served unchanged with data that names this match's country, world and format; the globe has an outline for every country; a film is served in parts; five requests for anything outside are refused. Looked at in a browser with a stand-in match of Iran: the globe turned to Iran with its neighbours' answers marked, and the newspaper with the lead, the quotation and the columns.

## The match as pages, the globe first (4 December 2026, decision 183)

Code: the shell in `client/watch/index.html`; `so_far` in `engine/src/world_engine/match.py`; `client/play.py`; `client/screens.py`.

The owner watched two matches on a page that grew downward, saw no globe and no film, and said how it should be: pages; the globe as the main view; a country's figures and the journal on pages of their own; and when something happens, the game takes you to the globe, to the place, with the film and the article.

- **Pages.** A match has five: World, Country, Journal, Decisions, and Result when it has ended. One is on screen at a time and the screen does not grow. The world's page fills the window.
- **World.** The design session's globe (`design/studies/world-2/`), from the first moment of a match and while it runs. The game shows that page whole except its side column, whose content the other pages hold. A strip names the country the viewer tapped, with three figures and a way to its page.
- **A running match on the globe.** The globe's page reads a record. The engine now gives the match so far in the record's shape (`so_far` in what `match.play` shows a watcher; `match-so-far.json` in the match's folder, rewritten each time the world stands still, gone when the record is written). The page's clock ends where the match has come. Before the first year has been played, the year before the match is shown as that year. Each time the world stands still a second globe loads the newer data out of sight and takes the first one's place, with the same view.
- **Films.** When events arrive that a film or a staging exists for (a default, a war, a civil war, a broken pact, sanctions, a pact, aid, a ceasefire, a nuclear strike, a threshold of poverty or prosperity, democracy falling or opening), the game goes to the World page, the globe turns to the country and plays it, and a card shows the story from Acta Diurna: the article that names the event, else that government's report of the term, else a plain headline with the record's line. At most three for each pause, the gravest first; each stays eleven seconds or until "Next". "Do not take me there" stops it for the match.
- **Country.** The chosen country: the governed ones with their line against the usual course and their figures; a country nobody governs with its figures at the start and now; the table of the world.
- **Journal.** Acta Diurna, one edition at a time.
- **The AI's live panel** stays folded on the World page unless opened.
- **Replay** runs inside the same pages, and the globe follows its year.

Limits, said plainly. The game reaches into the design session's page by a handle that page keeps for its own tests (`window.__ai`) and hides its side column with a style; a change of that page can break this, which is why the design session is asked for a proper way in (backlog). An event in the middle of a term has no article yet. Answers by countries nobody governs are on the globe and in the journal but do not call the viewer.

Tested (`engine/tests/`): the match so far has the record's keys and no result, matches the record year for year, and looking changes nothing; the globe's data for a match that has not played a year; the live file carries the match's name, each event's number and act, and each article's events. Driven in a browser with a slow stand-in model through a whole match at 1280 and 400 pixels: the globe from the first decision; a staging of sanctions between two countries with its card; a default with its card; every page; the result after the last film; the replay with the globe following.

