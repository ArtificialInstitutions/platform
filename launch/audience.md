# Who: people who run their own AI, in their own words

Status: reading of 1 December 2026 · Kept by the launch session · Marks: see `README.md`

The owner does not rank the audiences (decision 107). This file is about the one group that can play today: people who already run a model on their own machine. Researchers and watchers are not covered here.

## Pass line (written before the collecting was finished)

At least 30 sentences, from at least 25 different people, on at least 5 different pages, each with its link; at least 8 of them about what stops people; none from a seller's own page. Written after the first two pages had been read (24 sentences), before the other eight.

**Result: 43 sentences, 39 named people and 4 unnamed, 10 pages, 17 about what stops them. Passed.**

## The sentences

Each is one fragment of at most 14 words from one person, copied as the page gave it. "Check" says how the wording was confirmed: **2** = read twice, the second time asking only whether the exact words stand on the page; **S** = the words also stood in a search result; **1** = read once.

Pages:

- **A** Ask HN: Who uses open LLMs and coding assistants locally? https://news.ycombinator.com/item?id=45771870
- **B** Experimenting with local LLMs on macOS (comments) https://news.ycombinator.com/item?id=45168953
- **C** Ask HN: How do you use local LLMs? https://hn.nuxt.dev/item/43125486
- **D** Ask HN: Are you running local LLMs? What are your key use cases? https://hn-341ss1ggs-svelte.vercel.app/item/44837130
- **E** Setup for Ollama and Gemma 4 on a Mac mini (comments) https://hn.nuxt.dev/item/47624731
- **F** Show HN: I taught LLMs to play Magic: The Gathering against each other https://hn.svelte.dev/item/47049227
- **G** Level1Techs: Local setups, applications and experiences https://forum.level1techs.com/t/local-setups-applications-and-experiences/251833
- **H** r/LocalLLaMA: What do you use your local LLM for? (mirror) https://lr.eu.psf.lt/r/LocalLLaMA/comments/16954fj/what_do_you_use_your_local_llm_for
- **J** r/LocalLLM: Seriously, how do you actually use local LLMs? (mirror) https://reddit.birdcat.cafe/r/LocalLLM/comments/1jcbu34/discussion_seriously_how_do_you_actually_use/mi2foec/?context=3
- **K** Product Hunt: AI Diplomacy https://www.producthunt.com/products/ai-diplomacy?embed=true

### What they do with it

| # | Who | Page | Their words | Check |
| --- | --- | --- | --- | --- |
| 1 | fm2606 | A | "I created a RAG agent to hold most of GCP documentation" | 2 |
| 2 | toogle | A | "I built a custom code-completion server" | 2 |
| 3 | dust42 | A | "When giving well defined small tasks, it is as good as any frontier model." | 2 |
| 4 | vorticalbox | B | "Running model locally allows me to not worry about the information I feed it." | 2 |
| 5 | jondwillis | B | "I use, or at least try to use local models while prototyping/developing apps." | 2 |
| 6 | bityard | B | "Defining words, looking up unicode symbols for copy/paste" | 2 |
| 7 | segmondy | B | "I vibed rough 1300 lines of C server code" | 2 |
| 8 | henry_flower | C | "to generate a .txt file alongside every photo I take" | S |
| 9 | ud0 | C | "I use Deepseek via LLM studio for reading sensitive/non-sensitive docs, contracts" | 1 |
| 10 | incomingpain | D | "Python coding is practically the only usecase for local for me." | 1 |
| 11 | wfy34578 | G | "I have Gemma3:27b loaded and have mostly just been poking it" | 1 |
| 12 | a_beautiful_rhind | H | "So far nothing productive, only fun." | S |
| 13 | not shown | J | "It's probably a fool's errand, but it's fun and I enjoy it." | S |

### What they want to try

| # | Who | Page | Their words | Check |
| --- | --- | --- | --- | --- |
| 14 | firefax | A | "my goal is to run the most powerful one I can" | 2 |
| 15 | scosman | A | "I'd run locally if I could without compromise." | 2 |
| 16 | neo_doom | E | "Are the open models good enough to run locally and replace the Claude workload?" | 1 |
| 17 | jrm4 | E | "I'm especially curious as to if I'm missing out on better performance?" | 1 |
| 18 | hazzaaa3 | G | "will experiment on a 3090, 2080 super, and offloading on a 64gb of ram" | 1 |
| 19 | not shown | G | "Maybe I’ll use it for helping me create my D&D campaigns." | S |
| 20 | lbhdc | D | "If anyone knows a good library for interacting with a local model" | 1 |
| 21 | benbayard | F | "I wanted a way to goldfish my decks against many kinds of decks" | 1 |
| 22 | oflannabhra | F | "allow LLMs to pilot user decks to evaluate changes to the deck" | 1 |
| 23 | orsorna | F | "you could formally benchmark decks against each other enmasse" | 1 |
| 24 | kenforthewin | F | "I find it entertaining both to play the games" | 1 |
| 25 | hansy | F | "if there's a way I can contribute our game data to you" | 1 |
| 26 | not shown | K | "I want to see the LLMs hooked up to Civilization next!" | S |

