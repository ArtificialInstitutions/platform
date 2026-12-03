# Sanctions and repression: sources checked, 3 December 2026

How I read: every page came through a fetch tool that returns a summary of the page, not the page itself. Figures are as that reading gave them, with table and page where it gave one. Numbered sources [n] are listed at the end. "My arithmetic" marks numbers I worked out.

## A. The seven unchecked studies

All seven exist as cited; the entries only lack issue and page numbers, given below.
The four cited in relations.md are supported in direction. The other three are cited in files I was not allowed to open, so their claims are not checked.

| Study | Exists as cited | Claim | What I read |
| --- | --- | --- | --- |
| Shkolnikov, McKee and Leon (2001) | Yes. The Lancet 357(9260), 917-921 | Not checked (engine text not seen). Finds: Russian life expectancy fell 1987-1994 and recovered 1994-1998, mostly through alcohol-related deaths of middle-aged adults | Abstract [1] |
| Cutler, Deaton and Lleras-Muney (2006) | Yes. Journal of Economic Perspectives 20(3), 97-120 | Not checked. A review: nearly 30 years of life expectancy gained in rich countries in the 20th century; no single theory explains it | Abstract [2] |
| Ghobarah, Huth and Russett (2003) | Yes. American Political Science Review 97(2), 189-202 | Not checked. Finds: death and disability in 1999 from the lingering effects of the civil wars of 1991-97 about equal the direct toll of all wars in 1999; women and children hit most | Abstract [3] |
| Collier and Hoeffler (2007) | Yes. Oxford Bulletin of Economics and Statistics 69(1), 1-27 | Supported in direction, size differs. Neighbours' military burden has a coefficient of 0.603 (SE 0.109) on a country's own; the engine uses 0.15 (0 to 0.35) | Abstract [4]; working-paper version, Table 1, p. 5 [5] |
| Dunne and Perlo-Freeman (2003) | Yes. International Review of Applied Economics 17(1), 23-48 | Supported in direction: military burden depends on neighbours' spending, in and after the Cold War. Coefficient not read | Abstract [6] |
| Felbermayr et al. (2020) | Yes. European Economic Review 129, article 103561 | Supported: 729 cases, 1950-2016, each with type, objective and success. It leaves out threats | Abstract [7]; authors' summary [8] |
| Morgan, Bapat and Kobayashi (2014) | Yes. Conflict Management and Peace Science 31(5), 541-558 | Supported: 1,412 cases, 1945-2005, with sender, issue and outcome | Accepted manuscript, full text [9]; abstract [10] |

Note on Collier and Hoeffler: 0.603 relates levels of spending in five-year averages, not a response to a rise; the published tables were not read.

## B. Sanctions

No published source I reached gives the three rates; they remain design choices until someone counts in the data files.
On cost, the evidence supports one cost that depends on who sanctions and how much trade is cut, not a sum over countries.

**How often.** No count of "wars begun followed by sanctions" or "repression years followed by sanctions" turned up. What is published:

- TIES: 845 of 1,412 cases were imposed, the rest only threatened; 48% were trade disputes (manuscript p. 9) [9].
- GSDB release 4: 1,547 cases, 1950-2023. Human rights is the most cited aim (455 cases), then democracy (400). No counts for "end war" or "prevent war" in the text [11].
- Von Soest and Wahman (2013, GIGA Working Paper 230): 532 of 2,079 authoritarian country-years, 1990-2010, were under US or EU sanctions [12]. That is a stock (about 26%, my arithmetic), not a yearly rate of new sanctions. The journal version (2015, Journal of Peace Research 52(1), 17-31) says in its abstract that coups trigger sanctions most reliably and that some highly repressive regimes were never sanctioned [13].
- Hufbauer, Schott, Elliott and Oegg (2007, Peterson Institute, ch. 6, Table 6.1, p. 159): 19 of 204 observations aimed to disrupt a military adventure; 21% of those succeeded [14].

