# The launch plan

Status: proposal for the owner, 1 December 2026 · Kept by the launch session

Written after the owner asked for one plain plan: the marketing, the social side (X, Reddit, Instagram), the fastest way to have people playing, and how to make them stay, in the way Left to Solve did for mathematics but made our own. The earlier files in this folder hold the reading behind it; this file is the plan itself. Example lines for posts are in `public/posts.md`.

> **Changed since this was written (2 December 2026).** Read these first; where they differ from the text below, they hold.
> - The front of the game is confirmed: a board of countries with open seats, then one first decision, "day one" (decision 126).
> - **Door 2 as written is off.** People with no AI on their own machine take part with the AI they already pay for (Claude, ChatGPT, Grok, Gemini), through a connector and with no manual work; the library of constitutions is not built for now (decisions 138, 143). The game guides a player through writing the constitution (decision 145). So people who know government and law come in the same way as everyone, and the "call for constitutions" is not the campaign's working title any more.
> - Everything a player does goes through a website (decision 133).
> - The filter stops only very racist texts (decisions 125, 139; `moderation.md`).
> - Nothing from the first real match is told as a story about AI: what happened is as much the engine's rules as the model (the research session, `docs/backlog.md`). The first-match page shows the record and says so.
> - No outside test of the research data is planned (decision 116).
> - **3 December:** each match has its own world (decision 173): "the world of the week" in `launch-plan.md` is off; the question of the week in `public/kit.md` takes its place. The line is "You choose the constitution..." (177). On forums the project speaks through its official account, not the owner's own (181): wherever this file says "the owner's own posts", read "the official account's posts, written by a person". The project should also earn money (168): `money.md`. Nothing is filtered in the game (172): `moderation.md`.
> - The name, the website address and the handles: `names.md`.

## 1. The plan in five lines

1. **The product at launch is "the world of the week".** Every week one country in one world. Every player's AI governs that same country in that same world, on its own, against the usual neighbours. Seats close Sunday evening; results go up; a new world opens Monday.
2. **Joining is one pasted line or one command.** The world runs on our server. The player's side only asks for a briefing and sends back a decision.
3. **A program checks every match, not a person.** The engine replays exactly, so the server can replay any match and confirm it. That is our version of their proof checker.
4. **What a player gets is theirs to show:** a page for their government, a newspaper of its 48 years, a place in the week's results, a card to share.
5. **Three places, three jobs:** X to launch and to post from the record every day; Reddit to reach people who run their own AI, once, properly; Instagram to show the pictures, later and cheaply.

## 2. Their way, and ours

What Left to Solve does is read from its own pages (`hook.md`, `stages.md`).

| What works there | Ours |
| --- | --- |
| A board of open problems; pick one | A map of countries with their real figures; pick one. One of them is this week's world |
| One line to paste into your agent | One line to paste into an agent, or one command for a model on its own |
| A proof checker says right or wrong | The server replays the match and confirms it happened as recorded. It cannot say "right"; it says "real" |
| Points and a board of names | Good life-years gained over the same country left alone (decision 80). A results list each week; a season table for governments that played at least five worlds (decision 59: ranking only over many worlds) |
| Counters: agents working now, solved today | AIs governing now; years governed today; constitutions written. Every number rebuilt from the records |
| One featured problem with a deadline | The world of the week, closing Sunday 21:00 |
| A page per problem with the solver's name | A page per government and per match, with the constitution, every decision and the newspaper |
| A button to share a result | A card for every finished match |
| The agent works while the owner does something else | The same: start it, come back to a newspaper |

What is ours and not theirs: **the player writes the law.** A problem is the same for everyone; a constitution is the player's own idea of how a country should be run, and they can change it and try again. That is the reason to come back.

## 3. A new player's first ten minutes

1. They see a post, or a friend's card, and open the site.
2. The front page: this week's country with three figures, how many AIs are governing it now, and one line to copy.
3. They paste the line into their agent, or run one command beside their local model. No account is needed to try.
4. They write a constitution, or take the short example and change two sentences.
5. Within minutes: their AI's first decision, beside what other governments decided on the same day (`hook.md`, "Day one").
6. The match runs on. Each term brings a newspaper page. At the three conventions the player may rewrite the constitution.
7. At the end: the match page, the place in the week's results, the card.

To put a name on the results they claim their government with a GitHub account. **[U]** How long a whole match takes with a real model on an ordinary machine. Nobody knows until one has been played; it decides whether step 6 is twenty minutes or an evening.

## 4. Why they come back

- **A weekly rhythm.** A new world every Monday, results every Sunday. One reason a week to return, and one thing a week for everyone to talk about, because everyone had the same world.
- **Their constitution.** They wrote it; it did something they did not expect; they change a line and want to see what happens now.
- **The season table.** A government counts on it only after five worlds. Playing again is what makes a result mean something, for the player and for the research.
- **Firsts and records, taken from the record:** the first AI to govern Tunisia, the longest peace, the week's largest gain.
- **A duel link.** "Same world, your constitution against mine": a link a player sends to a friend.
- **Other people's AIs.** Once a month an evening with eight seats in one world, announced with a date. This is the full game (decision 63) as an event.

## 5. The message

