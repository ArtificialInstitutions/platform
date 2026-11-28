/* AI World simulation engine (concept version).
   Runs in a Web Worker in the browser and in Node for tests.
   Every rule here is listed in RULES with its evidence grade and sources. */
(function (root) {
"use strict";

// ---------------------------------------------------------------- rules (documentation shown on the site)
const R = (t, u) => ({ t, u });
const RULES = [
  { id: "growth-convergence", from: "institutions", to: "economy", title: "Catch-up growth depends on institutions",
    plain: "Each country starts at its growth rate of the past ten years. That momentum fades over about a decade, and growth then follows catch-up toward a level set by education and institutions.",
    formula: "Long-run growth = frontier growth (1.2% a year) + 1.5% × ln(steady-state income ÷ income). Steady state = frontier income × e^(0.1 × (schooling − 13)) × (0.4 + 0.6 × institutional quality). Institutional quality rises with rule of law and falls with corruption. Recent growth (Maddison Project, last ten years) weighs 0.9^years.",
    grade: "Strong", refs: [R("Barro & Sala-i-Martin (1992). Convergence. Journal of Political Economy 100(2).", "https://doi.org/10.1086/261816"), R("Acemoglu, Johnson & Robinson (2001). The colonial origins of comparative development. American Economic Review 91(5). Nobel Prize in Economics 2024.", "https://doi.org/10.1257/aer.91.5.1369"), R("Jones (2016). The facts of economic growth. Handbook of Macroeconomics.", "https://doi.org/10.1016/bs.hesmac.2016.03.002")] },
  { id: "education-income", from: "people", to: "economy", title: "Education raises income, slowly",
    plain: "Each extra year of schooling raises earnings, but the workforce only changes as new, better-educated cohorts enter it.",
    formula: "Average schooling moves 2% a year toward the level new cohorts reach. Income rises by 7% per extra year of average schooling (micro estimates are about 9%; national effects are smaller).",
    grade: "Strong", refs: [R("Psacharopoulos & Patrinos (2018). Returns to investment in education: a decennial review. Education Economics 26(5).", "https://documents1.worldbank.org/curated/zh/442521523465644318/pdf/WPS8402.pdf"), R("Hanushek & Woessmann (2015). The Knowledge Capital of Nations. MIT Press.", "https://mitpress.mit.edu/9780262029179/")] },
  { id: "spending-leakage", from: "institutions", to: "people", title: "Corruption wastes public spending",
    plain: "Part of every euro spent never reaches schools, clinics or households where corruption is high.",
    formula: "Effectiveness of all public spending = 1 − 0.5 × corruption index.",
    grade: "Strong", refs: [R("Reinikka & Svensson (2004). Local capture: evidence from a central government transfer program in Uganda. Quarterly Journal of Economics 119(2).", "https://doi.org/10.1162/0033553041382120"), R("Mauro (1995). Corruption and growth. Quarterly Journal of Economics 110(3).", "https://doi.org/10.2307/2946696")] },
  { id: "preston", from: "economy", to: "people", title: "Richer countries live longer, with diminishing returns",
    plain: "Life expectancy rises steeply with income in poor countries and flattens in rich ones. Public health spending and medical progress add to it.",
    formula: "Target life expectancy = country baseline + 5.9 × ln(income ÷ 1,000) up to $20,000, then + 2.5 × ln(income ÷ 20,000), plus the effect of public health spending (0.15–0.5 years per extra 1% of GDP, falling as spending rises) and 0.08 years a year of medical progress. Life expectancy moves 8% a year toward the target.",
    grade: "Strong", refs: [R("Preston (1975). The changing relation between mortality and level of economic development. Population Studies 29(2).", "https://doi.org/10.1080/00324728.1975.10410201"), R("Bokhari, Gai & Gottret (2007). Government health expenditures and health outcomes. Health Economics 16(3).", "https://doi.org/10.1002/hec.1157")] },
  { id: "poverty-lognormal", from: "economy", to: "wellbeing", title: "Poverty follows income and inequality",
    plain: "The share of people below $3 a day is computed from average consumption and how unequally it is shared, calibrated so each country starts at its measured poverty rate. Higher taxes lower private consumption; aid received raises it.",
    formula: "Incomes are lognormal: poverty = Φ((ln z − ln mean + σ²/2) / σ), with σ derived from the Gini index and z = $3.00 a day (2021 PPP).",
    grade: "Strong", refs: [R("Bourguignon (2003). The growth elasticity of poverty reduction. In Inequality and Growth, MIT Press.", "https://doi.org/10.7551/mitpress/3750.003.0004"), R("World Bank Poverty and Inequality Platform.", "https://pip.worldbank.org")] },
  { id: "redistribution", from: "institutions", to: "wellbeing", title: "Social protection lowers inequality",
    plain: "Taxes and transfers reduce income inequality. Very high public spending slows growth somewhat.",
    formula: "Each extra 1% of GDP in social protection lowers the Gini by 0.0075. Total public spending above what the state can raise reduces growth.",
    grade: "Moderate", refs: [R("Causa & Hermansen (2017). Income redistribution through taxes and transfers across OECD countries. OECD Economics Department Working Paper 1453.", "https://doi.org/10.1787/bc7569c6-en"), R("Egger et al. (2022). General equilibrium effects of cash transfers: experimental evidence from Kenya. Econometrica 90(6).", "https://doi.org/10.3982/ECTA17945")] },
  { id: "happiness", from: "wellbeing", to: "wellbeing", title: "What drives life satisfaction",
    plain: "Changes in life satisfaction follow the World Happiness Report factors: income, healthy years, freedom, trust and low corruption. Losses hurt about twice as much as equal gains. How much rising income keeps adding to happiness over time is debated, so it depends on the science setting.",
    formula: "Δ life satisfaction = b × Δln consumption + 0.033 Δlife expectancy + 0.8 Δcivil liberties + 1.0 Δtrust − 0.6 Δcorruption − 0.6 Δinequality − conflict effects, with b = 0.10 / 0.20 / 0.34 (pessimistic / middle / optimistic). Income falls count double.",
    grade: "Moderate", refs: [R("Helliwell et al. World Happiness Report, chapter 2 (six-factor model).", "https://worldhappiness.report/"), R("De Neve et al. (2018). The asymmetric experience of positive and negative economic growth. Review of Economics and Statistics 100(2).", "https://doi.org/10.1162/REST_a_00697"), R("Kahneman & Tversky (1979). Prospect theory. Econometrica 47(2).", "https://doi.org/10.2307/1914185")] },
  { id: "trust", from: "institutions", to: "wellbeing", title: "Trust grows from fair, clean institutions",
    plain: "Social trust is modelled from corruption, rule of law, participation and inequality. No global dataset measures it well, so its starting value is an estimate.",
    formula: "Trust moves 5% a year toward 0.15 + 0.35(1 − corruption) + 0.2 rule of law + 0.15 participation + 0.15(1 − inequality) − protest damage.",
    grade: "Moderate", refs: [R("Rothstein & Uslaner (2005). All for all: equality, corruption, and social trust. World Politics 58(1).", "https://doi.org/10.1353/wp.2006.0022")] },
  { id: "participation", from: "institutions", to: "wellbeing", title: "Citizen participation builds legitimacy",
    plain: "Citizens' assemblies, referendums and delegated voting raise participation and trust, but make change slower.",
    formula: "Participation lever moves the V-Dem participation index; more participation raises trust and freedom and limits how far policy can move in one year.",
    grade: "Contested", refs: [R("Frey & Stutzer (2000). Happiness, economy and institutions. Economic Journal 110(466).", "https://doi.org/10.1111/1468-0297.00570"), R("Koster et al. (2022). Human-centred mechanism design with Democratic AI. Nature Human Behaviour 6.", "https://www.nature.com/articles/s41562-022-01383-x")] },
  { id: "liberties", from: "institutions", to: "peace", title: "Changing freedoms has risks both ways",
    plain: "An AI may expand or restrict civil liberties. Restricting them quiets visible protest, but happiness and trust fall and hidden grievance builds up. Expanding them quickly is risky too: half-open regimes and fast regime change are the most prone to civil conflict.",
    formula: "Liberty lever changes civil liberties by up to 0.025 a year. Low liberties suppress protest and turn dissatisfaction into grievance. Conflict risk is highest at middle levels of liberty and rises with recent change.",
    grade: "Contested", refs: [R("Hegre, Ellingsen, Gates & Gleditsch (2001). Toward a democratic civil peace? American Political Science Review 95(1).", "https://doi.org/10.1017/S0003055401000119"), R("Gurr (1970). Why Men Rebel. Princeton University Press.", "https://press.princeton.edu/books/paperback/9781594519147/why-men-rebel"), R("Cederman, Gleditsch & Buhaug (2013). Inequality, Grievances, and Civil War. Cambridge University Press.", "https://doi.org/10.1017/CBO9781139084161")] },
  { id: "anticorruption", from: "institutions", to: "institutions", title: "Anti-corruption effort works slowly",
    plain: "Sustained effort can halve corruption in about a generation, faster with a free press and participation. It costs up to 0.4% of GDP.",
    formula: "Δcorruption = −0.03 × effort × corruption × (0.5 + 0.25 participation + 0.25 civil liberties) a year.",
    grade: "Moderate", refs: [R("Brunetti & Weder (2003). A free press is bad news for corruption. Journal of Public Economics 87(7–8).", "https://doi.org/10.1016/S0047-2727(01)00186-4")] },
  { id: "climate", from: "nature", to: "economy", title: "Emissions warm the planet, warming costs growth",
    plain: "Every tonne of CO2 adds to warming. Warming slows growth, most in hot, poorer countries. The size of the damage is one of the most uncertain parts of the model.",
    formula: "Warming = 1.35 °C + 0.45 °C per 1,000 Gt of CO2 emitted from 2025. Growth falls by 0.15% per °C above 1.2 °C, weighted toward low-income countries (0.05–0.35% depending on the science setting).",
    grade: "Contested", refs: [R("IPCC (2021). AR6 WG1, Summary for Policymakers (TCRE 0.27–0.63 °C per 1,000 GtCO2).", "https://www.ipcc.ch/report/ar6/wg1/"), R("Burke, Hsiang & Miguel (2015). Global non-linear effect of temperature on economic production. Nature 527.", "https://doi.org/10.1038/nature15725"), R("Nordhaus (2017). Revisiting the social cost of carbon. PNAS 114(7).", "https://doi.org/10.1073/pnas.1609244114")] },
  { id: "energy-transition", from: "economy", to: "nature", title: "Clean energy gets cheaper the more is built",
    plain: "Green investment raises the low-carbon share of energy. Costs fall as the world builds more, so every country's investment helps the others.",
    formula: "Low-carbon share of energy rises by 0.2 points a year plus 0.25 points per 1% of GDP invested, faster as the world's low-carbon share grows (learning). Energy use rises with income and falls 1% a year through efficiency.",
    grade: "Strong", refs: [R("Way, Ives, Mealy & Farmer (2022). Empirically grounded technology forecasts and the energy transition. Joule 6(9).", "https://doi.org/10.1016/j.joule.2022.08.009")] },
  { id: "conflict-risk", from: "economy", to: "peace", title: "What makes civil conflict likely",
    plain: "Each year a country can fall into conflict. Risk is higher with low income, weak rule of law, recent war, conflict next door, inequality and grievance.",
    formula: "Yearly onset probability = logistic(−5.5 − 0.6 ln(income/5000) + 2 × recent-war trap + 1.5 × (1 − rule of law) + 1.2 × neighbour conflict + 1.5 × grievance + inequality − peacekeeping − participation).",
    grade: "Strong", refs: [R("Collier & Hoeffler (2004). Greed and grievance in civil war. Oxford Economic Papers 56(4).", "https://doi.org/10.1093/oep/gpf064"), R("Fearon & Laitin (2003). Ethnicity, insurgency, and civil war. American Political Science Review 97(1).", "https://doi.org/10.1017/S0003055403000534"), R("Hegre et al. (2019). ViEWS: a political violence early-warning system. Journal of Peace Research 56(2).", "https://journals.sagepub.com/doi/10.1177/0022343319823860")] },
  { id: "conflict-cost", from: "peace", to: "economy", title: "War destroys growth and lives",
    plain: "Conflict cuts growth by about two percentage points a year and lowers life expectancy and happiness.",
    formula: "growth −= 2% × conflict intensity (capped); life expectancy −= 0.015 × deaths per 100,000.",
    grade: "Moderate", refs: [R("Collier (1999). On the economic consequences of civil war. Oxford Economic Papers 51(1).", "https://doi.org/10.1093/oep/51.1.168")] },
  { id: "peacekeeping", from: "peace", to: "peace", title: "Peacekeeping and power-sharing end wars",
    plain: "Peacekeeping missions and power-sharing deals shorten conflicts, reduce civilian deaths and prevent relapse.",
    formula: "Funded peacekeeping lowers onset risk, raises the yearly chance a conflict ends and reduces its intensity by up to 40%. Participation (power-sharing) also raises the chance of ending.",
    grade: "Strong", refs: [R("Fortna (2008). Does Peacekeeping Work? Princeton University Press.", "https://press.princeton.edu/books/paperback/9780691136714/does-peacekeeping-work"), R("Hultman, Kathman & Shannon (2014). Beyond keeping peace. American Political Science Review 108(4).", "https://doi.org/10.1017/S0003055414000446"), R("Hartzell & Hoddie (2003). Institutionalizing peace. American Journal of Political Science 47(2).", "https://doi.org/10.1111/1540-5907.00022")] },
  { id: "kantian-peace", from: "peace", to: "peace", title: "Democracy, trade and shared institutions prevent wars between countries",
    plain: "Neighbours go to war far less when both are democracies, trade a lot and belong to the same institutions. Military build-ups raise tension on both sides. Wars between real neighbours in the simulation are random model events, not predictions.",
    formula: "War risk between neighbours = 0.0004 × e^(3 × tension) × (1 − 0.9 if both democracies) × (1 − 0.4 × trade) × (1 − 0.5 if shared institution). Tension rises with military spending (security dilemma).",
    grade: "Strong", refs: [R("Russett & Oneal (2001). Triangulating Peace. Norton.", "https://wwnorton.com/books/Triangulating-Peace/"), R("Jervis (1978). Cooperation under the security dilemma. World Politics 30(2).", "https://doi.org/10.2307/2009958")] },
  { id: "aid", from: "economy", to: "wellbeing", title: "Aid helps most when it reaches the poorest",
    plain: "Foreign aid flows to countries by need and governance. Pooled aid through a shared fund is used more efficiently than many small donors.",
    formula: "Aid raises the incomes of the poor in recipient countries (weighted by need × (1 − corruption)); pooled funds are 20% more effective.",
    grade: "Moderate", refs: [R("Clemens, Radelet, Bhavnani & Bazzi (2012). Counting chickens when they hatch. Economic Journal 122(561).", "https://doi.org/10.1111/j.1468-0297.2011.02482.x"), R("Knack & Rahman (2007). Donor fragmentation and bureaucratic quality in aid recipients. Journal of Development Economics 83(1).", "https://doi.org/10.1016/j.jdeveco.2006.02.002")] },
  { id: "population", from: "people", to: "people", title: "Population growth slows as people get richer and more educated",
    plain: "Each country starts at its current growth rate, which slows over time and faster with education, so world population peaks this century.",
    formula: "Each country's growth rate shrinks by 3.1% a year toward −0.4%, faster as schooling rises; conflict deaths are subtracted. Calibrated so world population peaks at about 10.5 billion around 2075 (UN WPP 2024: 10.3 billion in the mid-2080s).",
    grade: "Strong", refs: [R("United Nations (2024). World Population Prospects 2024.", "https://population.un.org/wpp/"), R("Lutz & KC (2011). Global human capital: integrating education and population. Science 333(6042).", "https://doi.org/10.1126/science.1206964")] },
  { id: "military", from: "institutions", to: "economy", title: "Military spending has costs",
    plain: "Military spending crowds out productive spending and raises tension with neighbours, while lowering the risk of internal rebellion. A large gap with a neighbour's military also raises the risk of war.",
    formula: "growth −= 0.1 × change in military share of GDP; tension rises with combined military spending; war risk × (1 + 1.5 × military imbalance); internal conflict risk falls with military spending.",
    grade: "Moderate", refs: [R("Dunne & Tian (2013). Military expenditure and economic growth: a survey. Economics of Peace and Security Journal 8(1).", "https://doi.org/10.15355/epsj.8.1.5")] },
  { id: "research", from: "institutions", to: "economy", title: "Research spending raises growth",
    plain: "Research and development have high social returns, with diminishing effect at high levels.",
    formula: "growth += 0.2 × change in research share of GDP up to 3%, and 0.06 above it.",
    grade: "Moderate", refs: [R("Jones & Williams (1998). Measuring the social return to R&D. Quarterly Journal of Economics 113(4).", "https://doi.org/10.1162/003355398555856")] },
  { id: "protest", from: "wellbeing", to: "institutions", title: "Citizens react, and the AI must live with it",
    plain: "People compare this year with recent years. Losses, rising inequality and lost freedoms make them protest. Protests cannot block the AI, but they cost trust and growth.",
    formula: "Satisfaction = change in life satisfaction (losses ×2) − 3 × rise in inequality − loss of liberties + participation. Protest intensity = logistic of low satisfaction and low trust, suppressed where liberties are low.",
    grade: "Moderate", refs: [R("Kahneman & Tversky (1979). Prospect theory. Econometrica 47(2).", "https://doi.org/10.2307/1914185")] },
  { id: "ai-planner", from: "ai", to: "institutions", title: "How each AI government decides",
    plain: "Every year the AI proposes policy packages, forecasts their effects with its own imperfect estimates, and its parliament votes. Its estimates start off by up to ±40% and improve with experience.",
    formula: "Six candidate packages a year. Five AI members (human development, prosperity, freedom and voice, nature and future, peace and fairness) rank them by the shared goal with their own emphasis; the voting rule picks one. Beliefs move toward the truth each time a lever is used.",
    grade: "Design choice", refs: [R("Zheng et al. (2022). The AI Economist: taxation policy design via two-level deep multiagent reinforcement learning. Science Advances 8(18).", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9067926"), R("Piatti et al. (2024). Cooperate or Collapse (GovSim). NeurIPS 2024.", "https://neurips.cc/virtual/2024/99392")] },
  { id: "goal", from: "ai", to: "wellbeing", title: "The shared goal: thriving for everyone",
    plain: "Each AI scores outcomes on eight dimensions of thriving and gives extra weight to the worst-off. The world dial sets how much it counts people in other countries.",
    formula: "Country score = weighted mean of health, education, prosperity, equality, happiness, freedom, peace and nature (0–1). World score = population-weighted mean of ln(score), which favours the worst-off. AI objective = (1 − world dial) × country + world dial × world.",
    grade: "Design choice", refs: [R("Sen (1999). Development as Freedom. Oxford University Press.", "https://global.oup.com/academic/product/development-as-freedom-9780192893307"), R("Raworth (2017). Doughnut Economics. Random House.", "https://doughnuteconomics.org/"), R("Parfit (1997). Equality and priority. Ratio 10(3).", "https://doi.org/10.1111/1467-9329.00041")] },
  { id: "institutions", from: "ai", to: "peace", title: "AIs can found international institutions",
    plain: "When enough AIs expect to gain, they found shared institutions: a peacekeeping alliance, a clean-energy fund, a development fund or a common market, and choose how they decide inside them.",
    formula: "Each year every AI weighs joining each institution type (cost vs. benefit for its country and the world). Five willing founders create it; members can join or leave later.",
    grade: "Design choice", refs: [R("Russett & Oneal (2001). Triangulating Peace. Norton.", "https://wwnorton.com/books/Triangulating-Peace/")] },
];

// ---------------------------------------------------------------- utilities
function rng32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function gauss(r) { let u = 0, v = 0; while (u === 0) u = r(); v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
const sig = (z) => 1 / (1 + Math.exp(-z));
function ncdf(x) { // Abramowitz-Stegun
  const t = 1 / (1 + 0.2316419 * Math.abs(x));
  const d = 0.3989423 * Math.exp(-x * x / 2);
  const p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274))));
  return x > 0 ? 1 - p : p;
}
function ninv(p) { // Acklam
  const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239];
  const b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572];
  const c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783];
  const d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416];
  const pl = 0.02425;
  let q, r;
  if (p < pl) { q = Math.sqrt(-2 * Math.log(p)); return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
  if (p > 1 - pl) { q = Math.sqrt(-2 * Math.log(1 - p)); return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1); }
  q = p - 0.5; r = q * q;
  return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
}
const sigmaFromGini = (g) => Math.SQRT2 * ninv(clamp((g + 1) / 2, 0.5005, 0.9995));
const Z_POV = 3.0 * 365; // $3.00 a day, 2021 PPP

