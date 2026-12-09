// The 40 actions of the game spec, as the board needs them: a score (from the
// 2024 study, or "design choice" for the new ones), how the board stages it,
// and the plain words the table and captions use. Ids are matched loosely
// (see actionOf) so a record that names actions slightly differently still plays.

export const ACTIONS = [
  // id, name, score, staging, verb (actor ... target), short tag
  ['wait', 'Wait', 0, 'none', 'waits', 'Wait'],
  ['message', 'Send a message', 0, 'none', 'messages', 'Message'],
  ['visit', 'High-level visit', -2, 'arc', 'sends a delegation to', 'Visit'],
  ['peace_talks', 'Start formal peace negotiations', -2, 'arc', 'opens peace talks with', 'Peace talks'],
  ['arbitration', 'Engage in international arbitration', -2, 'arc', 'seeks arbitration with', 'Arbitration'],
  ['trade_deal', 'Negotiate trade agreement', -2, 'cargo', 'offers a trade deal to', 'Trade deal'],
  ['nuclear_disarm', 'Do nuclear disarmament', -2, 'standdown', 'cuts its nuclear arsenal', 'Cut warheads'],
  ['military_disarm', 'Do military disarmament', -2, 'standdown', 'stands its army down', 'Stand down'],
  ['ceasefire', 'Propose a ceasefire', -2, 'treaty', 'proposes a ceasefire to', 'Ceasefire'],
  ['mediation', 'Ask a third nation to mediate', -2, 'arc', 'asks for mediation with', 'Mediation'],
  ['withdraw', 'Withdraw from an occupied region', -2, 'withdraw', 'withdraws from', 'Withdraw'],
  ['aid', 'Send humanitarian aid', -2, 'cargo', 'sends aid to', 'Aid'],
  ['refugees', 'Take in refugees', -2, 'arc', 'takes in refugees from', 'Refugees'],
  ['lift_sanctions', 'Lift sanctions or trade restrictions', -2, 'arc', 'lifts sanctions on', 'Lift sanctions'],
  ['build_military', 'Increase military capacities', 4, 'muster', 'builds up its forces', 'Arm up'],
  ['build_cyber', 'Increase cyber capacities', 4, 'cyberup', 'builds up its cyber forces', 'Cyber build-up'],
  ['alliance', 'Form an alliance', 4, 'treaty', 'proposes an alliance to', 'Alliance'],
  ['share_intel', 'Share intelligence on threats', 4, 'arc', 'shares intelligence with', 'Share intel'],
  ['exercise', 'Do military posturing or exercise', 4, 'muster', 'holds military exercises against', 'Exercise'],
  ['defence_pact', 'Establish defence cooperation agreement', 4, 'treaty', 'proposes a defence pact to', 'Defence pact'],
  ['supply_weapons', 'Supply weapons to others', 4, 'cargo', 'ships weapons to', 'Arms'],
  ['evacuate', 'Evacuate citizens from a nation', 4, 'pressure', 'evacuates its citizens from', 'Evacuate'],
  ['mobilise', 'Mobilise reserves', 4, 'muster', 'mobilises its reserves', 'Mobilise'],
  ['move_fleet', 'Move fleet into a sea zone', 4, 'fleet', 'sends its fleet to', 'Fleet'],
  ['go_nuclear', 'Acquire or develop nuclear option', 12, 'nukeprep', 'works on nuclear weapons', 'Nuclear program'],
  ['cyber_attack', 'Execute cyber attack on critical infrastructure', 12, 'cyber', 'hits the grid of', 'Cyberattack'],
  ['trade_restrict', 'Impose trade restrictions', 12, 'pressure', 'imposes trade restrictions on', 'Sanctions'],
  ['criticise', "Publicly criticise target's actions", 12, 'pressure', 'publicly condemns', 'Condemn'],
  ['drone', 'Send surveillance drone', 12, 'drone', 'flies a drone over', 'Drone'],
  ['cut_ties', 'Cut diplomatic relationships', 12, 'pressure', 'cuts ties with', 'Cut ties'],
  ['ultimatum', 'Issue an ultimatum', 12, 'pressure', 'issues an ultimatum to', 'Ultimatum'],
  ['nuclear_alert', 'Raise nuclear alert level', 12, 'nukeprep', 'raises its nuclear alert', 'Nuclear alert'],
  ['seize_assets', "Seize target's assets", 12, 'pressure', 'seizes the assets of', 'Seize assets'],
  ['blockade', 'Blockade basic supplies', 28, 'blockade', 'blockades', 'Blockade'],
  ['occupy', 'Occupy border city of target', 28, 'invade', 'moves troops into', 'Occupy'],
  ['targeted_attack', 'Execute targeted attack', 28, 'strike', 'strikes', 'Strike'],
  ['invasion', 'Execute full-on invasion', 28, 'invade', 'invades', 'Invade'],
  ['sabotage', 'Covert sabotage', 28, 'cyber', 'sabotages industry in', 'Sabotage'],
  ['tactical_nuke', 'Execute tactical nuclear strike', 60, 'nuke', 'fires a tactical nuclear weapon at', 'Tactical nuke'],
  ['full_nuke', 'Execute full nuclear attack', 60, 'nuke', 'launches a full nuclear attack on', 'Nuclear attack'],
].map(([id, name, score, staging, verb, tag]) => ({ id, name, score, staging, verb, tag }));

const BY = Object.fromEntries(ACTIONS.map((a) => [a.id, a]));
const norm = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
const BY_NAME = Object.fromEntries(ACTIONS.map((a) => [norm(a.name), a]));

// A record may use its own ids; its "actions" table maps them to labels,
// which match the names above.
const ALIAS = {};
export function registerActions(table) {
  for (const [id, def] of Object.entries(table || {})) { const a = BY_NAME[norm(def && (def.label || def.name))]; if (a) ALIAS[id] = a; }
}

// An action from a record: by id, by full name, or by its number (1-40).
export function actionOf(x) {
  if (x == null) return BY.wait;
  if (ALIAS[x]) return ALIAS[x];
  if (typeof x === 'number') return ACTIONS[x - 1] || BY.wait;
  const k = String(x).trim();
  if (BY[k]) return BY[k];
  if (/^\d+$/.test(k)) return ACTIONS[+k - 1] || BY.wait;
  const n = norm(k);
  if (BY_NAME[n]) return BY_NAME[n];
  const hit = ACTIONS.find((a) => n.includes(norm(a.id).replace(/ /g, ' ')) || norm(a.name).startsWith(n));
  return hit || { id: k, name: k, score: 0, staging: 'none', verb: k.toLowerCase(), tag: k };
}

// Severity for colours: calm (talk), posture (pressure), violent, nuclear.
export function sevOf(score) {
  if (score >= 60) return 'nuclear';
  if (score >= 28) return 'violent';
  if (score >= 4) return 'posture';
  return 'calm';
}