**By whom.** The US is primary sender in a bit over 48% of TIES cases (p. 10) [9] and in almost half of GSDB cases in most years; the EU in about a tenth; the UN had 26 cases in force in 2023 [11]. The engine gives each of the eight largest economies the same chance. The data say senders are far more concentrated than that.

**How long, and lifting.**

- TIES: ended cases last 2.43 years on average; 49.4% end within a year, 95% within 8.92 years (pp. 9-12). Ongoing cases are left out, so this is too short [9].
- GSDB: sanctions of the 2010s that ended lasted 2.7 years on average; those of the 1950s over 13 (pp. 9-10) [11]. About 49% of cases are lifted within three years (Kwon, Syropoulos and Yotov 2020, working paper, footnote 8) [15].
- Hufbauer et al., Table 6.8, p. 171: 4.4 years where sanctions worked, 8.4 where they failed [14].
- Bernstein, Meyer, O'Rourke and Schularick (2025, DIW Discussion Paper 2148, p. 4): mean six years, median three [16].

The engine's lifting three years after the cause ends is inside these.

**Cost to the target's income.**

- Neuenkirch and Neumeier (2015), abstract: UN sanctions take more than 2 points off yearly growth for 10 years, 25.5% in all; US sanctions 0.75 to 1 point for seven years, 13.4% in all [17]. The entry in literature.json matches. A later survey reports the US total as not statistically significant (Djankov and Su 2024, LSE FMG Discussion Paper 913) [18]; I could not open the paper's tables to confirm.
- Gutmann, Neuenkirch and Neumeier (2023, Journal of Comparative Economics 51(4), 1214-1231), working-paper version: growth falls 1.32 points in year one and 1.50 in year two, 2.82% in all; no recovery in the three years after lifting; nothing significant after 1991 (pp. 13, 21; Table B2) [19] [20].
- Hufbauer et al., Table 6.6, p. 170: average cost 3.3% of the target's GNP where sanctions worked, 1.6% where they failed [14].
- Kwon, Syropoulos and Yotov: each further sanction in force lowers income per person by about 0.19% to 0.23% that year; no significant effect over ten years (Table 8, p. 27) [15].
- Trade: the first GSDB paper puts Iran's loss of trade with sanctioners near 55%, and its gain in real income per person from ending sanctions near 4.2% [8]. Complete trade sanctions cut trade between the two countries by about 58% (Kwon, Nagengast, Yoon and Yotov 2026, Bundesbank Discussion Paper 06/2026) [21].

**Add up, or one cost?** No study I found tests whether cost grows with the number of senders. What they do show:

- UN sanctions cost about twice US sanctions, not many times more [17].
- Bernstein et al. find the cost follows the share of the target's trade under sanction: about 0.3 points of income per person over five years for each 1% of GDP in sanctioned trade (pp. 16-17) [16].
- Multilateral sanctions hit harder than unilateral ones (Felbermayr, Morgan, Syropoulos and Yotov 2024, working paper, p. 12) [11].

So six sanctioners at once resemble one multilateral case. The simulation's sixth of income sits below the UN figure of 25.5% and far above the 1.6% to 3.3% of Hufbauer et al. and the 2.8% of Gutmann et al. Its rule, though, gives each single country about 3% (my arithmetic), which is a whole average episode in Hufbauer et al. A cost set by the share of the target's trade the sanctioners hold, with a ceiling, fits the evidence better than a sum.

## C. Repression

The evidence supports an effect on life satisfaction of the simulation's size or smaller, and zero cannot be ruled out.
The link between felt freedom and satisfaction is solid across countries; what regime change itself does is not.

Two good life-years of 43 is 4.7%. If it all came through satisfaction, that is about 0.28 ladder points at a life expectancy of 72 (my arithmetic).

**For an effect of about this size.**