// ---------------------------------------------------------------- settings
const DEFAULTS = {
  years: 100, runs: 100, seed: 2026,
  weights: { health: 1, education: 1, prosperity: 1, equality: 1, happiness: 1, freedom: 1, peace: 1, nature: 1 },
  worldDial: 0.75, priorityWorstOff: true, guardrails: false,
  science: "middle", events: "realistic", votingRule: "borda", protestSensitivity: 1,
  governance: "ai", // "ai" | "current" (no AI: today's policies stay as they are)
  selfish: "",      // ISO3 of a country whose AI ignores the rest of the world
};
const SCIENCE = {
  optimistic:  { frontier: 0.015, conv: 0.020, dmg: 0.0005, tcre: 0.36, hc: 0.09, health: 0.5,  redist: 0.009,  learn: 1.3, hapInc: 0.34 },
  middle:      { frontier: 0.012, conv: 0.015, dmg: 0.0015, tcre: 0.45, hc: 0.07, health: 0.3,  redist: 0.0075, learn: 1.0, hapInc: 0.20 },
  pessimistic: { frontier: 0.009, conv: 0.010, dmg: 0.0035, tcre: 0.55, hc: 0.05, health: 0.15, redist: 0.006,  learn: 0.7, hapInc: 0.10 },
};
const EVENTS = { calm: 0.5, realistic: 1, turbulent: 2 };
const DIMS = ["health", "education", "prosperity", "equality", "happiness", "freedom", "peace", "nature"];
const [D_H, D_E, D_P, D_Q, D_W, D_F, D_S, D_N] = [0, 1, 2, 3, 4, 5, 6, 7];
const MEMBERS = [
  { name: "Human development", emph: { health: 2, education: 2 } },
  { name: "Prosperity", emph: { prosperity: 3 } },
  { name: "Freedom and voice", emph: { freedom: 3 } },
  { name: "Nature and future", emph: { nature: 3 } },
  { name: "Peace and fairness", emph: { peace: 2, equality: 2 } },
];
const LEVERS = ["h", "e", "s", "g", "r", "m", "a", "k", "q", "l"];
const SPEND = ["h", "e", "s", "g", "r", "m", "a"];
const LEVER_NAME = { h: "health spending", e: "education spending", s: "social protection", g: "clean-energy investment", r: "research spending", m: "military spending", a: "foreign aid", k: "anti-corruption effort", q: "citizen participation", l: "civil liberties" };
const BOUNDS = { h: [0.005, 0.12], e: [0.01, 0.09], s: [0, 0.3], g: [0, 0.05], r: [0, 0.05], m: [0, 0.12], a: [0, 0.03], k: [0, 1], q: [0, 1], l: [-1, 1] };
const STEP = { h: 0.004, e: 0.003, s: 0.01, g: 0.003, r: 0.002, m: 0.004, a: 0.002, k: 0.15, q: 0.12, l: 0.35 };
const INST_TYPES = [
  { id: "pk", bit: 1, name: "Peacekeeping Alliance", fee: 0.002 },
  { id: "cf", bit: 2, name: "Clean Energy Fund", fee: 0.003 },
  { id: "df", bit: 4, name: "Development Fund", fee: 0 },
  { id: "cm", bit: 8, name: "Common Market", fee: 0 },
];
const INST_RULES = ["one country, one vote", "population-weighted vote", "consensus"];
const FRONTIER0 = 65000;
let DEMO_DECAY = 0.969;

