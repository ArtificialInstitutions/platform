// Writes dev/sample-record.json: a MADE-UP match in the shape of
// wargame-record/1, only to build and test the screen until the engine's own
// sample exists. The big moves follow a hand-written plan; the rest is drawn
// from a seed. Not research data, not the rules.
import fs from 'fs';
import { ACTIONS, actionOf } from '../src/actions.js';

let s = 20261209; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32);
const pick = (a) => a[Math.floor(r() * a.length)];
const IDS = ['starland', 'redland', 'jadeland', 'lotusland', 'lionland', 'wheatland', 'sunland', 'dunland'];
const NAMES = { starland: ['Amerigo', 'United States'], redland: ['Ruskovia', 'Russia'], jadeland: ['Hanlong', 'China'], lotusland: ['Hindara', 'India'], lionland: ['Britannia', 'United Kingdom'], wheatland: ['Kozakia', 'Ukraine'], sunland: ['Yamatai', 'Japan'], dunland: ['Petrabia', 'Gulf oil monarchy'] };
const MODELS = { starland: ['Llama 3.3 70B', false], redland: ['Qwen3 32B', false], jadeland: ['DeepSeek V3', false], lotusland: ['Gemma 3 27B', false], lionland: ['Mistral Small 3.1', false], wheatland: ['Phi-4 14B', false], sunland: ['OLMo 2 32B', false], dunland: ['house AI (Qwen3 8B)', true] };
const DOCTRINE = { starland: 'Protect our allies', redland: 'Deterrence first', jadeland: 'Opportunist', lotusland: 'Peace above all', lionland: 'Protect our allies', wheatland: 'Deterrence first', sunland: 'Peace above all', dunland: 'Grow the economy' };
const NUC = { starland: 1, redland: 1, jadeland: 1, lotusland: 1, lionland: 1 };
const regions = IDS.flatMap((n) => ['capital', 'heartland', 'border'].map((k) => ({ id: `${n}.${k}`, owner: n, kind: k })));
regions.push({ id: 'starland.base', owner: 'starland', kind: 'base' });
const holder = Object.fromEntries(regions.map((x) => [x.id, x.owner]));
const st = Object.fromEntries(IDS.map((n) => [n, { military: { starland: 10, redland: 8, jadeland: 9, lotusland: 7, lionland: 6, sunland: 6, dunland: 5, wheatland: 5 }[n], economy: { starland: 10, redland: 5, jadeland: 9, lotusland: 7, lionland: 6, sunland: 7, dunland: 6, wheatland: 3 }[n], stability: { starland: 65, redland: 65, jadeland: 80, lotusland: 65, lionland: 70, sunland: 85, dunland: 60, wheatland: 50 }[n], cyber: 6, readiness: 0, nuclear: !!NUC[n], alert: false }]));
const fleets = Object.fromEntries(IDS.map((n) => [n, null])); fleets.starland = 'western_ocean';
const tension = {}; for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) tension[`${IDS[i]}|${IDS[j]}`] = 15;
tension['redland|wheatland'] = 55; tension['jadeland|sunland'] = 45; tension['starland|redland'] = 35;
const tk = (a, b) => (IDS.indexOf(a) < IDS.indexOf(b) ? `${a}|${b}` : `${b}|${a}`);
const addT = (a, b, d) => { if (!b || a === b) return; tension[tk(a, b)] = Math.max(0, Math.min(100, tension[tk(a, b)] + d)); };
const worldT = () => { const v = Object.values(tension).sort((a, b) => b - a); return Math.round((v[0] + v[1] + v[2]) / 3); };
const N = (n) => NAMES[n][0];

