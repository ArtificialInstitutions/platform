# The money

Status: proposal, 1 December 2026 · Kept by the launch session · Marks: see `README.md` (in the audience pull request): **[R]** read in the source, **[I]** inferred, **[U]** unknown

The order is decided (decision 108): the owner pays for the beta, then backers pay for hosting and computing with a public ledger and no say over results, then grants after the first data release. This file puts numbers under that order. I am not a lawyer or a financial adviser; the licence part says what the texts say and where to read them, not what a court would say.

## Pass lines (written before the figures were worked out)

1. Every price has a link and the day it was read, or is marked unknown.
2. The sheet gives a cost per match and per 100 players a month, with the hours of reading in it.
3. The first real invoice, when there is one, is within a quarter of the sheet. If not, the sheet was wrong.
4. For each licence: the address of the text, the sentence that binds us, and what it means for one concrete thing we do.
5. Three funding calls read on the funder's own page: who may apply, deadline, amount. A call that is closed or does not fit is reported as such, not dressed up.

Results: 1, 2, 4, 5 below. 3 waits for an invoice.

## 1. What it costs

### The server

**[R]** The server runs the world, not the models; a match of 72 years takes about five seconds of one processor core (`docs/specs/turn-protocol.md`). **[I]** So computing is not what limits us; the monthly rent is a fixed cost, whatever the number of matches.

Prices before tax, read on 1 December 2026 from three trackers of Hetzner's list prices, not from Hetzner's own page (**[U]** there):

| Server | A month | Read where |
| --- | --- | --- |
| 2 cores, 4 GB (CX23), with an address | €5.99 | **[R]** https://www.bitdoze.com/hetzner-cloud-cost-optimized-plans/ , https://ployz.dev/blog/hetzner-pricing |
| 4 cores, 8 GB (CX33), with an address | €8.99 | **[R]** same |
| 4 cores, 8 GB, the nearest plan that could be ordered in October (CPX32) | €35.99 | **[R]** first link |