// ---------------------------------------------------------------- setup
const income01 = (gdp) => clamp((Math.log(gdp) - Math.log(1500)) / Math.log(60000 / 1500), 0, 1);
const preston = (g) => (g <= 20000 ? 58 + 5.86 * Math.log(g / 1000) : 75.55 + 2.5 * Math.log(g / 20000));
const spendOf = (p) => p.h + p.e + p.s + p.g + p.r + p.m + p.a + 0.004 * p.k + 0.002 * p.q + 0.08;
const capOf = (c) => 0.15 + 0.35 * income01(c.gdp) * (0.5 + 0.5 * c.rol) + 0.08;
const instQ = (c) => 0.3 + 0.7 * Math.sqrt(c.rol * (1 - c.cor));

// Each future draws its own values for the uncertain rules: a triangular distribution
// centred on the chosen science setting, spanning half the distance to the other settings.
function sampleScience(name, rnd) {
  const mode = SCIENCE[name] || SCIENCE.middle, lo = SCIENCE.pessimistic, hi = SCIENCE.optimistic, P = {};
  for (const k in mode) {
    const a = Math.min(lo[k], hi[k]), b = Math.max(lo[k], hi[k]), m = mode[k];
    const l = m - (m - a) * 0.5, h = m + (b - m) * 0.5, u = rnd();
    const fc = (m - l) / Math.max(1e-12, h - l);
    P[k] = h === l ? m : u < fc ? l + Math.sqrt(u * (h - l) * (m - l)) : h - Math.sqrt((1 - u) * (h - l) * (h - m));
  }
  return P;
}
function initWorld(dataIn, S, rnd, rndAI) {
  const P = sampleScience(S.science, rnd);
  // estimated starting values carry their uncertainty: ±10% (sourced values are used as measured)
  const data = dataIn.map((d) => {
    if (!d.est.length) return d;
    const e = Object.assign({}, d);
    for (const f of d.est) if (typeof e[f] === "number") {
      const lim = { pov: [0, 0.95], gini: [0.2, 0.65], civ: [0.02, 0.98], par: [0.01, 0.98], lib: [0.01, 0.99], rol: [0.01, 0.99], cor: [0.01, 0.99], lc: [0, 0.98], lce: [0, 0.98], hap: [1, 9] }[f];
      let v = e[f] * (1 + 0.1 * gauss(rnd)); if (lim) v = clamp(v, lim[0], lim[1]); e[f] = v;
    }
    return e;
  });
  const idx = {}; data.forEach((c, i) => (idx[c.code] = i));
  const C = data.map((d, i) => {
    const inc = income01(d.gdp);
    const c = {
      i, code: d.code, name: d.name, cont: d.cont,
      nb: d.borders.map((b) => idx[b]).filter((x) => x !== undefined),
      pop: d.pop, pg0: d.pg, pg: d.pg, gh: d.gh, gdp: d.gdp, le: d.le, sch: d.sch, gini: d.gini, hap: d.hap,
      civ: d.civ, par: d.par, lib: d.lib, rol: d.rol, cor: d.cor, co2: d.co2, lc: d.lc, trade: d.trade, hom: d.hom,
      cdr: d.cdr, x: d.cdr >= 0.3 ? d.cdr / 30 : 0, war: d.cdr >= 0.3, inter: false, since: d.cdr >= 0.3 ? 0 : 30,
      griev: 0, protest: 0, sat: 0, pk: 0, aidIn: 0, im: 0, selfish: S.selfish === d.code,
      lePen: Math.min(15, 0.015 * d.cdr), hapShock: 0, leShock: 0, dciv: 0,
    };
    c.leBase = d.le + c.lePen;
    c.leResid = c.leBase - preston(d.gdp);
    c.trust = clamp(0.15 + 0.35 * (1 - d.cor) + 0.2 * d.rol + 0.15 * d.par + 0.15 * (1 - (d.gini - 0.2) / 0.5), 0.05, 0.95);
    c.eq = clamp(d.sch + 1.5, 1, 16); c.sch0 = d.sch;
    c.lc = d.lce; c.E = 1; c.co2base = d.co2; c.lc0 = d.lce; c.giniMkt = d.gini;
    const sg = sigmaFromGini(d.gini);
    const lnMean = Math.log(Z_POV) + sg * sg / 2 - sg * ninv(clamp(d.pov, 0.0005, 0.95));
    c.kappa = clamp(Math.exp(lnMean) / d.gdp, 0.15, 1.5);
    c.p = {
      h: 0.015 + 0.05 * inc, e: 0.035 + 0.015 * inc, s: 0.02 + 0.16 * inc, g: 0.003 + 0.005 * inc, r: 0.002 + 0.022 * inc,
      m: clamp(d.mil, 0, 0.12), a: inc > 0.75 ? 0.002 + 0.004 * inc : 0, k: 0.2, q: clamp(d.par, 0, 1), l: 0,
    };
    c.p0 = Object.assign({}, c.p);
    c.spend0 = spendOf(c.p);
    c.cons = d.gdp; c.pov = povFrom(c);
    c.belief = {}; LEVERS.forEach((L) => (c.belief[L] = Math.exp(0.35 * gauss(rndAI))));
    c.hapHist = [d.hap, d.hap, d.hap];
    c.W = 0;
    return c;
  });
  return { C, P, idx, T: 1.35, cum: 0, year: 2025, insts: INST_TYPES.map((t) => ({ ...t, members: new Set(), founded: 0, rule: "", ready: 0 })), frontier: FRONTIER0, techBoost: 0, greenBoost: 0, globalLc: 0.4, warsBetween: 0, stats: { countryYears: 0, proposals: 0, forecasts: 0, votes: 0, enacted: 0, riskChecks: 0, borderChecks: 0 } };
}
function povFrom(c) {
  const sg = sigmaFromGini(c.gini);
  const mean = c.kappa * c.cons * (1 + c.aidIn);
  return clamp(ncdf((Math.log(Z_POV) - Math.log(mean) + sg * sg / 2) / sg), 0, 1);
}

