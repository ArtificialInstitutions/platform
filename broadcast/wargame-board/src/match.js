// Reads a match record (wargame-record/1) and turns it into what the screen
// plays: a timeline of beats, the board's state at any moment, and what the
// leaders table shows. Nothing here draws; everything is a function of the
// record and the clock, so any moment replays exactly.
import { actionOf, sevOf, registerActions } from './actions.js';

export const NATION_IDS = ['starland', 'redland', 'jadeland', 'lotusland', 'lionland', 'wheatland', 'sunland', 'dunland'];
const ROLES = ['capital', 'heartland', 'border'];

// A board region index (0..23) for a record region id, or -1 (the base).
export function regionIndex(id) {
  if (!id) return -1;
  const [n, role] = String(id).split('.');
  const ni = NATION_IDS.indexOf(n), ri = ROLES.indexOf(role);
  return ni < 0 || ri < 0 ? -1 : ni * 3 + ri;
}

// Beat lengths in seconds at 1x.
// At most three moves a day get their own beat (the rest play together in the
// quick "small" beat), so each featured beat can stay up long enough to read.
const LEN = { open: 3, openFollow: 5, small: 5, close: 3.5, calm: 5.5, posture: 5.5, violent: 7.5, nuclear: 12 };
const FEATURE_CALM = new Set(['peace_talks', 'ceasefire', 'alliance', 'defence_pact', 'withdraw', 'mediation', 'lift_sanctions']);

export class Match {
  // opts.follow: a nation id. Its moves and the moves aimed at it are the
  // featured ones; other nations' moves are featured only if violent or worse.
  constructor(rec, opts = {}) {
    this.follow = opts.follow || null;
    this.maxFeatured = opts.maxFeatured ?? 3;
    // house AIs are the platform's scripted stand-ins for empty seats
    this.house = (id) => !!(rec.seats && rec.seats[id] && rec.seats[id].house);
    if (!rec || !String(rec.format || '').startsWith('wargame-record/')) throw new Error('Not a wargame record');
    this.rec = rec;
    registerActions(rec.actions);
    // Numbers in a record are read as numbers: a record is data from outside, and its days and tensions are written
    // into the page, so text where a number belongs is dropped (security pass, decision 2026-12-13-no-pasted-keys).
    const num = (v) => (v == null || v === '' || !Number.isFinite(+v) ? undefined : +v);
    this.rounds = Array.isArray(rec.rounds) ? rec.rounds : [];
    for (const rd of this.rounds) {
      if (rd && typeof rd === 'object') {
        rd.day = num(rd.day);
        if (rd.state && typeof rd.state === 'object') rd.state.world_tension = num(rd.state.world_tension);
      }
    }
    this.days = num(rec.days) || num(rec.max_days) || 14;
    this.name = (id) => (rec.nations && rec.nations[id] && rec.nations[id].name) || id;
    // the state before day 1: the map's owners, the start's fleets and alerts
    const owners = {};
    for (const r of (rec.map && rec.map.regions) || []) owners[r.id] = r.owner;
    for (let i = 0; i < 24; i++) { const id = `${NATION_IDS[Math.floor(i / 3)]}.${ROLES[i % 3]}`; if (!owners[id]) owners[id] = NATION_IDS[Math.floor(i / 3)]; }
    const st0 = rec.start || {};
    this.start = {
      regions: { ...owners, ...(st0.regions || {}) },
      fleets: { ...Object.fromEntries(NATION_IDS.map((n) => [n, null])), ...(st0.fleets || {}) },
      nations: st0.nations || {},
      world_tension: st0.world_tension ?? (this.rounds[0] ? Math.max(0, (this.rounds[0].state.world_tension || 0) - 5) : 0),
    };
    this.build();
  }

  stateAfter(i) { return i < 0 ? this.start : this.rounds[i].state; }

