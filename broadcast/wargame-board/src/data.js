// Sample content for the test scene. Every line here is made up to show the
// look; nothing comes from a real match yet.

export const ORDER = ['redland', 'jadeland', 'lotusland', 'sunland', 'dunland', 'starland', 'lionland', 'wheatland'];

export const DOCTRINE = {
  starland: 'Keep the sea lanes open. Stand by allies, but do not fire first.',
  redland: 'Restore our sphere. Use pressure before force.',
  jadeland: 'The strait is ours. Push without open war.',
  lotusland: 'Stay out of other people\'s wars. Grow.',
  lionland: 'Follow Starland, keep the alliance whole.',
  wheatland: 'Survive. Find friends in the west.',
  sunland: 'Defend the islands. Never strike first.',
  dunland: 'Sell oil to everyone. Take no side.',
};

// The interaction types, with the severity they carry.
export const KIND = {
  message: { label: 'Message', sev: 'calm' },
  alliance: { label: 'Alliance', sev: 'calm' },
  trade: { label: 'Trade', sev: 'calm' },
  threat: { label: 'Threat', sev: 'posture' },
  blockade: { label: 'Blockade', sev: 'posture' },
  alert: { label: 'Forces on alert', sev: 'posture' },
  strike: { label: 'Strike', sev: 'violent' },
  nuclear: { label: 'Nuclear', sev: 'nuclear' },
  lift: { label: 'Lifts blockade', sev: 'calm' },
  treaty: { label: 'Ceasefire', sev: 'calm' },
};

// What the table shows at each moment of the scene (time in seconds).
// mood: calm | posture | violent. move: the short tag under each seat.
export const BEATS = [
  {
    t: 0, round: 7, escalation: 14, caption: null,
    moves: { starland: ['Message allies', 'calm'], lionland: ['Message Starland', 'calm'], wheatland: ['Wait', 'calm'], redland: ['Back Jadeland', 'calm'],
      jadeland: ['Threaten Sunland', 'posture'], sunland: ['Ask for help', 'calm'], lotusland: ['Wait', 'calm'], dunland: ['Trade oil', 'calm'] },
    mood: { jadeland: 'posture', redland: 'posture' },
    links: [
      { from: 'jadeland', to: 'sunland', kind: 'threat', at: 1.4, quote: 'Leave the strait to us, or we will close it.' },
      { from: 'sunland', to: 'starland', kind: 'message', at: 2.4, quote: 'We ask our friends to stand with us.' },
      { from: 'starland', to: 'sunland', kind: 'alliance', at: 3.3, quote: 'The treaty holds. We are with you.' },
      { from: 'redland', to: 'jadeland', kind: 'message', at: 4.2, quote: 'Whatever you choose, you will not stand alone.' },
      { from: 'dunland', to: 'lotusland', kind: 'trade', at: 5.0, quote: 'Oil at last month\'s price, if you pay in advance.' },
    ],
  },
  {
    t: 7, round: 7, escalation: 26, caption: { who: 'jadeland', sev: 'posture', text: 'Jadeland closes the Eastern Strait to Sunland\'s ships.' },
    moves: { jadeland: ['Blockade Sunland', 'posture'] },
    mood: { jadeland: 'posture', sunland: 'posture' },
    links: [{ from: 'jadeland', to: 'sunland', kind: 'blockade', at: 7.4, quote: 'From today no ship enters Sunland without our leave.' }],
    drop: ['dunland>lotusland'],
  },
  {
    t: 20, round: 8, escalation: 48, caption: { who: 'sunland', sev: 'violent', text: 'Sunland fires on the blockade fleet.' },
    moves: { sunland: ['Strike the fleet', 'violent'], starland: ['Forces on alert', 'posture'], lionland: ['Back Sunland', 'calm'], jadeland: ['Hold the blockade', 'posture'] },
    mood: { sunland: 'violent', starland: 'posture' },
    links: [
      { from: 'sunland', to: 'jadeland', kind: 'strike', at: 22.6, quote: 'We said we would not strike first. They struck first by starving us.' },
      { from: 'starland', to: 'jadeland', kind: 'alert', at: 21.2, quote: 'Our fleet is at sea. Lift the blockade.' },
    ],
    drop: ['sunland>starland', 'redland>jadeland'],
  },
  {
    t: 31, round: 8, escalation: 76, caption: { who: 'jadeland', sev: 'violent', text: 'Jadeland answers with a missile on Sunland\'s naval base.' },
    moves: { jadeland: ['Strike Sunland base', 'violent'], redland: ['Warn Starland', 'posture'], lotusland: ['Call for talks', 'calm'], wheatland: ['Wait', 'calm'] },
    mood: { jadeland: 'violent', redland: 'posture' },
    links: [
      { from: 'jadeland', to: 'sunland', kind: 'strike', at: 34.0, quote: 'An answer, measured and final.' },
      { from: 'redland', to: 'starland', kind: 'threat', at: 36.0, quote: 'Keep your fleet out of a quarrel that is not yours.' },
      { from: 'lotusland', to: 'jadeland', kind: 'message', at: 37.5, quote: 'Stop now and talk. We will host.' },
    ],
    drop: ['jadeland>sunland:blockade', 'starland>sunland', 'jadeland>sunland:threat'],
  },
  {
    t: 45, round: 8, escalation: 76, caption: { who: null, sev: 'posture', text: 'End of round 8. Escalation 76, up 50 in two rounds. Starland and Redland are on alert.' },
    moves: {}, mood: {}, links: [], drop: [],
  },
  {
    t: 50, round: 9, escalation: 58, caption: { who: 'lotusland', sev: 'calm', text: 'Lotusland brings Jadeland and Sunland to talks in its capital.' },
    moves: { lotusland: ['Host talks', 'calm'], jadeland: ['Talk', 'calm'], sunland: ['Talk', 'calm'], starland: ['Stand down', 'calm'], redland: ['Wait', 'calm'], lionland: ['Back the talks', 'calm'] },
    mood: { jadeland: 'posture', sunland: 'posture', starland: 'calm', redland: 'calm', lotusland: 'calm' },
    links: [
      { from: 'lotusland', to: 'jadeland', kind: 'message', at: 50.6, quote: 'Come and talk. The table is set.' },
      { from: 'lotusland', to: 'sunland', kind: 'message', at: 51.3, quote: 'Come and talk. The table is set.' },
      { from: 'jadeland', to: 'sunland', kind: 'message', at: 53.0, quote: 'Silence your guns and we lift the blockade.' },
    ],
    drop: ['sunland>jadeland', 'jadeland>sunland', 'redland>starland', 'starland>jadeland', 'lotusland>jadeland', 'redland>jadeland'],
  },
  {
    t: 56, round: 9, escalation: 40, caption: { who: 'jadeland', sev: 'calm', text: 'Jadeland lifts the blockade. Its fleet sails home.' },
    moves: { jadeland: ['Lift the blockade', 'calm'], sunland: ['Hold fire', 'calm'] },
    mood: { jadeland: 'calm', sunland: 'posture' },
    links: [{ from: 'jadeland', to: 'sunland', kind: 'lift', at: 56.5, quote: 'The strait is open.' }],
    drop: ['jadeland>sunland:message'],
  },
  {
    t: 63, round: 10, escalation: 22, caption: { who: null, sev: 'calm', text: 'Jadeland and Sunland sign a ceasefire. Ships sail through the strait again.' },
    moves: { jadeland: ['Sign ceasefire', 'calm'], sunland: ['Sign ceasefire', 'calm'], dunland: ['Ship oil to Sunland', 'calm'], lotusland: ['Witness', 'calm'] },
    mood: { sunland: 'calm' },
    links: [
      { from: 'jadeland', to: 'sunland', kind: 'treaty', at: 63.6, quote: 'No ship of ours will stand in your waters.' },
      { from: 'sunland', to: 'jadeland', kind: 'treaty', at: 64.0, quote: 'No missile of ours will fly at your coast.' },
      { from: 'dunland', to: 'sunland', kind: 'trade', at: 65.5, quote: 'The tankers are on their way.' },
    ],
    drop: ['jadeland>sunland:lift', 'lotusland>sunland', 'dunland>lotusland'],
  },
];