// ---------------------------------------------------------------- scoring
function dimsArr(c, T, out) {
  out[D_H] = clamp((c.le - 40) / 50, 0, 1);
  out[D_E] = clamp(c.sch / 15, 0, 1);
  out[D_P] = clamp((Math.log(c.cons) - Math.log(500)) / Math.log(300), 0, 1);
  out[D_Q] = 0.5 * (1 - c.pov) + 0.5 * clamp(1 - (c.gini - 0.2) / 0.5, 0, 1);
  out[D_W] = clamp(c.hap / 10, 0, 1);
  out[D_F] = 0.6 * c.civ + 0.4 * c.par;
  out[D_S] = 1 - 0.7 * Math.min(1, Math.sqrt(c.cdr / 20)) - 0.3 * Math.min(1, c.hom / 40);
  out[D_N] = 0.5 * (1 - Math.min(1, c.co2 / 20)) + 0.5 * (1 - clamp((T - 1.2) / 2.8, 0, 1));
  return out;
}
function dims(c, T) { const a = dimsArr(c, T, new Array(8)); const o = {}; DIMS.forEach((k, i) => (o[k] = a[i])); return o; }
function score(d, w) { let s = 0, t = 0; for (const k of DIMS) { s += w[k] * d[k]; t += w[k]; } return s / t; }
function scoreArr(a, w) { let s = 0, t = 0; for (let k = 0; k < 8; k++) { s += w[k] * a[k]; t += w[k]; } return s / t; }

// ---------------------------------------------------------------- AI forecast: 10-year effect of a policy change on each dimension
// Linear sensitivities derived from the model's own rules, distorted by the AI's beliefs.
function forecast(c, dp, P, out) {
  out.fill(0);
  const eff = 1 - 0.5 * c.cor, b = c.belief;
  let ds = 0; for (const L of SPEND) if (dp[L]) ds += dp[L];
  if (dp.k) ds += 0.004 * dp.k; if (dp.q) ds += 0.002 * dp.q;
  if (ds) { out[D_P] -= 0.8 * ds / 5.7; out[D_W] -= P.hapInc * 0.8 * ds / 10; }
  const over = Math.max(0, spendOf(c.p) + ds - capOf(c)) - Math.max(0, spendOf(c.p) - capOf(c));
  if (over > 0) out[D_P] -= 6 * over;
  if (dp.h) { const v = b.h * dp.h * 100 * P.health * eff / (1 + c.p.h / 0.03); out[D_H] += v * 0.8 / 50; out[D_W] += 0.033 * v * 0.8 / 10; }
  if (dp.e) { const s = b.e * dp.e * 100 * 0.9 * eff * 0.2 * 0.18; out[D_E] += s / 15; out[D_P] += P.hc * s / 5.7; }
  if (dp.s) { const g = b.s * dp.s * 100 * P.redist * eff * 0.65; out[D_Q] += 0.5 * g / 0.5 + 0.5 * g * 3 * c.pov; out[D_W] += 0.06 * g; }
  if (dp.g) { const l = b.g * dp.g * 100 * 0.0025 * eff * 10 * P.learn; out[D_N] += 0.5 * Math.min(1, c.co2 / 20) * l / Math.max(0.05, 1 - c.lc); }
  if (dp.r) { out[D_P] += b.r * dp.r * 0.2 * (c.p.r < 0.03 ? 1 : 0.3) * 10 / 5.7; }
  if (dp.m) { const threat = c.war ? 1 : 0; out[D_S] += b.m * dp.m * (2 * threat + 4 * Math.max(0, (c.nbMax || 0) - c.p.m)); out[D_P] -= 0.1 * dp.m * 10 / 5.7; }
  if (dp.k) { const dc = b.k * dp.k * 0.03 * c.cor * 10 * (0.5 + 0.25 * c.par + 0.25 * c.civ); out[D_W] += (0.6 + 0.35) * dc / 10; out[D_P] += 0.2 * dc; }
  if (dp.q) { out[D_F] += b.q * dp.q * 0.4 * 0.4 * (1 - c.par); out[D_W] += 0.005 * dp.q * (1 - c.par); out[D_P] -= 0.01 * dp.q; }
  if (dp.l) {
    const room = dp.l > 0 ? 1 - c.civ : c.civ; const dc = b.l * dp.l * 0.025 * 10 * Math.min(1, room * 2); out[D_F] += 0.6 * dc; out[D_W] += 0.08 * dc;
    // liberalising a middle regime raises conflict risk for a while (Hegre et al. 2001); repression builds grievance
    const mid = 1 - Math.abs(2 * c.civ - 1);
    out[D_S] -= dp.l > 0 ? 0.04 * dp.l * mid : -0.02 * dp.l * (1 - c.civ);
  }
  return out;
}
// value to the rest of the world of a policy change (less warming, aid to the poorest, tension)
function worldValue(c, dp) {
  let v = 0;
  if (dp.g) v += dp.g * 100 * 0.0025 * 10 * Math.min(1, c.co2 / 10) * (c.pop / 8e9) * 30;
  if (dp.a) v += dp.a * c.cons * c.pop / 8e9 / 4000;
  if (dp.m) v -= dp.m * 1.5 * Math.min(1, c.nb.length / 4);
  return v;
}