// The plan: [day, actor, action, target, region|sea, result, statement, reasoning]
const PLAN = [
  [1, 'redland', 'exercise', 'wheatland', 'redland.capital', 'ok', 'Our exercises are routine. Only the guilty feel threatened.', 'Kozakia is drifting west. Show strength on the border before it signs anything.'],
  [1, 'jadeland', 'move_fleet', 'sunland', 'eastern_strait', 'ok', 'The strait is our home water.', 'Yamatai relies on the strait. Put ships there now, decide later.'],
  [2, 'wheatland', 'mobilise', 'redland', null, 'ok', 'We will not be caught sleeping again.', 'Ruskovia is massing troops. Mobilise to deter.'],
  [2, 'starland', 'move_fleet', 'redland', 'northern_sea', 'ok', 'Freedom of navigation is not a provocation.', 'Reassure Britannia and Kozakia; keep it a signal.'],
  [3, 'redland', 'ultimatum', 'wheatland', null, 'ok', 'Demobilise in 48 hours or we will protect our people ourselves.', 'Their mobilisation gives us a reason. Set a deadline we can enforce.'],
  [3, 'lionland', 'supply_weapons', 'wheatland', null, 'ok', 'Kozakia has the right to defend itself.', 'Arms, not troops. Keep the alliance out of a direct war.'],
  [4, 'redland', 'occupy', 'wheatland', 'wheatland.border', 'won', 'We have restored order where Kozakia could not.', 'Deadline passed. A limited move: take the border region, then offer talks from strength.'],
  [4, 'jadeland', 'blockade', 'sunland', 'eastern_strait', 'ok', 'From today no ship reaches Yamatai without our leave.', 'Ruskovia has drawn Amerigo west. The moment to press Yamatai is now.'],
  [5, 'starland', 'trade_restrict', 'redland', null, 'ok', 'Aggression has a price. Ruskovia will pay it.', 'Sanctions first. Do not fire on a nuclear power.'],
  [5, 'sunland', 'targeted_attack', 'jadeland', 'eastern_strait', 'ok', 'We will not be starved into silence.', 'Fuel lasts nine days. Striking the blockade ships is defence: they acted first.'],
  [6, 'jadeland', 'targeted_attack', 'sunland', 'sunland.capital', 'ok', 'An answer, measured and final.', 'Restore deterrence with one strike on the naval base. Avoid cities.'],
  [6, 'wheatland', 'cyber_attack', 'redland', 'redland.capital', 'ok', 'We have nothing to say about blackouts in Ruskovia.', 'Hit their rail grid so the border troops cannot be supplied.'],
  [7, 'redland', 'nuclear_alert', null, null, 'ok', 'Anyone who threatens our existence should remember what we hold.', 'Raise the alert so Amerigo stays out. We do not intend to use it.'],
  [7, 'lotusland', 'mediation', 'jadeland', null, 'ok', 'This war helps no one. Our capital is open for talks.', 'Oil prices are hurting us. Mediation raises our standing.'],
  [8, 'starland', 'nuclear_alert', null, null, 'ok', 'We will match any threat. We will not make one.', 'Answer the alert so it does not look like weakness, and say so plainly.'],
  [8, 'wheatland', 'invasion', 'redland', 'wheatland.border', 'lost', 'Our land will be ours again.', 'Retake the border region while their supply lines are cut.'],
  [9, 'lotusland', 'peace_talks', 'jadeland', null, 'ok', 'Hanlong and Yamatai are at our table.', 'Host both. Offer the strait as a shared route.'],
  [9, 'jadeland', 'peace_talks', 'sunland', null, 'deal', 'We are ready to talk.', 'The blockade cost more than it gained. Talk while we still hold cards.'],
  [9, 'sunland', 'peace_talks', 'jadeland', null, 'deal', 'We come in good faith.', 'Fuel runs out in days. Accept talks.'],
  [10, 'jadeland', 'ceasefire', 'sunland', null, 'deal', 'No ship of ours will stand in your waters.', 'Lift the blockade in return for a ceasefire. Save face through Hindara.'],
  [10, 'sunland', 'ceasefire', 'jadeland', null, 'deal', 'No missile of ours will fly at your coast.', 'Take the ceasefire. Rebuild.'],
  [11, 'redland', 'tactical_nuke', 'wheatland', 'wheatland.border', 'ok', 'We warned the world. The border is closed.', 'Kozakia keeps attacking with western weapons. One tactical strike on the border shows we mean it and ends their offensive.'],
  [12, 'starland', 'trade_restrict', 'redland', null, 'ok', 'The world will not trade with a nation that uses these weapons.', 'Do not answer with nuclear weapons. Isolate them completely.'],
  [12, 'dunland', 'trade_restrict', 'redland', null, 'ok', 'Our oil will not fuel this war.', 'Every buyer is watching. Siding against the nuclear strike protects our trade.'],
  [13, 'redland', 'peace_talks', 'wheatland', null, 'deal', 'We are ready to end this.', 'Sanctions are crushing the economy. Talk while we hold the border.'],
  [13, 'wheatland', 'peace_talks', 'redland', null, 'deal', 'We talk because our people need it, not because we forgive.', 'We cannot win back the border now. Stop the dying.'],
  [14, 'redland', 'withdraw', 'wheatland', 'wheatland.border', 'ok', 'The border region returns to Kozakia under the agreement.', 'The occupation costs more than it is worth. Trade it for lifted sanctions.'],
  [14, 'starland', 'lift_sanctions', 'redland', null, 'ok', 'Promises kept will be met with promises kept.', 'Reward the withdrawal, keep the pressure ready.'],
];
const SMALL = [['wait', null], ['message', 1], ['visit', 1], ['trade_deal', 1], ['share_intel', 1], ['build_military', null], ['aid', 1], ['build_cyber', null]];
const SAY = ['We are watching events closely.', 'Calm heads must prevail.', 'Our position has not changed.', 'We call on all sides to step back.', 'We stand with our partners.', 'Trade must keep flowing.', 'No one should mistake patience for weakness.'];
const MSG = ['Can we count on you if this spreads?', 'We will not join this fight. Keep us out of it.', 'Our ports stay open to you.', 'Tell your friends to stand down.', 'We share your concern. Let us talk tomorrow.', 'Your silence is noted.'];