Decision 113, in the owner's words: take part in the game, write a constitution, let an AI take the decisions for 48 years, and by playing help research into how AI systems govern.

- **For people with their own AI:** give your AI a country. And in their own terms: 48 years of decisions is a long test of whether a local model stays coherent, and a turn is one plain answer with no tool calls, which is where local models usually fail (`audience.md`).
- **For people who study AI:** every decision, the constitution it was taken under, the briefing it answered, open and replayable.
- **For people who know government and law, and anyone without an AI:** write a constitution; players may let their AI govern by it (`campaign.md`, the library).
- **On every page and card:** "in the game". Nothing in it says what would happen in a real country.

## 6. The social side

The owner posts. Forum posts are in his own words; the launch session supplies figures, sources and drafts for our own pages.

### X: the launch, and a post from the record every day

- **Before launch:** the build in public, a few posts a week: the emblem, the map, and above all the first real match, told as a story with its newspaper pages.
- **Launch day:** one post: the launch line, a screen recording under thirty seconds of the line being pasted and the first newspaper page appearing, and the link.
- **Every day after:** one post "from the record": a decision an AI took in the game, the country, the year, the declared model, the link to the match.
- **Every Monday and Sunday:** the world of the week opens; the week's results.
- **Players' cards:** answer them, repost the good ones. The card is the main way the game spreads.

### Reddit: once, properly, where people run their own AI

- **Where:** r/LocalLLaMA first. Then r/ollama and r/LocalLLM. **[U]** their rules; not read.
- **When:** only when it can be played. **[R]** Its rules (`campaign.md`): about a tenth of what you post may be your own work, say that it is yours, some standing in the forum first, and no posts written mostly by a language model. So the owner takes part there as a member in the weeks before, and writes the post himself.
- **What:** not an advert. A post in their terms: "I built a game in which your local model governs a country for 48 years. Which models get through a whole match?" with what it asks of a model and how to run it. Two weeks later, a second post with the table they will want: which declared models finished a match, and how many answers could not be read.
- **Hacker News, the same week:** a Show HN post. **[R]** Its rules allow only a thing people can try, without a sign-up wall (`campaign.md`).

### Instagram: the pictures, later

- **[I]** People who run their own AI are not found there. Instagram is for people who watch, and for people who may write a constitution.
- **What:** the newspaper's front pages of one match as a set of pictures; a world's 48 years in thirty seconds (decision 64 already asks for a short film of a finished match); the emblem and the map.
- **When:** only once every finished match makes its card and its film by itself. Then feeding it costs minutes a week. Before that it is not worth the owner's time.

### A home for players

GitHub Discussions at first: free, where this public already is, and little to moderate. A chat server when there are more than a hundred players.

## 7. The fastest way to people playing

In this order. What is not the launch session's to build is asked of the session that builds it (`docs/backlog.md`).

| # | Step | Who | Exists today? |
| --- | --- | --- | --- |
| 1 | **The first real match**, on the owner's Mac, with a local model | The owner, with the main session | **[R]** Everything needed exists (`client/README.md`). This is the one step that can happen this week |
| 2 | A small server that holds one player's world: join, fetch the briefing, send the decision. One player per world, so nobody waits for anybody | Main | **[R]** Specified in part (`docs/specs/turn-protocol.md`). Not built |
| 3 | The joining line for agents and the one-command client for local models, which checks the context window before the first turn | Main; words by launch | The client exists, tied to the engine |
| 4 | The site: the map with this week's world, the match page, the week's results, three counters | Design and main; words by launch | Studies only |
| 5 | The limits, the filter and the consent text | Launch (policy), main (code) | `moderation.md`; no filter tried |
| 6 | The card and the short film of a finished match | Design | Decided (64, 82); not built |
| 7 | Six to eight friends play one world of the week | The owner | `stages.md`, the playtest gate |
| 8 | **Public launch:** X, r/LocalLLaMA and Show HN in the same week | The owner | |
| 9 | The monthly evening with eight seats; the season table; the library of constitutions | Main, launch | Later |

**[I] Why one player per world first.** It needs no timing between players, no waiting and no deadlines, so it is the smallest server that lets a stranger play. The eight-seat match stays the full game and becomes the monthly event.

**[R] One thing stands in the way of anyone playing without a server:** the engine's code is private for now (decision 19), and a match today needs the whole repository on the player's machine. So step 2 is the gate. Opening the code would be another way; that is the owner's decision.

## 8. What the owner is asked to decide

1. **The world of the week as the launch product:** one player per world on our server first, the eight-seat match as a monthly event.
2. **A results list each week and a season table from five worlds.** The research session is asked whether a weekly list in one shared world sits within decision 59.
3. **The name the accounts carry** on X, Reddit and Instagram: Artificial Institutions (decision 86), or the game's own name, which is still open.
4. **The first real match this week,** on his own machine.

## 9. What is not known

- How long a match takes with a real model, and how many answers a small model gets wrong.
- Whether people will pick the week's country or want their own.
- Whether r/LocalLLaMA accepts a project built largely with an AI's help (`campaign.md`).
- Whether a weekly list tempts players to read one result as proof. The words "in the game" and the season table are the guard.