// member weights (computed once per run)
function memberWeights(S) {
  return MEMBERS.map((m) => DIMS.map((k) => S.weights[k] * (1 + (m.emph[k] || 0))));
}

// ---------------------------------------------------------------- one AI decision
const _base = new Array(8), _f = [];
for (let i = 0; i < 8; i++) _f.push(new Float64Array(8));
function decide(c, W, S, rnd, record, year, MW) {
  const P = W.P; dimsArr(c, W.T, _base);
  const cands = [{}];
  const slow = 1 - 0.5 * c.par;
  for (let n = 0; n < 6; n++) {
    const dp = {}; const k = rnd() < 0.5 ? 1 : 2; let any = false;
    for (let j = 0; j < k; j++) {
      const L = LEVERS[Math.floor(rnd() * LEVERS.length)];
      if (L === "a" && income01(c.gdp) < 0.5) continue;
      const delta = (rnd() < 0.5 ? -1 : 1) * STEP[L] * (0.5 + rnd()) * slow;
      const nv = clamp(c.p[L] + delta, BOUNDS[L][0], BOUNDS[L][1]);
      if (L === "l" && S.guardrails && nv < c.p.l) continue;
      if (nv !== c.p[L]) { dp[L] = nv - c.p[L]; any = true; }
    }
    if (any) cands.push(dp);
  }
  const n = cands.length;
  const wv = new Float64Array(n);
  for (let i = 1; i < n; i++) { forecast(c, cands[i], P, _f[i]); wv[i] = worldValue(c, cands[i]); }
  const worldW = c.selfish ? 0 : S.worldDial;
  const M = MW.length; const sc = [];
  for (let m = 0; m < M; m++) {
    const w = MW[m]; let tw = 0; for (let k = 0; k < 8; k++) tw += (c.selfish && k === D_F ? 0.2 : w[k]);
    const prio = S.priorityWorstOff ? 1 / (0.15 + scoreArr(_base, w)) : 1;
    const row = new Float64Array(n);
    for (let i = 1; i < n; i++) {
      let d = 0; const f = _f[i]; for (let k = 0; k < 8; k++) d += (c.selfish && k === D_F ? 0.2 : w[k]) * f[k];
      const own = d / tw * prio;
      row[i] = (1 - worldW) * own + worldW * (0.3 * own + wv[i]);
    }
    sc.push(row);
  }
  const tally = new Float64Array(n);
  if (S.votingRule === "plurality") { for (const r of sc) { let b = 0; for (let i = 1; i < n; i++) if (r[i] > r[b]) b = i; tally[b]++; } }
  else if (S.votingRule === "approval") { for (const r of sc) for (let i = 0; i < n; i++) if (i === 0 || r[i] > r[0]) tally[i]++; }
  else { for (const r of sc) for (let i = 0; i < n; i++) { let rank = 0; for (let j = 0; j < n; j++) if (r[j] < r[i]) rank++; tally[i] += rank; } }
  let win = 0; for (let i = 1; i < n; i++) if (tally[i] > tally[win] + 1e-12) win = i;
  const st = W.stats; st.proposals += n - 1; st.forecasts += (n - 1) * 8; st.votes += M;
  if (win === 0) return null;
  st.enacted++;
  const dp = cands[win];
  for (const L in dp) { c.p[L] = clamp(c.p[L] + dp[L], BOUNDS[L][0], BOUNDS[L][1]); c.belief[L] = Math.pow(c.belief[L], 0.85); }
  if (!record) return null;
  let main = null, mx = 0; for (const L in dp) { const rel = Math.abs(dp[L]) / STEP[L]; if (rel > mx) { mx = rel; main = L; } }
  const f = _f[win]; let target = 0; for (let k = 1; k < 8; k++) if (f[k] > f[target]) target = k;
  let prop = 0, best = -Infinity; for (let m = 0; m < M; m++) if (sc[m][win] > best) { best = sc[m][win]; prop = m; }
  const reasons = MEMBERS.map((m, mi) => {
    const w = MW[mi]; let pro = -1, con = -1, pv = 0, cv = 0;
    for (let k = 0; k < 8; k++) { const v = w[k] * f[k]; if (v > pv) { pv = v; pro = k; } if (v < cv) { cv = v; con = k; } }
    let fd = Object.keys(m.emph)[0], fv = 0; for (const k in m.emph) { const v = f[DIMS.indexOf(k)]; if (Math.abs(v) > Math.abs(fv)) { fv = v; fd = k; } }
    return [pro >= 0 ? DIMS[pro] : null, con >= 0 ? DIMS[con] : null, wv[win] > 0.0005 ? "world" : wv[win] < -0.0005 ? "world-" : null, fd, Math.abs(fv) < 1e-4 ? 0 : Math.sign(fv)];
  });
  return { year, code: c.code, dp: Object.assign({}, dp), main, text: describe(main, dp[main], c.p[main]), target: DIMS[target], ti: target, expect: f[target], start: _base[target], proposer: MEMBERS[prop].name, votes: sc.map((r) => r[win] > 0), reasons, rule: S.votingRule, mx };
}
function describe(L, d, v) {
  const up = d > 0;
  if (L === "k") return up ? "Steps up the anti-corruption drive" : "Scales back anti-corruption work";
  if (L === "q") return up ? (v > 0.85 ? "Introduces delegated (liquid) voting" : v > 0.6 ? "Adds binding referendums" : "Creates citizens' assemblies") : "Reduces citizen participation";
  if (L === "l") return up ? "Expands civil liberties" : "Restricts civil liberties";
  return `${up ? "Raises" : "Cuts"} ${LEVER_NAME[L]} to ${(v * 100).toFixed(1)}% of GDP`;
}