### What stops them

| # | Who | Page | Their words | Check |
| --- | --- | --- | --- | --- |
| 27 | lreeves | A | "can't imagine doing it on a laptop" | S |
| 28 | mark_l_watson | A | "I only have a 32G M2 Mac so I have to use Ollama Cloud" | 2 |
| 29 | ThrowawayTestr | A | "I can only get a few tokens/s on my machine" | 2 |
| 30 | simonw | A | "I haven't found a local model that fits on a 64GB Mac" (the sentence goes on) | 2 |
| 31 | andai | A | "gpt-oss-120b keeps stopping for me in Codex." | 2 |
| 32 | drusepth | B | "can't even run a 235B model unless it's extremely quantized" | 2 |
| 33 | punitvthakkar | B | "they are limited and quite limiting" | 2 |
| 34 | colechristensen | E | "it's not clear if it's the model or ollama." | S |
| 35 | milchek | E | "it failed over and over on tool calls." | 1 |
| 36 | alfiedotwtf | E | "tooling sucks when the tooling definitions itself come close to 4096!" | 1 |
| 37 | dimgl | E | "for anything even remotely complex these models seriously struggle." | 1 |
| 38 | ryandrake | E | "I feel like I'm always waiting for llama.cpp to load models" | 1 |
| 39 | not shown | E | "Literally locked up computer and had to reboot." (LM Studio, an M5 with 32 GB) | S |
| 40 | doppelgunner | D | "still refuses to clean up its own context window" | 1 |
| 41 | danielvinson | F | "I don't think any of the results are valid" | 1 |
| 42 | chc4 | F | "but it doesn't inspire much confidence." | S |
| 43 | Imnimo | F | "it doesn't seem to be able to understand why things are happening" | 1 |

## What this says

- **[I] The daily use is small and practical:** code, private documents, little chores (1 to 10). Nobody in these pages runs a model to learn how it behaves.
- **[I] A visible share has a model loaded and nothing to do with it:** "poking it", "only fun", "a fool's errand" (11 to 13), a campaign for a tabletop game as the next idea (19). This is the opening for us: a thing to do with a model you already have, that is more than a chat.
- **[I] The question they keep asking is "how good is mine?"** (14 to 17). A match answers a different question, what the model does, and a single match says nothing about how good it is (`docs/research/validity.md`, one match is one draw of luck). The words on the site must not let a player read a result as a rating.
- **[I] Where a game exists, people want to bring their own thing to it:** their own deck, tested many times (21 to 23). The constitution is our deck. "Many times" is the request, and it is also what the research needs (decision 59).
- **[R] One person offered game data unasked** (25). **[I]** Giving to a shared record is a motive for some; how many is **[U]**.
- **[I] What stops them is the machine and the plumbing, in this order of how often it came up:** memory and speed (27 to 30, 32, 38, 39), tool calls and formats failing (31, 34, 35, 37), the context window (36, 40).
- **[I] Projects where language models play a game meet distrust of what a result means** (41 to 43).

## What it means for the launch

| Finding | What follows | Who can show it is right |
| --- | --- | --- |
| **[R]** A question to the model is 3,500 to 5,000 tokens and Ollama's default window can be 4,000 (`client/README.md`). **[R]** People hit that wall elsewhere (36, 40) | **[I]** The first failure of a new player is a question cut short without a word. The join must check the window before the first turn, not explain it in a README | The join timed on a clean machine (`stages.md`): the count of cut turns |
| **[R]** A turn is one JSON object, with no tool call (`docs/specs/turn-protocol.md`). **[R]** Tool calls are what fail for local models (31, 34, 35) | **[I]** This is a strength worth saying in plain words: "your model only has to answer" | The share of turns readable at the first try, per model, from match records |
| **[R]** Speed complaints (29, 38) | **[I]** How long a match takes on a common laptop decides whether anyone finishes one. It is **[U]** until a real model plays | The first real match on the owner's Mac: minutes per turn, in the record |
| **[R]** Distrust of results (41 to 43) | **[I]** Every match page says what a result is and is not, next to the result, not in a footnote | The research session's reading of the page against `validity.md` |
| **[R]** "Only fun" (12, 13) | **[I]** Fun is a reason to come that needs no claim at all. The sentence may lead with the game | The message test, or sign-ups on the holding page (`sentence.md`) |

## What this does not say

- **[U] Whether anyone wants this game.** No page read here asks for a government game. The sentences show a public with models and time, not a demand.
- **[U] How many such people there are.** Nothing here counts them.
- **[I] The sample leans one way.** English only; six of ten pages are Hacker News or its mirrors; only people who comment; pages picked by me from search results. Reddit, where most of this public talks, was read on two mirrors for two sentences.
- **[I] Check "1" is the weakest part.** 15 sentences were read twice and 9 stood in a search result; 19 were read once through the tool. Before any of them is used in public, open the page and read the line.