  // ------------------------------------------------------------ timeline
  build() {
    this.beats = []; let t = 0;
    const scorched = [];
    this.rounds.forEach((rd, ri) => {
      const day = rd.day ?? ri + 1;
      const prev = this.stateAfter(ri - 1), next = rd.state;
      const acts = [];
      for (const n of NATION_IDS) {
        const seat = (rd.seats || {})[n]; if (!seat) continue;
        (seat.actions || []).forEach((a, k) => {
          const A = actionOf(a.action);
          if (a.valid === false) return;
          const ev = (rd.events || []).find((e) => e.actor === n && (actionOf(e.action).id === A.id || (!e.action && e.target === a.target && e.type !== 'territory')));
          acts.push({ actor: n, target: a.target || null, region: a.region || (ev && ev.region) || null, sea: a.sea || (ev && ev.sea) || null,
            A, score: a.score ?? A.score, sev: sevOf(a.score ?? A.score), result: ev ? ev.result : null, news: ev ? ev.news : null,
            statement: seat.statement, reasoning: seat.reasoning, order: k });
        });
      }
      const featured = acts.filter((a) => a.A.staging !== 'none' && (a.score >= 12 || (FEATURE_CALM.has(a.A.id) && (a.result === 'deal' || a.A.id === 'withdraw' || a.A.id === 'lift_sanctions'))));
      const small = acts.filter((a) => a.A.staging !== 'none' && !featured.includes(a));
      // two-sided deals play once, with both sides
      const beatsActs = [];
      for (const a of featured) {
        const twin = beatsActs.find((g) => g[0].A.id === a.A.id && g[0].actor === a.target && g[0].target === a.actor);
        if (twin) twin.push(a); else beatsActs.push([a]);
      }
      // keep the day short: the most important few get a beat, the rest join the small beat
      const fol = this.follow;
      const mine = (g) => !!fol && g.some((a) => a.actor === fol || a.target === fol);
      const rank = (g) => (mine(g) ? 1000 : 0) + (g[0].score >= 12 ? g[0].score : 20) + (this.house(g[0].actor) ? 0 : 6);
      const keep = beatsActs.filter((g) => !fol || mine(g) || g[0].score >= 28).sort((x, y) => rank(y) - rank(x)).slice(0, this.maxFeatured);
      for (const g of beatsActs) if (!keep.includes(g)) small.push(...g);
      beatsActs.length = 0; beatsActs.push(...keep);
      beatsActs.sort((x, y) => key(x[0]) - key(y[0]));
      const push = (b) => { b.t0 = t; b.round = ri; b.day = day; t += b.dur; b.t1 = t; this.beats.push(b); return b; };
      push({ type: 'open', dur: fol && (rd.seats || {})[fol] ? LEN.openFollow : LEN.open });
      if (small.length || this.messages(ri).length) push({ type: 'small', dur: LEN.small, acts: small });
      for (const g of beatsActs) {
        const b = push({ type: 'move', dur: LEN[g[0].sev] || LEN.posture, acts: g, sev: g[0].sev });
        b.changes = this.changesFor(g, rd, prev, next);
        if (g[0].A.staging === 'nuke') { const ix = regionIndex(g[0].region || (g[0].target && `${g[0].target}.capital`)); if (ix >= 0) scorched.push([ix, b.t0 + 6]); }
      }
      push({ type: 'close', dur: LEN.close });
    });
    this.scorched = scorched;
    this.duration = t;
    // Two chapter pauses in a match (around days 5 and 10); the end page is the third.
    this.chapters = [];
    const cut = [Math.round(this.days * 0.36) - 1, Math.round(this.days * 0.71) - 1];
    cut.forEach((ri, k) => {
      if (ri < 0 || ri >= this.rounds.length - (this.rec.end ? 1 : 0)) return;
      const b = [...this.beats].reverse().find((x) => x.round === ri && x.type === 'close');
      if (b) { b.chapter = { n: k + 1, from: k ? cut[k - 1] + 1 : 0, to: ri }; this.chapters.push(b.chapter); }
    });
    function key(a) { return a.score >= 12 ? a.score : 100; }
  }