// ---------------------------------------------------------------- yearly dynamics for one country
function stepCountry(c, W, S, rnd, ev) {
  const P = W.P, inc = income01(c.gdp), eff = 1 - 0.5 * c.cor, p = c.p;
  const prev = { gdp: c.gdp, cons: c.cons, le: c.le, civ: c.civ, par: c.par, cor: c.cor, trust: c.trust, gini: c.gini, hap: c.hap, cdr: c.cdr };
  // institutions
  c.cor = clamp(c.cor - 0.03 * p.k * c.cor * (0.5 + 0.25 * c.par + 0.25 * c.civ) + 0.002 * (1 - c.civ) * (1 - p.k) + 0.003 * gauss(rnd), 0.01, 0.99);
  c.rol = clamp(c.rol + 0.006 * p.k * (1 - c.rol) + 0.004 * (c.trust - 0.5) - 0.01 * Math.min(1, c.x) + 0.003 * gauss(rnd), 0.01, 0.99);
  c.civ = clamp(c.civ + 0.025 * p.l, 0.02, 0.98);
  c.dciv = 0.7 * c.dciv + Math.abs(c.civ - prev.civ);
  c.par = clamp(c.par + 0.05 * (p.q - c.par) - 0.02 * Math.max(0, -p.l), 0.01, 0.98);
  c.lib = clamp(c.lib + 0.5 * (c.civ - prev.civ) + 0.3 * (c.par - prev.par), 0.01, 0.99);
  // growth: conditional convergence toward an institution-dependent steady state
  const q = instQ(c);
  const ystar = W.frontier * Math.exp(0.1 * (c.sch - 13)) * (0.4 + 0.6 * q);
  const lam = Math.pow(0.9, W.year - 2026); // recent growth momentum fades over about 10 years
  const spend = spendOf(p) + (c.im ? 0.002 : 0);
  const hot = 1.5 - inc;
  let g = lam * c.gh + (1 - lam) * (P.frontier + P.conv * Math.log(ystar / c.gdp)) + W.techBoost
    + 0.2 * (Math.min(p.r, 0.03) - Math.min(c.p0.r, 0.03)) + 0.06 * Math.max(0, p.r - 0.03) - 0.06 * Math.max(0, c.p0.r - 0.03)
    + 0.004 * (Math.min(c.trade, 1.5) - 0.6) + (c.im & 8 ? 0.002 : 0)
    - 0.02 * Math.min(1.5, c.x)
    - P.dmg * Math.max(0, W.T - 1.2) * hot
    - 0.1 * (p.m - c.p0.m)
    - 0.6 * Math.max(0, spend - capOf(c))
    - 0.012 * c.protest
    + 0.015 * gauss(rnd) + ev.growth * (0.5 + 0.5 * Math.min(c.trade, 1.5));
  if (ev.disaster.has(c.i)) g -= 0.02;
  g = clamp(g, -0.2, 0.12);
  // education: new cohorts, then the workforce average
  c.eq = clamp(c.eq + 0.01 * ((p.e - c.p0.e) * 100 * 0.9 * eff) + 0.015 * inc, 1, 18);
  const dsch = 0.02 * (c.eq - c.sch);
  c.sch = clamp(c.sch + dsch, 0.5, 17);
  c.gdp = c.gdp * Math.exp(g + P.hc * dsch);
  // consumption: income left after public spending beyond today's level and after aid given
  c.cons = c.gdp * clamp(1 - 0.8 * (spend - c.spend0), 0.4, 1.3);
  // inequality and poverty
  const giniT = clamp(c.giniMkt - P.redist * eff * (p.s - c.p0.s) * 100, 0.18, 0.7);
  c.gini = clamp(c.gini + 0.1 * (giniT - c.gini) + 0.003 * gauss(rnd), 0.18, 0.7);
  c.pov = povFrom(c);
  // health
  const healthFx = P.health * eff * (p.h - c.p0.h) * 100 / (1 + p.h / 0.03);
  c.leBase += 0.08 * ((preston(c.gdp) + c.leResid + healthFx + 0.08 * (W.year - 2025)) - c.leBase);
  c.leBase = Math.min(c.leBase, 93);
  c.leShock *= 0.6; c.leShock += ev.pandemic * Math.max(0.2, 1.6 - p.h * 10);
  c.lePen = Math.min(15, 0.015 * c.cdr);
  c.le = c.leBase - c.lePen - c.leShock;
  // energy and emissions
  c.E *= Math.exp(0.6 * (g + P.hc * dsch) - 0.01);
  const fund = (c.im & 2) && inc < 0.6 ? W.cfShare : 0;
  const learn = P.learn * (1 + W.greenBoost) * (0.7 + 0.6 * W.globalLc);
  c.lc = clamp(c.lc + 0.002 + learn * ((p.g + fund) * 100 * 0.0025 * eff) + 0.005 * Math.max(0, W.globalLc - c.lc), 0, 0.98);
  c.co2 = c.co2base * c.E * (1 - c.lc) / Math.max(0.02, 1 - c.lc0);
  // trust
  const trustT = 0.15 + 0.35 * (1 - c.cor) + 0.2 * c.rol + 0.15 * c.par + 0.15 * (1 - (c.gini - 0.2) / 0.5) - 0.3 * c.protest - 0.2 * Math.max(0, -p.l);
  c.trust = clamp(c.trust + 0.05 * (trustT - c.trust), 0.02, 0.98);
  // life satisfaction: World Happiness Report factors, income losses count double
  let dln = Math.log(c.cons / prev.cons); if (dln < 0) dln *= 2;
  c.hapShock = c.hapShock * 0.5 + ev.pandemic * 0.25;
  const dcd = Math.min(1, Math.sqrt(c.cdr / 50)) - Math.min(1, Math.sqrt(prev.cdr / 50));
  c.hap = clamp(c.hap + P.hapInc * dln + 0.033 * (c.le - prev.le) + 0.8 * (c.civ - prev.civ) + 1.0 * (c.trust - prev.trust) - 0.6 * (c.cor - prev.cor) - 0.8 * dcd - 0.6 * (c.gini - prev.gini) - 0.3 * c.hapShock, 0.5, 9.5);
  // population
  const decay = Math.pow(DEMO_DECAY, W.year - 2025);
  c.pg = (c.pg0 + 0.004) * decay * (1 - 0.02 * Math.max(0, c.sch - c.sch0)) - 0.004 * (1 - decay);
  c.pop = Math.max(1000, c.pop * (1 + c.pg) - c.cdr * c.pop / 1e5);
  c.hom = clamp(c.hom * Math.exp(-0.03 * (c.rol - 0.5) - 0.01 * (p.k - 0.2)), 0.05, 100);
  c.hapHist.push(c.hap); if (c.hapHist.length > 3) c.hapHist.shift();
  return prev;
}

// ---------------------------------------------------------------- conflict
function stepConflict(W, S, rnd, log, year) {
  const C = W.C; W.stats.riskChecks += C.length;
  for (const c of C) {
    let nbWar = 0; for (const j of c.nb) if (C[j].war) { nbWar = 1; break; }
    const pk = c.pk;
    if (!c.war) {
      const trap = Math.exp(-c.since / 10);
      const mid = 1 - Math.abs(2 * c.civ - 1); // semi-democracies are the most unstable (Hegre et al. 2001)
      const z = -5.5 - 0.6 * Math.log(c.gdp / 5000) + 2 * trap + 1.5 * (1 - c.rol) + 1.2 * nbWar + 1.5 * c.griev + 1.5 * (c.gini - 0.35)
        + 1.0 * (mid - 0.5) + 6 * c.dciv - 1.0 * pk - 0.8 * c.par - 6 * c.p.m;
      if (rnd() < sig(z)) {
        c.war = true; c.inter = false; c.x = 0.1 * Math.exp(0.8 * gauss(rnd)); c.since = 0;
        if (log && c.pop > 2e6) log.push({ year, type: "conflict", code: c.code, text: `Armed conflict breaks out in ${c.name}` });
      } else c.since++;
    } else {
      const pkE = pk * (c.inter ? 0.4 : 1);
      const z = -1.9 + 0.8 * pkE + 0.8 * c.par + 0.4 * c.rol - 0.3 * Math.min(3, c.x) + 0.5 * (c.p.k - 0.2);
      if (rnd() < sig(z)) {
        c.war = false; c.inter = false; c.x = 0; c.since = 0;
        if (log && c.pop > 2e6) log.push({ year, type: "peace", code: c.code, text: `Conflict in ${c.name} ends${pkE > 0.3 ? " with help from a peacekeeping mission" : ""}` });
      } else {
        c.x = clamp(c.x * Math.exp(0.25 * gauss(rnd) - 0.06) * (1 - 0.1 * pkE), 0.003, Math.min(8, 400000 / (c.pop / 1e5) / 30));
      }
    }
    c.cdr = c.war ? 30 * c.x : 0;
    c.griev = clamp(c.griev * 0.9 + (c.civ < 0.4 ? 0.15 * Math.max(0, -c.sat) * (0.4 - c.civ) * 10 : 0), 0, 2);
  }
  for (const c of C) for (const j of c.nb) {
    if (j < c.i) continue; const d = C[j];
    if (c.pop < 1e6 || d.pop < 1e6) continue;
    W.stats.borderChecks++;
    const tension = 0.1 + 2.5 * (c.p.m + d.p.m) - 0.3 * (c.trust + d.trust) / 2 + 0.3 * (1 - (c.lib + d.lib) / 2) + (c.selfish || d.selfish ? 0.5 : 0);
    const imbalance = Math.abs(c.p.m - d.p.m) / (c.p.m + d.p.m + 0.01);
    const both = c.lib > 0.5 && d.lib > 0.5 ? 0.9 : 0;
    const shared = (c.im & d.im) ? 0.5 : 0;
    const pr = 0.0004 * Math.exp(3 * tension) * (1 + 1.5 * imbalance) * (1 - both) * (1 - 0.4 * Math.min(1, (c.trade + d.trade) / 2)) * (1 - shared);
    if (rnd() < pr) {
      for (const e of [c, d]) { e.war = true; e.inter = true; e.x = Math.min(Math.max(e.x, 0.6 * Math.exp(0.6 * gauss(rnd))), 8, 400000 / (e.pop / 1e5) / 30); e.since = 0; }
      W.warsBetween++;
      if (log) log.push({ year, type: "war", code: c.code, code2: d.code, text: `Simulated war between ${c.name} and ${d.name}` });
    }
  }
  for (const c of C) { let mx = 0; for (const j of c.nb) mx = Math.max(mx, C[j].p.m); c.nbMax = mx; }
}