- **[R]** The two cheap plans were listed as not available to order in the autumn of 2026 (first link; https://agentdeals.dev/hetzner-pricing-2026 , read by that site on 26 November).
- **[R]** The provider raised these prices twice in 2026; the small plan went from €3.99 to €5.49 (https://ployz.dev/blog/hetzner-pricing).
- **[R]** The spec's estimate of 30 November was 17 to 20 and 30 to 36 euros (`docs/specs/turn-protocol.md`). **[I]** The top of that range stands. The bottom may be lower, if a small plan can be ordered on the day.
- **[I]** With Dutch VAT of 21%: about **€7 to €44 a month**.
- **[U]** The domain name: no price read today. **[U]** E-mail for sign-in and notices. **[U]** Backups.

### Per match and per 100 players

**[I]** All of this table: arithmetic on the prices above and on two assumptions that only a playtest can replace. A match has eight seats (`docs/specs/turn-protocol.md`). "Players" are accounts that play in that month.

| | 100 players, one match each | 100 players, four matches each |
| --- | --- | --- |
| Matches a month | 13 | 50 |
| Server, a month, before tax | €6 to €36 | €6 to €36 |
| Server, per match | €0.46 to €2.77 | €0.12 to €0.72 |
| Server, per player | €0.06 to €0.36 | €0.06 to €0.36 |
| Texts to read: constitutions and their revisions | up to 400 | up to 1,600 |
| Reading, in hours | about 8 | about 33 |

The reading is the cost that matters. How the hours were reached:

- **[R]** Every constitution text and every revision is published (decision 68), and a player may revise at three conventions (`client/README.md`): up to four texts per seat.
- **[R]** The public feed shows an AI's hateful words as neutral facts and keeps the wording in the research archive only (decision 84). **[I]** So the AI's statements need no reading before the public feed; the constitutions do.
- **[I]** Assumed: two minutes for a first text, one minute for a revision, so **five minutes per seat** if a player revises every time. This is a guess. The friends' playtest measures it (`stages.md`, failure 9).
- **[I]** At four matches a player, 33 hours a month is most of a working week for one person. That is the size at which the owner cannot do it alone and the beta needs either a filter that holds back only what looks wrong, or a second reader.
- **[R]** OpenAI says its moderation endpoint is free for users of its API (https://help-lb.openai.com/en/articles/4936833-is-the-moderation-endpoint-free-to-use). **[R]** An answer on its forum says free use is meant for checking what goes into and out of its own models (https://community.openai.com/t/can-the-moderation-api-be-used-or-non-openai-related-content/566304/2). **[U]** Whether we may run players' constitutions through it; read its terms before building on it. **[U]** Which open filter would do instead.
- **[U]** The privacy check itself (decision 68): what the law asks of a site that publishes users' texts with an account name, and what it costs to have that read by someone qualified. Not priced; it comes before the beta.

### When the project itself runs models

Not in the beta. For the laboratory track and a league with checked models:

- **[R]** A match with eight seats and one turn a term is about 100 calls of some 5,000 tokens (`docs/specs/turn-protocol.md`): about half a million tokens read per match, plus the answers.
- **[R]** The cheapest study gives one frozen situation to a model once per decision; telling a behaviour seen in 10 of 100 situations from one seen in 20 takes about 200 situations per arm (`docs/research/validity.md`, line 78). **[I]** Two arms: 400 calls, about two million tokens read, before repeats.
- **[U]** The price of those tokens: no price list read today. **[I]** On the owner's own machine with an open model the price is time, not money.

## 2. The licence terms that bind us

One short quote from each text; the rest is in my words. Read the pages before relying on this.

### V-Dem

- **Where:** https://v-dem.net/data/the-v-dem-dataset/ , read 1 December 2026; version 16, March 2026.
- **[R]** The licence is Creative Commons Attribution-ShareAlike 4.0. The page says "anyone is free to use, adapt, and share the data, including for commercial purposes".
- **[R]** Two conditions: credit V-Dem with the citation it gives, and share whatever is built from the data under the same licence.
- **[I] What it means for us:** earning money is not the issue. The issue is the data release: a table we publish that is built from V-Dem's figures goes out under the same share-alike licence, with their citation. That is decision 103. **[I]** A match record holds yearly figures that start from V-Dem's index, so the record's tables fall under it; say so in the datasheet. **[U]** How far share-alike reaches into tables that only sit beside those figures; a question for someone qualified before the first release.

### The IMF

- **Where:** https://www.imf.org/en/about/copyright-and-terms/index.md , section "Special Terms for Statistical Data", read 1 December 2026. The page shows no date of its own.
- **[R]** For its published statistics the IMF allows downloading, copying, building new works from the data, publishing and distributing.
- **[R]** Conditions: name the IMF as the source in the form the page gives (source, database name, link); do not change the data in a way that affects what it says; state any material change next to the citation; make a reasonable effort that people we pass it to keep to the same terms.
- **[R]** On earning money the page, as the reading tool gave it, tells users to "email copyright@imf.org to request permission" for any possible commercial reuse; and if data is sold on its own, buyers must be told it is free from the IMF.
- **[R]** Everything on the IMF's site that is not statistical data is for personal, non-commercial use only.
- **[I] What it means for us:** using the series in the engine and publishing match records built on them is allowed today, with the citation and a sentence saying the figures were transformed by a simulation. **[U]** Whether hosting paid by backers counts as commercial reuse. **[I]** The cheap way to know is the one decision 103 already names: one e-mail to that address before the first backer, with their answer kept in the repository. Until then, no backer.

### Still to list

**[R]** One map in the prototypes needs approval for commercial use and is to be replaced before anything is public (decision 85). **[U]** Whether any other dataset in `science/sources.json` restricts use once money comes in: asked of the research session with the audit, since the register is theirs.

## 3. Three funding calls, read in the original

Decision 108 puts grants after the first data release. These were read to learn what a funder asks, not to apply now.

| | NLnet: open call, and its Restack fund | SIDN fonds: Pioniers | Cooperative AI Foundation with Schmidt Sciences and others: "Scaling AI Safety for a Multi-Agent World" |
| --- | --- | --- | --- |
| Read at | https://nlnet.nl/funding.html , https://nlnet.nl/restack/ | https://www.sidnfonds.nl/faq | https://www.cooperativeai.com/grants/multi-agent-safety |
| Who may apply | **[R]** In principle anyone, private persons included | **[R]** A private person or a legal body, up to €10,000. Above that, legal bodies only, and through a themed call | **[R]** Universities and non-profit research bodies lead. A company may only be a partner. An independent researcher may apply but must find a non-profit to hold the money before it is paid |
| Amount | **[R]** €5,000 to €50,000 for a first project | **[R]** Up to €10,000 | **[R]** Up to 300,000 US dollars, or 300,000 to 1,000,000, over one to two years |
| Deadline | **[R]** 3 January 2027, 12:00 CET; then the 3rd of every odd month | **[R]** An answer in about six weeks. **[R]** No fixed date for this size, by a secondary page: https://www.clicknl.nl/en/regelingen/continuous-call-sidn-fund-for-pioneers/ . The fund's own page does not say so | **[R]** 8 August 2026. **Closed.** No later round is announced on the page |
| Conditions that bite | **[R]** Everything made must be published under a recognised free and open source licence, science as open access. **[R]** Restack leaves out projects built on generative AI unless they already have over a million users | **[R]** The main effect must be in the Netherlands. Not funded: a site, app or AI tool without real novelty; running costs; anything that does not share its results | **[R]** A lead outside the United States needs charitable status or its like |
| Does it fit? | **[I]** Not Restack. The general open call might, for the open record and its tools. **[R]** Our code is private for now (decision 19): that would have to change first | **[I]** The size fits a year or more of the server. The Dutch-effect condition is the hurdle: the game is for anyone anywhere | **[I]** The closest in subject: one of its four areas is test grounds for many agents. Not open, and it needs a university or non-profit in the lead |

### What the three say together

- **[I] No call open today fits the project as it stands.** That agrees with decision 108: grants come after there is something to show.
- **[I] Three things would make it fundable, and each is the owner's to decide:** an open licence for the code (decision 19 is "private for now"); a legal body, or a university or non-profit as partner; and a first data release as proof.
- **[I] The beta does not need a grant.** At €7 to €44 a month the server is not the problem; the reading hours are, and no call above pays for running costs.
- **[U] Computing credits from model makers** for the laboratory runs: no programme page was read today.

## Who or what shows this is right

| Part | Shown by |
| --- | --- |
| The server | The first invoice, against the table (pass line 3) |
| The reading hours | Minutes per seat, timed in the friends' playtest |
| The IMF | The IMF's own answer, in writing |
| V-Dem and the share-alike reach | Someone qualified, before the first release; V-Dem's own FAQ at https://www.v-dem.net/about/faq as a first reading |
| The funding calls | Each funder's eligibility page on the day, and its answer if the owner ever asks it a question. The launch session asks nobody (decision 110) |