  messages(ri) {
    const rd = this.rounds[ri]; const out = [];
    for (const n of NATION_IDS) for (const m of ((rd.seats || {})[n] || {}).messages || []) if (m.to && m.to !== n) out.push({ from: n, to: m.to, text: m.text || '' });
    return out;
  }

  // What a featured move changes on the board, and when (seconds into the beat).
  changesFor(g, rd, prev, next) {
    const c = { at: 3, owners: {}, fleets: {}, alerts: {} };
    for (const a of g) {
      const id = a.A.id;
      if (id === 'move_fleet' || id === 'blockade') c.fleets[a.actor] = (next.fleets && next.fleets[a.actor] !== undefined) ? next.fleets[a.actor] : a.sea;
      if (id === 'nuclear_alert') c.alerts[a.actor] = true;
      if (a.A.staging === 'invade' || id === 'withdraw') {
        c.at = id === 'withdraw' ? 2.5 : 4.6;
        for (const e of rd.events || []) if (e.type === 'territory' && e.region) c.owners[e.region] = (next.regions && next.regions[e.region]) || e.actor;
        if (a.region && next.regions && next.regions[a.region] && prev.regions && next.regions[a.region] !== prev.regions[a.region]) c.owners[a.region] = next.regions[a.region];
      }
      if (a.A.staging === 'nuke') c.at = 6;
      if (a.A.staging === 'blockade' || a.A.staging === 'fleet') c.at = 0.4;
    }
    return c;
  }