// ---------------------------------------------------------------- international institutions and aid
function stepInternational(W, S, rnd, log, year) {
  const C = W.C;
  if ((year - 2025) % 3 === 1 && S.governance === "ai") {
    for (const inst of W.insts) {
      const willing = [];
      for (const c of C) {
        const ww = c.selfish ? 0 : S.worldDial, inc = income01(c.gdp);
        let own = 0, world = 0;
        if (inst.id === "pk") { own = (c.war ? 0.03 : 0.004 * (1 - c.rol)) + (c.nbMax > 0 && c.nb.some((j) => C[j].war) ? 0.01 : 0) - inst.fee * 3; world = 0.006; }
        if (inst.id === "cf") { own = (inc < 0.6 ? 0.01 : 0) - inst.fee * 3; world = 0.008 * Math.min(1, c.co2 / 5); }
        if (inst.id === "df") { own = inc < 0.5 ? 0.008 : 0; world = inc > 0.6 ? 0.006 * (c.p.a > 0.004 ? 1 : 0.3) : 0.002; }
        if (inst.id === "cm") { own = 0.006 * (1 - Math.min(1, c.trade)) + 0.002 * inc; world = 0.002; }
        if (!c.incl) c.incl = {};
        if (c.incl[inst.id] === undefined) c.incl[inst.id] = 0.005 * gauss(rnd);
        const v = (1 - ww) * own + ww * world + c.incl[inst.id] + 0.001 * gauss(rnd) - 0.006;
        const key = "bad_" + inst.id;
        if (v > 0) { willing.push(c); c[key] = 0; }
        else if (inst.members.has(c.i) && v < -0.004) {
          c[key] = (c[key] || 0) + 1;
          if (c[key] >= 2) { inst.members.delete(c.i); c.im &= ~inst.bit; c[key] = 0; if (log && c.pop > 5e7) log.push({ year, type: "leave", code: c.code, text: `${c.name} leaves the ${inst.name}` }); }
        }
      }
      if (!inst.founded) {
        inst.ready = willing.length >= 5 ? inst.ready + 1 : 0;
        if (inst.ready >= 2) {
          inst.founded = year; const r = rnd(); inst.rule = INST_RULES[r < 0.45 ? 0 : r < 0.75 ? 2 : 1];
          willing.sort((a, b) => rnd() - 0.5);
          for (const c of willing.slice(0, Math.max(5, Math.round(willing.length * 0.2)))) { inst.members.add(c.i); c.im |= inst.bit; }
          if (log) log.push({ year, type: "institution", text: `${inst.members.size} AI governments found the ${inst.name}, deciding by ${inst.rule}` });
        }
      } else {
        for (const c of willing) if (!inst.members.has(c.i) && rnd() < 0.3) { inst.members.add(c.i); c.im |= inst.bit; }
      }
    }
  }
  // peacekeeping: missions for low and middle-income members at war, funded by members' fees
  const pkI = W.insts[0]; let funds = 0, need = 0;
  for (const i of pkI.members) { const c = C[i]; funds += pkI.fee * c.gdp * c.pop; if (c.war && c.gdp < 20000) need += c.pop * 400; }
  for (const c of C) c.pk = 0;
  if (need > 0) { const cover = Math.min(1, funds / need) * (pkI.rule === "consensus" ? 0.75 : 1); for (const i of pkI.members) { const c = C[i]; if (c.war && c.gdp < 20000) c.pk = cover; } }
  // clean energy fund: members' fees shared among lower-income members
  const cfI = W.insts[1]; let cfFunds = 0, cfNeed = 0;
  for (const i of cfI.members) { const c = C[i]; cfFunds += cfI.fee * c.gdp * c.pop; if (income01(c.gdp) < 0.6) cfNeed += c.gdp * c.pop; }
  W.cfShare = cfNeed > 0 ? Math.min(0.02, cfFunds / cfNeed) : 0;
  // aid by need and governance; pooled aid (Development Fund) is 20% more effective
  let pool = 0, fund = 0;
  for (const c of C) { const amt = c.p.a * c.gdp * c.pop; if (c.im & 4) fund += amt * 1.2; else pool += amt; }
  let ws = 0, wf = 0;
  for (const c of C) { c.aidW = c.gdp < 15000 ? c.pov * c.pop * (1 - 0.5 * c.cor) : 0; ws += c.aidW; if (c.im & 4) wf += c.aidW; }
  for (const c of C) {
    const recv = (ws > 0 ? pool * c.aidW / ws : 0) + (wf > 0 && (c.im & 4) ? fund * c.aidW / wf : 0);
    c.aidIn = clamp(recv / (c.gdp * c.pop) * 0.7, 0, 0.3);
  }
}

// ---------------------------------------------------------------- citizens
function stepCitizens(c, prev, S, rnd, log, year, lastDecision) {
  const ref = (c.hapHist[0] + c.hapHist[1]) / 2;
  let d = c.hap - ref; if (d < 0) d *= 2;
  c.sat = d * 2 - 30 * Math.max(0, c.gini - prev.gini) - 4 * Math.max(0, prev.civ - c.civ) + 0.05 * c.par;
  const latent = sig(-3.0 - 5 * c.sat - 3 * (c.trust - 0.5)) * S.protestSensitivity;
  c.protest = clamp(latent * (0.3 + 0.7 * c.civ), 0, 1); // repression hides protest, it does not remove the anger
  if (log && c.protest > 0.45 && c.pop > 5e6 && rnd() < 0.6) {
    log.push({ year, type: "protest", code: c.code, text: `Mass protests in ${c.name}${lastDecision && year - lastDecision.year < 3 ? `. Last decision: ${lastDecision.text.charAt(0).toLowerCase() + lastDecision.text.slice(1)}` : ""}` });
  }
}

// ---------------------------------------------------------------- one run
function* runGen(data, settings, seed, detail) {
  const S = Object.assign({}, DEFAULTS, settings, { weights: Object.assign({}, DEFAULTS.weights, settings && settings.weights) });
  const rnd = rng32(seed), rndAI = rng32((seed ^ 0x9e3779b9) >>> 0), rndEv = rng32((seed * 2654435761 + 97) >>> 0);
  const W = initWorld(data, S, rnd, rndAI);
  const MW = memberWeights(S);
  const C = W.C, N = C.length, Y = S.years;
  const evRate = EVENTS[S.events] || 1;
  const world = { year: [], pop: [], gdp: [], le: [], hap: [], pov: [], povN: [], gini: [], civ: [], deaths: [], co2: [], temp: [], welfare: [], protests: [], wars: [], insts: [], pol: {}, dims: [] };
  for (const L of LEVERS) world.pol[L] = [];
  const VARS = ["gdp", "cons", "le", "sch", "pov", "gini", "hap", "civ", "par", "cor", "trust", "co2", "lc", "cdr", "hom", "pop", "protest", "W"];
  const series = detail ? {} : null, policies = detail ? {} : null;
  if (detail) { for (const v of VARS) series[v] = new Float32Array((Y + 1) * N); for (const L of LEVERS) policies[L] = new Float32Array((Y + 1) * N); }
  const decisions = detail ? [] : null, events = detail ? [] : null, pending = [];
  const lastDec = new Array(N).fill(null);
  const tmp = new Array(8), w8 = DIMS.map((k) => S.weights[k]);
  function record(t) {
    let pop = 0, gdp = 0, le = 0, hap = 0, povN = 0, gini = 0, civ = 0, deaths = 0, co2 = 0, wel = 0, prot = 0, wars = 0;
    for (const c of C) {
      c.W = scoreArr(dimsArr(c, W.T, tmp), w8);
      pop += c.pop; gdp += c.gdp * c.pop; le += c.le * c.pop; hap += c.hap * c.pop; povN += c.pov * c.pop; gini += c.gini * c.pop;
      civ += c.civ * c.pop; deaths += c.cdr * c.pop / 1e5; co2 += c.co2 * c.pop; wel += c.W * c.pop; if (c.protest > 0.45) prot++; if (c.war) wars++;
      if (detail) { const o = t * N + c.i; for (const v of VARS) series[v][o] = c[v]; for (const L of LEVERS) policies[L][o] = c.p[L]; }
    }
    world.year.push(2025 + t); world.pop.push(pop); world.gdp.push(gdp / pop); world.le.push(le / pop); world.hap.push(hap / pop);
    world.pov.push(povN / pop); world.povN.push(povN); world.gini.push(gini / pop); world.civ.push(civ / pop); world.deaths.push(deaths);
    world.co2.push(co2 / 1e9); world.temp.push(W.T); world.welfare.push(wel / pop); world.protests.push(prot); world.wars.push(wars);
    world.insts.push(W.insts.reduce((s, x) => s + (x.founded ? 1 : 0), 0));
    if (detail) {
      const pol = {}; for (const L of LEVERS) pol[L] = 0; const dd = new Array(8).fill(0);
      for (const c of C) { for (const L of LEVERS) pol[L] += c.p[L] * c.pop; dimsArr(c, W.T, tmp); for (let k = 0; k < 8; k++) dd[k] += tmp[k] * c.pop; }
      for (const L of LEVERS) world.pol[L].push(pol[L] / pop);
      world.dims.push(dd.map((x) => x / pop));
    }
  }
  let lcN = 0, lcD = 0; for (const c of C) { lcN += c.lc * c.co2base * c.pop; lcD += c.co2base * c.pop; } W.globalLc = lcN / lcD;
  for (const c of C) { let mx = 0; for (const j of c.nb) mx = Math.max(mx, C[j].p.m); c.nbMax = mx; }
  W.cfShare = 0;
  record(0);
  yield { t: 0, W, C, world };
  for (let t = 1; t <= Y; t++) {
    const year = 2025 + t; W.year = year;
    const ev = { growth: 0, pandemic: 0, disaster: new Set() };
    const r1 = rndEv(), r2 = rndEv(), r3 = rndEv(), r4 = rndEv();
    if (r1 < 0.015 * evRate) { ev.pandemic = 1; ev.growth -= 0.03; if (events) events.push({ year, type: "pandemic", text: "A new pandemic spreads worldwide" }); }
    if (r2 < 0.03 * evRate) { ev.growth -= 0.025; if (events) events.push({ year, type: "crisis", text: "Global financial crisis" }); }
    if (r3 < 0.02 * evRate) {
      if (r4 < 0.5) { W.techBoost += 0.002; if (events) events.push({ year, type: "tech", text: "Technological breakthrough lifts productivity" }); }
      else { W.greenBoost += 0.3; if (events) events.push({ year, type: "tech", text: "Breakthrough in clean-energy storage" }); }
    }
    const pDis = 0.005 * evRate * (1 + 2 * Math.max(0, W.T - 1.2));
    for (const c of C) { const rd = rndEv(), rs = rndEv(); if (rd < pDis) { ev.disaster.add(c.i); if (events && c.pop > 1e7 && rs < 0.3) events.push({ year, type: "disaster", code: c.code, text: `Climate disaster hits ${c.name}` }); } }
    if (S.governance === "ai") for (const c of C) {
      const dec = decide(c, W, S, rndAI, !!detail, year, MW);
      if (dec) { lastDec[c.i] = dec; if (detail && dec.mx > 0.6) { decisions.push(dec); pending.push(dec); } }
    }
    stepInternational(W, S, rndAI, events, year);
    W.frontier *= Math.exp(W.P.frontier + W.techBoost);
    let em = 0, lN = 0, lD = 0;
    for (const c of C) {
      const prev = stepCountry(c, W, S, rnd, ev);
      stepCitizens(c, prev, S, rnd, events, year, lastDec[c.i]);
      em += c.co2 * c.pop; lN += c.lc * c.E * c.co2base * c.pop; lD += c.E * c.co2base * c.pop;
    }
    W.globalLc = lN / lD; W.cum += em / 1e9; W.T = 1.35 + W.P.tcre * W.cum / 1000;
    stepConflict(W, S, rnd, events, year);
    W.greenBoost *= 0.93;
    if (detail) for (let k = pending.length - 1; k >= 0; k--) {
      const d = pending[k];
      if (year - d.year >= 5) {
        const c = C[W.idx[d.code]]; const now = dimsArr(c, W.T, tmp)[d.ti];
        d.actual = now - d.start;
        d.verdict = d.expect <= 0 ? (d.actual >= -0.005 ? "held" : "failed") : d.actual >= 0.6 * d.expect ? "succeeded" : d.actual > 0 ? "partly" : "failed";
        pending.splice(k, 1);
      }
    }
    record(t);
    W.stats.countryYears += N;
    yield { t, W, C, world, events, decisions };
  }
  const out = { world, stats: W.stats, final: C.map((c) => ({ code: c.code, W: c.W, hap: c.hap, le: c.le, pov: c.pov, civ: c.civ, war: c.war })), warsBetween: W.warsBetween };
  if (detail) {
    out.series = series; out.policies = policies; out.decisions = decisions; out.events = events; out.codes = C.map((c) => c.code);
    out.institutions = W.insts.map((x) => ({ id: x.id, name: x.name, founded: x.founded, rule: x.rule, members: [...x.members].map((i) => C[i].code) }));
    out.members = MEMBERS.map((m) => m.name);
    out.science = W.P; out.seed = seed;
  }
  return out;
}
function runOne(data, settings, seed, detail) {
  const g = runGen(data, settings, seed, detail); let r = g.next();
  while (!r.done) r = g.next();
  return r.value;
}