- World Happiness Report 2023, Statistical Appendix, Table 8, p. 18: the share satisfied with their freedom to choose (0 to 1) has a coefficient of 1.331 (SE 0.297) on the ladder; 1,964 country-years, 2005-2022 [22]. This is an association, not a proven cause.
- Gallup: in Myanmar that share fell from 82% in 2020 to 63% after the 2021 coup [23]. Times 1.331 gives 0.25 ladder points (my arithmetic).
- WHR 2020, chapter 2: freedom accounts for 0.27 of the 4.16 points between the top ten and bottom ten countries [24].
- Frey and Stutzer (2000, Economic Journal 110(466), 918-938), working-paper version, Table 1: one index point more direct democracy (cantons range from 1.75 to 5.69) raises the share "completely satisfied" by 2.8 points; about the effect of one income band [25] [26]. Swiss cantons, not repression.
- Dorn, Fischer, Kirchgässner and Sousa-Poza (2007, Social Indicators Research 82(3), 505-526), abstract: democracy and happiness are positively linked in 28 countries after controls for income and culture, more so in old democracies [27]. Coefficient not read.
- Inglehart, Foa, Peterson and Welzel (2008, Perspectives on Psychological Science 3(4), 264-285), abstract: happiness rose in 45 of 52 countries, 1981-2007 [28]. The part on free choice was not reached.

**Against, or smaller.**

- Prati (2024, Economics and Sociology 17(1), 11-22): 166 countries, 2005-2021; autocratization episodes show no significant effect on the ladder; democratization shows +0.18 in one year only (Table 1, p. 15) [29].
- Akkemik, Çiçek, Horioka and Niimi (2020, Applied Economics Letters 27(16), 1371-1375), working-paper Table 1: after Turkey's failed coup and emergency rule, satisfaction fell from 3.834 to 3.732 on a 1-5 scale; happiness barely moved [30] [31].
- The same four authors as [27] re-examined Frey and Stutzer (2008, Journal of Happiness Studies 9(2), 227-255) [32]. No abstract was available. From memory, not checked: the effect weakens with controls for language and culture.

**Income.** Acemoglu, Naidu, Restrepo and Robinson (2019, Journal of Political Economy 127(1), 47-100), abstract: democratization raises income per person by about 20% in the long run [33]. That measures gaining democracy, not repression, and the reverse is not shown there.

**Honest answers.** Shen and Truex (2021, British Journal of Political Science 51(4), 1672-1684): in most authoritarian systems people do not skip sensitive questions more than in democracies; they do where the executive faces no election [34]. That is about questions on the regime, not on one's own life. Nothing I found measures how far reported satisfaction is inflated under repression.

## Searched for

Each study by title; TIES and GSDB descriptive figures; sanction duration and lifting; sanctions after war onset; triggers of human-rights sanctions; cost by number of senders; null results for democracy and life satisfaction; self-censorship in surveys; satisfaction after coups and crackdowns. Not searched: retraction notices for each paper.

## What would prove this wrong

- A count in the TIES or GSDB files showing that a war begun is sanctioned by large economies much more or less often than half the time, or severe repression much more or less than 8% a year.
- A study finding that the target's loss grows in step with the number of sanctioning countries, at a given share of trade cut.
- A panel study with a credible design finding that a crackdown lowers the ladder by well over 0.3 points, or surveys with protected answers showing satisfaction overstated under repression.

## What I could not verify

- The three rates: no source read gives them.
- The engine's use of Shkolnikov, Cutler and Ghobarah: in files outside my permission.
- Neuenkirch and Neumeier's tables, GSDB release 3's text (Syropoulos et al. 2023), Inglehart et al.'s text, and Flavin's paper on democratic quality: the fetches were refused (open.uni-marburg.de handle 10.17192/es.2024.0326; ifo.de cesifo1_wp10101.pdf; scispace.com copy of Inglehart et al.; wpmucdn.com copy of DemQual_SWB; econpapers page for European Economic Review 129).
- Kirilakha et al. (2021): only the authors' column was read (1,101 cases, 1950-2019; US share over 35%) [35].
- GSDB counts for sanctions aimed at ending or preventing war.
- Published tables of Collier and Hoeffler, Frey and Stutzer, Gutmann et al.: working-paper versions read instead.
- Page numbers for TIES are those of the manuscript, not the journal.