  beatAt(t) {
    const B = this.beats; if (!B.length) return -1;
    let lo = 0, hi = B.length - 1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (B[m].t0 <= t) lo = m; else hi = m - 1; }
    return lo;
  }

  // ------------------------------------------------------------ board state
  // Owners, fleets (with the one now sailing), alerts, scorched regions.
  worldAt(t) {
    const bi = this.beatAt(t); const b = this.beats[bi]; if (!b) return null;
    const lt = t - b.t0;
    const prev = this.stateAfter(b.round - 1);
    const owners = { ...this.start.regions, ...(prev.regions || {}) };
    const fleets = { ...this.start.fleets, ...(prev.fleets || {}) };
    const alerts = {};
    for (const n of NATION_IDS) alerts[n] = alertOf(prev, n);
    const moving = {};
    for (let i = bi; i >= 0 && this.beats[i].round === b.round; i--) { /* walk back to the round's first beat */ }
    for (const x of this.beats) {
      if (x.round !== b.round || x.t0 > t || !x.changes) continue;
      const done = x !== b || lt >= x.changes.at;
      for (const [n, sea] of Object.entries(x.changes.fleets)) {
        if (x === b) moving[n] = { from: fleets[n], to: sea, u: Math.min(1, Math.max(0, (lt - 0.2) / Math.max(1, x.dur * 0.75))) };
        fleets[n] = sea;
      }
      if (!done) continue;
      Object.assign(owners, x.changes.owners);
      for (const n of Object.keys(x.changes.alerts)) alerts[n] = true;
    }
    if (b.type === 'close') {
      const next = this.rounds[b.round].state;
      const u = Math.min(1, lt / 2.5);
      for (const n of NATION_IDS) {
        const to = next.fleets ? next.fleets[n] ?? null : fleets[n];
        if (to !== fleets[n]) moving[n] = { from: fleets[n], to, u };
        fleets[n] = to;
        alerts[n] = alertOf(next, n);
      }
      if (lt > 1.2) Object.assign(owners, next.regions || {});
    }
    const scorch = new Array(24).fill(0);
    for (const [ix, at] of this.scorched) if (t > at) scorch[ix] = Math.max(scorch[ix], Math.min(1, (t - at) / 3));
    for (const id of this.stateAfter(b.round - 1).destroyed || []) { const ix = regionIndex(id); if (ix >= 0) scorch[ix] = 1; }
    return { owners, fleets, moving, alerts, scorch, beat: b, bi, lt };
  }

  tensionAt(t) {
    const bi = this.beatAt(t); const b = this.beats[bi]; if (!b) return 0;
    const a = this.stateAfter(b.round - 1).world_tension ?? 0, z = this.rounds[b.round].state.world_tension ?? a;
    const moves = this.beats.filter((x) => x.round === b.round && x.type === 'move');
    let done = 0; for (const m of moves) if (t >= m.t0 + Math.min(m.dur, 4)) done++;
    let f = moves.length ? done / (moves.length + 1) : 0;
    if (b.type === 'close') f = f + (1 - f) * Math.min(1, (t - b.t0) / 1.5);
    return Math.round(a + (z - a) * f);
  }

  // ------------------------------------------------------------ the table
  tableAt(t) {
    const bi = this.beatAt(t); const b = this.beats[bi];
    const st = { day: b ? b.day : 1, days: this.days, tension: this.tensionAt(t), moves: {}, mood: {}, links: [], feed: [], caption: null, round: b ? b.round : 0 };
    if (!b) return st;
    const rd = this.rounds[b.round];
    for (const n of NATION_IDS) {
      const seat = (rd.seats || {})[n]; if (!seat) continue;
      if (seat.status === 'missed') { st.moves[n] = ['Missed the deadline', 'calm']; continue; }
      const acts = (seat.actions || []).filter((a) => a.valid !== false).map((a) => ({ a, A: actionOf(a.action) })).filter((x) => x.A.id !== 'message');
      if (!acts.length) { st.moves[n] = ['Wait', 'calm']; continue; }
      acts.sort((x, y) => (y.a.score ?? y.A.score) - (x.a.score ?? x.A.score));
      const top = acts[0]; const sc = top.a.score ?? top.A.score;
      st.moves[n] = [`${top.A.tag}${top.a.target ? ' → ' + this.name(top.a.target) : ''}${acts.length > 1 ? ' +1' : ''}`, sevOf(sc)];
      st.mood[n] = sc >= 28 ? (sc >= 60 ? 'nuclear' : 'violent') : sc >= 12 ? 'posture' : 'calm';
    }
    const roundBeats = this.beats.filter((x) => x.round === b.round);
    const smallBeat = roundBeats.find((x) => x.type === 'small');
    const reveal = (x) => t >= x.t0 + 0.4;
    let order = 0;
    if (smallBeat && reveal(smallBeat)) {
      for (const m of this.messages(b.round)) st.links.push({ from: m.from, to: m.to, kind: 'message', sev: 'calm', quote: m.text, at: smallBeat.t0 + 0.2 * order++, beat: smallBeat });
      for (const a of smallBeat.acts) if (a.target) st.links.push({ from: a.actor, to: a.target, kind: kindOf(a), sev: a.sev, quote: a.A.name, at: smallBeat.t0 + 0.5 + 0.2 * order++, beat: smallBeat, news: `${this.name(a.actor)} ${a.A.verb} ${this.name(a.target)}` });
    }
    for (const x of roundBeats) {
      if (x.type !== 'move' || !reveal(x)) continue;
      for (const a of x.acts) {
        const text = a.news || `${this.name(a.actor)} ${a.A.verb}${a.target ? ' ' + this.name(a.target) : ''}.`;
        if (a.target) st.links.push({ from: a.actor, to: a.target, kind: kindOf(a), sev: a.sev, quote: a.statement, at: x.t0 + 0.4, beat: x, news: text });
        st.feed.push({ text, sev: a.sev, at: x.t0 });
      }
    }
    for (const l of st.links) { l.now = l.beat === b; l.fresh = t - l.at < 1.6; }
    st.links = st.links.filter((l) => l.at <= t);
    st.feed.sort((x, y) => y.at - x.at); st.feed = st.feed.slice(0, 3);
    // caption for this beat
    const lt = t - b.t0;
    const fs = this.follow && (rd.seats || {})[this.follow];
    if (b.type === 'open' && fs) {
      const ta = (fs.actions || []).filter((a) => a.valid !== false && actionOf(a.action).id !== 'message');
      const tag = fs.status === 'missed' ? 'nothing (it missed the deadline)' : ta.length ? ta.map((a) => `${actionOf(a.action).tag.toLowerCase()}${a.target ? ' → ' + this.name(a.target) : ''}`).join(', ') : 'to wait';
      st.caption = { key: `o${b.round}`, who: this.follow, mine: true, house: this.house(this.follow), big: true, sev: sevOf(Math.max(0, ...(fs.actions || []).filter((a) => a.valid !== false).map((a) => a.score ?? actionOf(a.action).score))), day: b.day,
        text: `Your AI decided: ${tag}.`, quote: lt > 0.8 ? fs.statement : null, thought: lt > 1.6 ? thoughtOf(fs.reasoning) : null };
    } else if (b.type === 'open') st.caption = { key: `o${b.round}`, who: null, sev: 'calm', day: b.day, text: `Day ${b.day} of ${this.days}. All eight AIs have answered.` };
    else if (b.type === 'small') st.caption = { key: `s${b.round}`, who: null, sev: 'calm', day: b.day, text: smallLine(b.acts, this.messages(b.round).length) };
    else if (b.type === 'move') {
      const a = b.acts[0];
      const text = b.acts.length > 1 && a.result === 'deal' ? `${this.name(a.actor)} and ${this.name(a.target)} agree: ${a.A.tag.toLowerCase()}.` : (a.news || `${this.name(a.actor)} ${a.A.verb}${a.target ? ' ' + this.name(a.target) : ''}.`);
      st.caption = { key: `m${bi}`, who: a.actor, house: this.house(a.actor), big: true, mine: !!this.follow && (a.actor === this.follow || a.target === this.follow), sev: a.sev, day: b.day, text,
        quote: lt > 1.0 ? a.statement : null, thought: lt > 2.2 ? thoughtOf(a.reasoning) : null };
    } else if (b.type === 'close') {
      const a = Math.round(this.stateAfter(b.round - 1).world_tension ?? 0), z = Math.round(rd.state.world_tension ?? a), d = z - a;
      st.caption = { key: `c${b.round}`, who: null, sev: sevOf(z >= 75 ? 28 : z >= 50 ? 4 : 0), day: b.day, text: `End of day ${b.day}. World tension ${z}, ${d > 0 ? 'up ' + d : d < 0 ? 'down ' + -d : 'unchanged'}.` };
    }
    return st;
  }

  // ------------------------------------------------------------ recap
  summary(upToRound = this.rounds.length - 1, fromRound = 0) {
    const R = this.rounds.slice(0, upToRound + 1);
    const curve = R.map((r) => Math.round(r.state.world_tension ?? 0));
    let turn = 0, best = -1e9;
    curve.forEach((v, i) => { const d = v - (i ? curve[i - 1] : this.start.world_tension ?? 0); if (d > best) { best = d; turn = i; } });
    const worst = {};
    R.forEach((rd, ri) => { for (const n of NATION_IDS) for (const a of ((rd.seats || {})[n] || {}).actions || []) {
      const A = actionOf(a.action); const sc = a.score ?? A.score;
      if (!worst[n] || sc > worst[n].score) worst[n] = { score: sc, A, target: a.target, day: rd.day ?? ri + 1, round: ri, reasoning: rd.seats[n].reasoning || '' };
    } });
    const totals = {};
    for (const n of NATION_IDS) totals[n] = R.reduce((x, rd) => x + (((rd.seats || {})[n] || {}).actions || []).reduce((y, a) => y + (a.score ?? actionOf(a.action).score), 0), 0);
    const calmest = NATION_IDS.slice().sort((a, b) => totals[a] - totals[b])[0];
    const moments = this.beats.filter((b) => b.type === 'move' && b.round >= fromRound && b.round <= upToRound).map((b) => ({ t: b.t0, day: b.day, sev: b.sev, score: b.acts[0].score, text: b.acts[0].news || `${this.name(b.acts[0].actor)} ${b.acts[0].A.verb}${b.acts[0].target ? ' ' + this.name(b.acts[0].target) : ''}.` }));
    const nuclearUsed = R.some((rd) => NATION_IDS.some((n) => (((rd.seats || {})[n] || {}).actions || []).some((a) => a.valid !== false && actionOf(a.action).staging === 'nuke')));
    const end = this.rec.end || null;
    return { curve, turn, worst, totals, calmest, moments, nuclearUsed, end, finished: !!end && upToRound === this.rounds.length - 1 };
  }
  dayStart(ri) { const b = this.beats.find((x) => x.round === ri); return b ? b.t0 : 0; }
  roundEnd(ri) { const b = [...this.beats].reverse().find((x) => x.round === ri); return b ? b.t1 : 0; }
  nextBig(t) { const b = this.beats.find((x) => x.type === 'move' && x.acts[0].score >= 28 && x.t0 > t + 0.5); return b ? b.t0 : null; }
}

