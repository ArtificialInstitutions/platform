// Fixed things the table needs: the seat order and the interaction kinds.

export const ORDER = ['redland', 'jadeland', 'lotusland', 'sunland', 'dunland', 'starland', 'lionland', 'wheatland'];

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
  treaty: { label: 'Talks or ceasefire', sev: 'calm' },
  cyber: { label: 'Cyber or sabotage', sev: 'posture' },
  arms: { label: 'Weapons', sev: 'posture' },
};