## Sources

1. https://www.demogr.mpg.de/en/publications_databases_6118/publications_1904/journal_articles/changes_in_life_expectancy_in_russia_in_the_mid_1990s_564
2. https://econpapers.repec.org/RePEc:aea:jecper:v:20:y:2006:i:3:p:97-120
3. https://ideas.repec.org/a/cup/apsrev/v97y2003i02p189-202_00.html
4. https://econpapers.repec.org/RePEc:bla:obuest:v:69:y:2007:i:1:p:1-27
5. https://msuweb.montclair.edu/~lebelp/PSC643IntPolEcon/CollierArmsRaceswps2927.pdf
6. https://econpapers.repec.org/RePEc:taf:irapec:v:17:y:2003:i:1:p:23-48
7. https://researchdiscovery.drexel.edu/esploro/outputs/journalArticle/The-global-sanctions-data-base/991019168631304721
8. https://voxeu.org/article/global-sanctions-data-base
9. https://eprints.whiterose.ac.uk/126201/3/TIESupdateRR11.25.2013.pdf
10. https://ideas.repec.org/a/sae/compsc/v31y2014i5p541-558.html
11. https://lebow.drexel.edu/sites/default/files/2024-12/wp2024001-economic-sanctions.pdf
12. https://core.ac.uk/download/71740393.pdf
13. https://lup.lub.lu.se/record/4913954
14. https://www.piie.com/publications/chapters_preview/4075/06iie4075.pdf
15. https://conference.nber.org/conf_papers/f144243/f144243.pdf
16. https://www.diw.de/documents/publikationen/73/diw_01.c.991250.de/dp2148.pdf
17. https://econpapers.repec.org/RePEc:eee:poleco:v:40:y:2015:i:pa:p:110-125
18. https://fmg.ac.uk/sites/default/files/2024-09/DP913.pdf
19. https://www.uni-trier.de/fileadmin/fb4/prof/VWL/EWF/Research_Papers/2021-03.pdf
20. https://econpapers.repec.org/RePEc:eee:jcecon:v:51:y:2023:i:4:p:1214-1231
21. https://www.bundesbank.de/en/publications/research/discussion-papers/from-imposition-to-lifting-estimating-the-effects-of-sanctions-over-their-lifecycle-925538
22. https://files.worldhappiness.report/WHR23_Statistical_Appendix.pdf
23. https://news.gallup.com/poll/389432/post-coup-myanmar-press-personal-freedom-nosedive.aspx
24. https://worldhappiness.report/ed/2020/social-environments-for-world-happiness/
25. https://webspace.qmul.ac.uk/fcornaglia/institutions.pdf
26. https://econpapers.repec.org/RePEc:ecj:econjl:v:110:y:2000:i:466:p:918-38
27. https://link.springer.com/content/pdf/10.1007%2Fs11205-006-9048-4.pdf
28. https://fis.leuphana.de/en/publications/development-freedom-and-rising-happiness-a-global-perspective-198/
29. https://cris.unibo.it/retrieve/49412c74-2c8d-496a-9dd3-cd4de6bd9b02/Impact%20of%20episodes%20of%20regime%20transformation%20on%20subjective%20well-being%20A%20panel%20event%20study.pdf
30. https://www.iser.osaka-u.ac.jp/library/dp/2019/DP1067.pdf
31. https://ideas.repec.org/a/taf/apeclt/v27y2020i16p1371-1375.html
32. https://ideas.repec.org/a/spr/jhappi/v9y2008i2p227-255.html
33. https://www.nber.org/papers/w20004
34. https://www.cambridge.org/core/journals/british-journal-of-political-science/article/in-search-of-selfcensorship/BC47657718E97A0BBED98CC391F06F88
35. https://cepr.org/voxeu/columns/global-sanctions-data-base-mapping-international-sanction-policies-1950-2019