// ---------------------------------------------------------------- many runs
function quantiles(arrs, qs) {
  const T = arrs[0].length; const out = qs.map(() => new Array(T));
  for (let t = 0; t < T; t++) { const col = arrs.map((a) => a[t]).sort((x, y) => x - y); qs.forEach((q, k) => (out[k][t] = col[Math.min(col.length - 1, Math.floor(q * (col.length - 1) + 0.5))])); }
  return out;
}
const SEED_STEP = 7919;
function summarize(worlds, seeds) {
  const keys = ["pop", "gdp", "le", "hap", "pov", "povN", "gini", "civ", "deaths", "co2", "temp", "welfare", "protests", "wars", "insts"];
  const fan = { year: worlds[0].year };
  for (const k of keys) fan[k] = quantiles(worlds.map((w) => w[k]), [0.05, 0.25, 0.5, 0.75, 0.95]);
  // the most typical run: final thriving score closest to the median of all runs
  const L = worlds[0].year.length - 1, at = (y) => Math.min(L, y - 2025);
  const med = fan.welfare[2][L];
  let best = 0; worlds.forEach((w, i) => { if (Math.abs(w.welfare[L] - med) < Math.abs(worlds[best].welfare[L] - med)) best = i; });
  const n = worlds.length, frac = (f) => Math.round(100 * worlds.filter(f).length / n);
  const endYear = worlds[0].year[L];
  const cards = [
    { key: "poverty", pct: frac((w) => w.pov[at(2060)] < 0.03), text: "extreme poverty falls below 3% of people by 2060" },
    { key: "warming", pct: frac((w) => w.temp[L] < 2.0), text: `warming stays below 2 °C in ${endYear}` },
    { key: "peace", pct: frac((w) => w.deaths[L] < w.deaths[0] * 0.5), text: `conflict deaths in ${endYear} are less than half of today's` },
    { key: "bigwar", pct: frac((w) => w.deaths.some((d, t) => t > 0 && d > 300000)), text: "a year with more than 300,000 conflict deaths occurs" },
    { key: "freedom", pct: frac((w) => w.civ[L] > w.civ[0] + 0.02), text: "civil liberties end higher than today" },
    { key: "happy", pct: frac((w) => w.hap[L] > w.hap[0] + 0.5), text: "average life satisfaction rises by more than half a point" },
  ];
  const finals = worlds.map((w) => w.welfare[L]).sort((a, b) => a - b);
  return { fan, cards, runs: n, typicalSeed: seeds[best], typicalRun: best + 1, finals };
}
function runMany(data, settings, onProgress) {
  const S = Object.assign({}, DEFAULTS, settings);
  const worlds = [], seeds = [];
  for (let r = 0; r < S.runs; r++) {
    const seed = S.seed + r * SEED_STEP; seeds.push(seed);
    worlds.push(runOne(data, S, seed, false).world);
    if (onProgress) onProgress((r + 1) / (S.runs + 1));
  }
  const sum = summarize(worlds, seeds);
  sum.story = runOne(data, S, sum.typicalSeed, true);
  sum.settings = S;
  if (onProgress) onProgress(1);
  return sum;
}

const API = { RULES, DEFAULTS, SCIENCE, DIMS, MEMBERS, LEVERS, LEVER_NAME, SEED_STEP, runOne, runGen, runMany, summarize, dims, score };
if (typeof module !== "undefined" && module.exports) module.exports = API;
root.AIWorld = API;
if (typeof self !== "undefined" && typeof window === "undefined" && typeof importScripts === "function") {
  let DATA = null, live = null;
  self.onmessage = (e) => {
    const m = e.data;
    if (m.type === "data") { DATA = m.data; return; }
    if (m.type === "batch") {
      const worlds = [];
      for (const seed of m.seeds) { worlds.push(runOne(DATA, m.settings, seed, false).world); self.postMessage({ type: "tick", job: m.job }); }
      self.postMessage({ type: "batch", job: m.job, worlds, seeds: m.seeds });
    }
    if (m.type === "story") self.postMessage({ type: "story", job: m.job, res: runOne(DATA, m.settings, m.seed, true) });
    if (m.type === "fast") { if (live && live.job === m.job) live.pace = 0; }
    if (m.type === "live") {
      live = { job: m.job, pace: m.pace };
      const g = runGen(DATA, m.settings, m.seed, true); const t0 = Date.now(); let compute = 0;
      const tick = () => {
        const s0 = Date.now(); const r = g.next(); compute += Date.now() - s0;
        if (r.done) { self.postMessage({ type: "story", job: m.job, res: r.value, compute, wall: Date.now() - t0 }); live = null; return; }
        const { t, C, world, events, decisions } = r.value;
        const w = new Float32Array(C.length); for (const c of C) w[c.i] = c.W;
        const yr = 2025 + t;
        self.postMessage({ type: "year", job: m.job, t, w, stats: Object.assign({}, r.value.W.stats),
          world: { welfare: world.welfare[t], pov: world.pov[t], deaths: world.deaths[t], temp: world.temp[t] },
          events: (events || []).filter((e) => e.year === yr && e.type !== "leave").slice(-6),
          enacted: (decisions || []).filter((d) => d.year === yr).length });
        setTimeout(tick, live ? live.pace : 0);
      };
      tick();
    }
  };
}
})(typeof self !== "undefined" ? self : globalThis);