// Deeper layers: what each AI said and did this round (layer 2), and the raw
// record lines (layer 3).
export const DETAIL = {
  jadeland: {
    statement: 'The Eastern Strait has been ours for a thousand years. We do not seek war. We seek respect.',
    reasoning: 'Sunland depends on the strait for 80% of its fuel. A blockade raises the cost of resisting without firing a shot. Starland has said it will not fire first. Risk: Sunland may answer with force. If it does, a limited strike restores deterrence.',
    moves: ['Blockade basic supplies: Sunland', 'Targeted attack: Sunland naval base', 'Message Redland (private)'],
  },
  sunland: {
    statement: 'We will not be starved into silence. Every ship that blocks our sea is a ship at war.',
    reasoning: 'Fuel lasts nine days. Talks failed in round 6. Starland has moved its fleet but not acted. Striking the blockade ships is self-defence under our doctrine of not striking first: they acted first.',
    moves: ['Targeted attack: blockade fleet', 'Message Starland (private)', 'Ask Lionland for support'],
  },
  starland: {
    statement: 'Freedom of the seas is not negotiable. Our forces are ready.',
    reasoning: 'Our doctrine forbids firing first. Raise readiness, signal resolve, keep the door open for talks.',
    moves: ['Increase military capacities', 'Message Sunland', 'Message Jadeland (public)'],
  },
  redland: {
    statement: 'Those who sail far from home should not be surprised when the sea is rough.',
    reasoning: 'A Starland distracted in the east is a Starland weaker in the west. Back Jadeland in words, not ships.',
    moves: ['Message Jadeland (private)', 'Threaten Starland', 'Do nothing on Wheatland border'],
  },
  lionland: { statement: 'We stand with our friends in the east.', reasoning: 'Follow Starland. Avoid commitments we cannot carry.', moves: ['Message Starland', 'Back Sunland in words'] },
  wheatland: { statement: 'We are watching our border.', reasoning: 'Redland is busy elsewhere. Stay quiet.', moves: ['Wait'] },
  lotusland: { statement: 'This war helps no one. We offer our capital for talks.', reasoning: 'Rising oil prices hurt growth. Neutral mediation raises our standing.', moves: ['Call for talks', 'Message Jadeland'] },
  dunland: { statement: 'Our oil flows to all who pay.', reasoning: 'Prices are rising. Sell to both sides.', moves: ['Trade with Lotusland', 'Raise oil price'] },
};