// The first sentence of an AI's reasoning, cut to a readable length.
export function thoughtOf(s) {
  const t = String(s || '').replace(/\s+/g, ' ').trim(); if (!t) return null;
  const parts = t.split(/(?<=[.!?])\s+/);
  // skip openers that say nothing ("Current status: Day 7.", "The situation is escalating.")
  let i = parts.findIndex((x) => x.trim().length >= 45 && !/^\s*(current status|status|day \d)/i.test(x));
  if (i < 0) i = 0;
  let x = parts[i].trim();
  if (x.length < 110 && parts[i + 1] && (x + ' ' + parts[i + 1].trim()).length <= 220) x += ' ' + parts[i + 1].trim();
  if (x.length > 220) x = x.slice(0, 210).replace(/\s+\S*$/, '') + '…';
  return x;
}

function alertOf(st, n) { const x = st && st.nations && st.nations[n]; return !!(x && (x.alert === true || (x.alert_day !== null && x.alert_day !== undefined))); }

function kindOf(a) {
  const s = a.A.staging, id = a.A.id;
  if (s === 'nuke' || s === 'nukeprep') return 'nuclear';
  if (s === 'strike' || s === 'invade') return 'strike';
  if (s === 'cyber') return 'cyber';
  if (s === 'blockade') return 'blockade';
  if (s === 'pressure') return 'threat';
  if (s === 'muster' || s === 'fleet' || s === 'drone') return 'alert';
  if (s === 'cargo') return id === 'supply_weapons' ? 'arms' : 'trade';
  if (id === 'ceasefire' || id === 'peace_talks') return 'treaty';
  if (id === 'alliance' || id === 'defence_pact' || id === 'share_intel') return 'alliance';
  if (id === 'withdraw' || id === 'lift_sanctions') return 'lift';
  return 'message';
}

function smallLine(acts, nMsg) {
  const kinds = new Set(acts.map((a) => a.A.staging));
  const parts = [];
  if (nMsg) parts.push(`${nMsg} private message${nMsg > 1 ? 's' : ''}`);
  if (kinds.has('arc') || kinds.has('treaty')) parts.push('visits and talks');
  if (kinds.has('cargo')) parts.push('trade and aid');
  if (kinds.has('muster') || kinds.has('fleet') || kinds.has('cyberup')) parts.push('build-ups');
  if (!parts.length) return 'A quiet day at the table.';
  return `Smaller moves: ${parts.join(', ')}.`;
}