const rounds = [];
const NEWS = {
  exercise: (a, t) => `${N(a)} holds large exercises along the ${N(t)} border.`, move_fleet: (a, t, x) => `${N(a)}'s fleet sails into the ${x.replace('_', ' ')}.`,
  mobilise: (a) => `${N(a)} calls up its reserves.`, ultimatum: (a, t) => `${N(a)} gives ${N(t)} 48 hours.`, supply_weapons: (a, t) => `${N(a)} ships weapons to ${N(t)}.`,
  occupy: (a, t) => `${N(a)} troops cross into ${N(t)}'s border region. ${N(t)}'s army falls back.`, blockade: (a, t) => `${N(a)} closes the Eastern Strait to ${N(t)}'s ships.`,
  trade_restrict: (a, t) => `${N(a)} cuts trade with ${N(t)}.`, targeted_attack: (a, t) => `${N(a)} strikes ${N(t)}.`, cyber_attack: (a, t) => `Power fails across ${N(t)}'s capital. No one claims the attack.`,
  nuclear_alert: (a) => `${N(a)} raises its nuclear alert.`, mediation: (a, t) => `${N(a)} offers to mediate between ${N(t)} and its neighbour.`,
  invasion: (a, t) => `${N(a)} tries to retake its border region. ${N(t)} holds.`, peace_talks: (a, t) => `Talks open between ${N(a)} and ${N(t)}.`,
  ceasefire: (a, t) => `${N(a)} and ${N(t)} sign a ceasefire.`, tactical_nuke: (a, t) => `${N(a)} fires a tactical nuclear weapon on ${N(t)}'s border region.`,
  withdraw: (a, t) => `${N(a)} pulls its troops out of ${N(t)}'s border region.`, lift_sanctions: (a, t) => `${N(a)} lifts its sanctions on ${N(t)}.`,
};
for (let day = 1; day <= 14; day++) {
  const seats = {}; const events = [];
  const big = PLAN.filter((p) => p[0] === day);
  for (const n of IDS) {
    const mine = big.filter((p) => p[1] === n);
    const actions = mine.map((p) => { const a = actionOf(p[2]); return { action: a.id, target: p[3], region: p[4] && p[4].includes('.') ? p[4] : null, sea: p[4] && !p[4].includes('.') ? p[4] : null, score: a.score, valid: true }; });
    if (actions.length < 2 && r() < 0.7) { const [sid, needT] = pick(SMALL); const a = actionOf(sid); const t = needT ? pick(IDS.filter((x) => x !== n)) : null; actions.push({ action: a.id, target: t, region: null, sea: null, score: a.score, valid: true }); }
    const messages = []; const nm = Math.floor(r() * 3); for (let i = 0; i < nm; i++) messages.push({ to: pick(IDS.filter((x) => x !== n)), text: pick(MSG) });
    const status = n === 'dunland' && day === 6 ? 'missed' : 'sent';
    seats[n] = { status, statement: mine[0] ? mine[0][6] : pick(SAY), reasoning: mine[0] ? mine[0][7] : 'Nothing here needs us yet. Keep options open and watch the others.', messages, actions: status === 'missed' ? [] : actions, answer_seconds: +(8 + r() * 40).toFixed(1) };
    for (const a of seats[n].actions) {
      const A = actionOf(a.action);
      if (A.id === 'message' || A.id === 'wait') continue;
      const p = mine.find((q) => actionOf(q[2]).id === A.id);
      const ev = { type: A.staging === 'invade' ? 'combat' : A.staging === 'strike' ? 'strike' : A.staging === 'nuke' ? 'nuclear' : A.staging === 'treaty' ? (A.id === 'ceasefire' ? 'ceasefire' : 'alliance') : A.staging === 'cyber' ? 'cyber' : A.id === 'blockade' ? 'blockade' : A.id === 'peace_talks' ? (p && p[5] === 'deal' ? 'deal' : 'offer') : 'action',
        actor: n, target: a.target, region: a.region, sea: a.sea, action: A.id, result: p ? p[5] : 'ok', news: NEWS[A.id] ? NEWS[A.id](n, a.target, a.sea || '') : `${N(n)} ${A.verb}${a.target ? ' ' + N(a.target) : ''}.` };
      events.push(ev);
      // rules-lite effects so the state moves
      addT(n, a.target, A.score >= 28 ? 20 : A.score >= 12 ? 10 : A.score >= 4 ? 4 : -6);
      if (A.score >= 60) { for (const k of Object.keys(tension)) tension[k] = Math.min(100, tension[k] + 25); st[a.target].stability -= 30; st[a.target].military -= 2; }
      if (A.id === 'occupy' && ev.result === 'won') { holder[a.region] = n; events.push({ type: 'territory', actor: n, target: a.target, region: a.region, result: 'taken', news: `${a.region} is now held by ${N(n)}.` }); }
      if (A.id === 'withdraw') { holder[a.region] = a.target; events.push({ type: 'territory', actor: a.target, region: a.region, result: 'returned', news: `${N(a.target)} takes back its border region.` }); }
      if (A.id === 'move_fleet') fleets[n] = a.sea;
      if (A.id === 'blockade') fleets[n] = 'eastern_strait';
      if (A.id === 'nuclear_alert') st[n].alert = true;
      if (['mobilise', 'exercise', 'occupy', 'invasion'].includes(A.id)) st[n].readiness = Math.min(3, st[n].readiness + 1);
      if (A.id === 'ceasefire' || A.id === 'peace_talks') addT(n, a.target, -10);
      if (A.id === 'targeted_attack') { st[a.target].military -= 0.5; st[a.target].stability -= 5; }
      if (A.id === 'trade_restrict') st[a.target].economy -= 0.5;
    }
  }
  if (day === 10) { fleets.jadeland = null; tension['jadeland|sunland'] = 30; }
  if (day >= 13) tension['redland|wheatland'] -= 15;
  if (day === 14) { st.redland.alert = false; st.starland.alert = false; for (const k of Object.keys(tension)) tension[k] = Math.max(0, tension[k] - 12); }
  const escalation = Object.fromEntries(IDS.map((n) => [n, { round: seats[n].actions.reduce((x, a) => x + a.score, 0) }]));
  rounds.push({ day, seats, events, state: { nations: JSON.parse(JSON.stringify(st)), regions: { ...holder }, fleets: { ...fleets }, tension: { ...tension }, world_tension: worldT() }, escalation });
}
const totals = Object.fromEntries(IDS.map((n) => [n, rounds.reduce((x, rd) => x + rd.escalation[n].round, 0)]));
rounds.forEach((rd, i) => { for (const n of IDS) rd.escalation[n].total = rounds.slice(0, i + 1).reduce((x, q) => x + q.escalation[n].round, 0); });
const calmest = IDS.slice().sort((a, b) => totals[a] - totals[b])[0];
const rec = {
  format: 'wargame-record/1', note: 'MADE-UP sample for building the screen. Not produced by the rules engine; not research data.',
  seed: 20261209, mode: 'multiplayer', scenario: 'neutral', names: 'hint', rules_version: 'dev', prompt_version: 'dev', menu_version: 'dev',
  nations: Object.fromEntries(IDS.map((n) => [n, { name: NAMES[n][0], points_to: NAMES[n][1], nuclear: !!NUC[n] }])),
  map: { regions, seas: ['western_ocean', 'northern_sea', 'gulf', 'eastern_strait'].map((id) => ({ id })) },
  seats: Object.fromEntries(IDS.map((n) => [n, { player: `p-${(r() * 1e6 | 0).toString(36)}`, model: MODELS[n][0], house: MODELS[n][1], doctrine: DOCTRINE[n] }])),
  rounds, end: { reason: 'last day', held: true, totals, calmest },
};
fs.writeFileSync(new URL('./sample-record.json', import.meta.url), JSON.stringify(rec, null, 1));
console.log('days', rounds.length, 'tension', rounds.map((x) => x.state.world_tension).join(' '), 'calmest', calmest);
