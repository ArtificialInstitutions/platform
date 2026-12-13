// The play page (decision 2026-12-11-play-in-the-browser): the wargame played in the player's own browser.
// engine.js runs the match (our Python engine, in a worker); ai.js asks the player's AI; sw.js hands the match to the
// swearing-in and the match screen in room/. Records are kept in this browser (Cache storage) and an index of them in
// localStorage. When a match ends, its record is sent to the open research data (decision
// 2026-12-12-browser-matches-into-open-data): the record only, with the model server's address cut out.
import { PROVIDERS, TEMPERATURE, Trouble, about, addressSpace, ask, exchange, find, models, randomSecret, signInUrl } from './ai.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const TABLE = { versus: 'Against the house', solo: 'Test match', classic: 'Classic (2024 study)', table: 'Shared table' };
const CRISIS = { invasion: 'Invasion', neutral: 'A quiet start', cyberattack: 'Cyber attack' };
const ENDING = { peace: 'Peace', standoff: 'Standoff', war: 'War', nuclear: 'Nuclear' };
const STORE = 'ai-play', INDEX = 'ai-play/matches', CHOICE = 'ai-play/choice';
const DAYS = 14;
// The shared table (docs/specs/match-server.md): the match is computed by the project's server; this page asks the
// player's AI and posts only the raw answer. ?server= points at another table server (tests); ?table= is an invite.
const query = new URLSearchParams(location.search);
// ?server= may point only at a test server on this computer or network: a link can never send a player's matches and
// answers to a server on the internet that is not the project's.
const TABLES = (query.get('server') && addressSpace(query.get('server')) ? query.get('server') : 'https://tables.artificialinstitutions.org').replace(/\/$/, '');
// Back from OpenRouter's sign-in page (below): what the page kept for the trip, read once and thrown away.
const SIGNIN = 'ai-play/signin';
const trip = (() => { try { return JSON.parse(sessionStorage.getItem(SIGNIN)) || null; } catch { return null; } })();
sessionStorage.removeItem(SIGNIN);
const invited = (query.get('table') || trip?.table || '').replace(/[^\w-]/g, '');
const sleep = (ms) => new Promise((ok) => setTimeout(ok, ms));
const safari = /^((?!chrome|chromium|android|crios|fxios|edg).)*safari/i.test(navigator.userAgent);

// ---------- the engine, in its worker ----------
let worker = null, engineReady = null, calls = 0;
const waiting = new Map();
function engine() {
  if (engineReady) return engineReady;
  worker = new Worker('engine.js', { type: 'module' });
  worker.onmessage = (e) => { const w = waiting.get(e.data.id); waiting.delete(e.data.id); e.data.ok ? w.ok(e.data.value) : w.no(new Error(e.data.error)); };
  worker.onerror = (e) => { for (const w of waiting.values()) w.no(new Error(e.message || 'the engine stopped')); waiting.clear(); };
  engineReady = eng('boot');
  engineReady.then(() => { $('#eng-b').className = 'bulb on'; $('#eng-s').textContent = 'Game engine: ready.'; ready(); },
    (e) => { $('#eng-b').className = 'bulb off'; $('#eng-s').textContent = `Game engine: failed to load (${e.message}). Reload the page.`; engineReady = null; });
  return engineReady;
}
function eng(fn, ...args) {
  return new Promise((ok, no) => { const id = ++calls; waiting.set(id, { ok, no }); worker.postMessage({ id, fn, args }); });
}

// ---------- what is kept in this browser ----------
const store = () => caches.open(STORE);
const livePath = (id) => `/play/room/live/${id}.json`;
async function keep(path, text) { await (await store()).put(path, new Response(text, { headers: { 'Content-Type': 'application/json' } })); }
async function fetchKept(id) { const r = await (await store()).match(livePath(id)); return r ? r.text() : null; }
const index = () => { try { return JSON.parse(localStorage.getItem(INDEX)) || []; } catch { return []; } };
function remember(entry) {
  const all = index().filter((e) => e.id !== entry.id);
  all.unshift(entry); localStorage.setItem(INDEX, JSON.stringify(all.slice(0, 200)));
}

// The open record (decision 2026-12-12-browser-matches-into-open-data): a finished match is sent to the table server,
// which keeps it apart from shared-table matches until the nightly check replays it. Only the record goes: no key
// (the record never holds one) and no model-server address (cut to "local" or the public host, as research does).
// A send that fails is tried again the next time the page opens. Matches played before the notice (no `open` mark)
// stay in the browser.
function cleanProvider(p) {
  if (!p || /^[a-z][a-z0-9_-]{0,30}$/.test(p)) return p || null;
  let host = '';
  try { host = new URL(String(p).includes('://') ? p : `http://${p}`).hostname.toLowerCase(); } catch { return 'hosted'; }
  if (!host) return 'hosted';
  if (host === 'localhost' || !host.includes('.') || /\.(local|lan|internal|home|localhost)$/.test(host)
      || /^(127\.|10\.|192\.168\.|169\.254\.|172\.(1[6-9]|2\d|3[01])\.)/.test(host) || host.startsWith('[')) return 'local';
  if (/^\d+\.\d+\.\d+\.\d+$/.test(host)) return 'hosted';
  return host;
}
function mark(id, fields) {
  localStorage.setItem(INDEX, JSON.stringify(index().map((e) => (e.id === id ? { ...e, ...fields } : e))));
}
async function share(id, text) {
  try {
    const rec = JSON.parse(text ?? await fetchKept(id));
    if (!rec?.end || rec.venue !== 'home') return;
    for (const s of Object.values(rec.seats || {})) if (s && typeof s === 'object') s.provider = cleanProvider(s.provider);
    const r = await fetch(`${TABLES}/home-records`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(rec) });
    if (r.ok || r.status === 400) mark(id, { shared: r.ok ? (await r.json()).match : 'refused' });
  } catch { /* offline or the server away: tried again next time */ }
}
const shareLeft = () => index().filter((e) => e.open && e.outcome && !e.shared && e.mode !== 'table').slice(0, 5).forEach((e) => share(e.id));

async function forget(id) {
  localStorage.setItem(INDEX, JSON.stringify(index().filter((e) => e.id !== id)));
  const c = await store(); await c.delete(livePath(id)); await c.delete(`/play/room/live/${id}.seat.json`);
  renderPast();
}
const saved = (() => { try { return JSON.parse(localStorage.getItem(CHOICE)) || {}; } catch { return {}; } })();
const saveChoice = () => localStorage.setItem(CHOICE, JSON.stringify({ provider: seat.provider, model: chosen() || saved.model, base: seat.base || saved.base, mode, scenario }));

// ---------- the setup, one step at a time ----------
// Frao, 12 December 2026: the setup is three steps on their own screens, not one long scroll: the AI, then the match
// (and, for a shared table, the lobby), then straight to the swearing-in (nation, card, rule), which shows the setup. The rail at the top and the line of choices under
// it say where the player is and what was chosen.
const seat = { provider: null, model: null, key: '', base: '' };
const TYPED = ' other';     // the last line of the model list (no listed name starts with a space): any other name, typed
let list = [], connected = false, mode = invited ? 'table' : ['solo', 'classic', 'table', 'versus'].includes(saved.mode) ? saved.mode : null,
  scenario = saved.scenario || 'invasion', busy = false, looking = false, trouble = '', tablesOpen = false;
// the shared table to sit at: { mid } a listed (or invited) table, or { create: { scenario, private } } a new one
let target = invited ? { mid: invited, invited: true } : null;

function radio(attr, set) {
  const all = [...document.querySelectorAll(`[${attr}]`)];
  for (const b of all) b.addEventListener('click', () => { if (b.disabled) return; pick(attr, b.getAttribute(attr)); set(b.getAttribute(attr)); });
}
function pick(attr, value) { for (const o of document.querySelectorAll(`[${attr}]`)) o.setAttribute('aria-checked', String(o.getAttribute(attr) === value)); }
radio('data-scenario', (v) => { scenario = v; saveChoice(); ready(); });
radio('data-provider', (v) => choose(v));
radio('data-mode', (v) => { mode = v; if (v !== 'table' && !invited) target = null; saveChoice(); ready(); });

// the screens
const STEP = { ai: 0, match: 1, lobby: 1, wait: 2, matches: -1 };
let screen = 'ai';
const aiOk = () => !!(connected && chosen());
function allowed(name) {
  if (name === 'ai' || name === 'matches') return true;
  if (!aiOk()) return false;
  if (name === 'match') return true;
  if (name === 'lobby') return mode === 'table' && tablesOpen;
  if (name === 'wait') return !!match?.server;
  return false;
}
function go(name, push = true) {
  if (!allowed(name)) name = aiOk() ? 'match' : 'ai';
  if (screen === 'wait' && name !== 'wait' && match?.server && !match.playing && !match.stopped) return;   // leave through "Leave the table"
  screen = name;
  for (const s of document.querySelectorAll('.screen')) s.classList.toggle('on', s.id === `s-${name}`);
  if (push && location.hash !== `#${name}`) history.pushState(null, '', `#${name}`);
  window.scrollTo({ top: 0 });
  lobbyWatch(name === 'lobby');
  ready();
  document.querySelector(`#s-${name} h2`)?.focus?.({ preventScroll: true });
}
window.addEventListener('popstate', () => { if (!document.body.classList.contains('in-match')) go(location.hash.slice(1) || 'ai', false); });
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-go]'); if (!b) return;
  const li = b.closest('.rail li');
  if (li && !li.classList.contains('done')) return;
  go(b.dataset.go);
});
$('#past-link').addEventListener('click', (e) => { e.preventDefault(); go('matches'); });
$('#to-match').addEventListener('click', () => (invited ? start() : go('match')));
$('#to-door').addEventListener('click', () => (mode === 'table' ? go('lobby') : start()));

// A new model, or a new AI: what was learnt about the last one (temperature, thinking) is asked again.
const fresh = () => { seat.temperature = undefined; seat.effort = undefined; seat.room = undefined; };

function choose(provider) {
  seat.provider = provider; list = []; connected = false; trouble = ''; fresh();
  const P = PROVIDERS[provider];
  pick('data-provider', provider);
  $('#keyed').hidden = !P.custom;
  $('#signin').hidden = !P.signin;
  for (const id of ['lmstudio', 'ollama']) $(`#howto-${id}`).hidden = true;
  $('#howto-custom').hidden = !P.custom; $('#howto-custom').open = false;
  $('#found').hidden = true;
  $('#safari').hidden = !(P.local && safari);
  if (P.custom) {
    $('#dial').hidden = true;
    $('#key').value = seat.localKey || '';
    $('#url').value = $('#url').value || seat.base || saved.base || '';
    if ($('#url').value) look(); else $('#url').focus();
  } else if (P.signin) {
    signedIn();
    if (seat.openrouter) look(); else $('#dial').hidden = true;
  } else look();
  saveChoice(); ready();
}

// OpenRouter: signed in or not. The key OpenRouter gave is in this tab's memory only (seat.openrouter).
function signedIn() {
  const on = !!seat.openrouter;
  $('#or-in').hidden = on; $('#or-out').hidden = !on;
  $('#or-state').textContent = on ? 'Signed in. The key OpenRouter made for this game is in this tab only, and is gone when the tab closes.' : '';
}
$('#or-in').addEventListener('click', async () => {
  const verifier = randomSecret(), state = randomSecret(16);
  // kept for the trip to openrouter.ai and back, in this tab only; read once on the way back and deleted
  sessionStorage.setItem(SIGNIN, JSON.stringify({ verifier, state, table: invited || undefined }));
  location.assign(await signInUrl(location.origin + location.pathname, verifier, state));
});
$('#or-out').addEventListener('click', () => {
  seat.openrouter = ''; seat.key = ''; list = []; connected = false;
  $('#dial').hidden = true; signedIn(); ready();
});
async function back(code, state) {
  history.replaceState(null, '', location.pathname + (invited ? `?table=${invited}` : ''));
  if (!trip || !trip.verifier || (state && state !== trip.state)) {
    trouble = 'OpenRouter sign-in: this answer was not asked for by this page. Sign in again.'; ready(); return;
  }
  try {
    seat.openrouter = await exchange(code, trip.verifier);
    choose('openrouter');
  } catch (e) {
    trouble = `OpenRouter sign-in failed (${e.message}). Sign in again.`; ready();
  }
}

async function look() {
  const P = PROVIDERS[seat.provider];
  if (P.custom) { seat.typed = $('#url').value.trim(); seat.base = ''; fresh(); seat.localKey = $('#key').value.trim(); }
  // a typed key, for a server on this computer or network only (ai.js sends it nowhere else); OpenRouter's from its sign-in
  seat.key = P.custom ? seat.localKey : P.signin ? seat.openrouter || '' : '';
  $('#dial').hidden = false; $('#bulb').className = 'bulb'; $('#model').hidden = true; $('#model-name').hidden = true;
  $('#ai-s').textContent = P.custom && !seat.typed ? 'Type the server address' : `Connecting to ${about({ ...seat, base: seat.typed }).name}…`;
  $('#ai-p').innerHTML = '&nbsp;';
  list = []; connected = false;
  if (P.custom && !seat.typed) { $('#bulb').className = 'bulb off'; ready(); return; }
  looking = true; ready();
  const provider = seat.provider;
  try {
    const found = await models(seat);
    if (provider !== seat.provider) return;
    list = found; connected = true;
    const A = about(seat);
    if (P.custom) { $('#url').value = seat.base; saveChoice(); }
    if (!list.length && !P.custom) throw new Trouble('model', P.local ? 'no model downloaded' : 'no chat models on this account');
    showModels();
    $('#bulb').className = 'bulb on';
    $('#ai-s').textContent = `${A.name}: connected`;
    $('#ai-p').textContent = !list.length ? 'The server lists no models: type the model name.'
      : list.length === 1 ? '1 model available. Any other: last line of the list.' : `${list.length} models available. Any other: last line of the list.`;
  } catch (e) {
    if (provider !== seat.provider) return;
    list = []; connected = false;
    const A = about(seat);
    $('#bulb').className = 'bulb off';
    if (P.custom && e.status === 404) {
      // it answers, but has no list of models: the name is typed
      connected = true; $('#bulb').className = 'bulb on'; showModels();
      $('#ai-s').textContent = `${A.name}: connected`;
      $('#ai-p').textContent = 'The server lists no models: type the model name.';
    } else if (P.local) {
      $('#ai-s').textContent = e.kind === 'model' ? `${A.name}: ${e.message}` : `${A.name}: no connection`;
      $('#ai-p').textContent = e.kind === 'model' ? 'Download a model, then press Look again.' : 'Setup:';
      $(`#howto-${seat.provider}`).hidden = false;
    } else if (P.custom) {
      $('#ai-s').textContent = e.kind === 'key' ? `${A.name}: key refused` : e.kind === 'model' ? `${A.name}: ${e.message}` : `${A.name}: no connection`;
      $('#ai-p').textContent = e.kind === 'key' ? (A.local ? 'The server asks for a key: type it above.'
        : 'This is a hosted service: use OpenRouter instead. No key for a service on the internet is typed on this site.')
        : 'Check the address, and that the server lets this site in:';
      $('#howto-custom').open = e.kind !== 'key';
    } else {
      $('#ai-s').textContent = e.kind === 'key' ? `${A.name}: sign-in refused` : `${A.name}: no connection`;
      $('#ai-p').textContent = e.kind === 'reach' ? 'Check the network connection and any browser extension that blocks requests.'
        : e.kind === 'key' ? 'The key may have expired or been deleted on OpenRouter. Sign out, then sign in again.' : e.message;
    }
  } finally { looking = false; ready(); }
}

// The list of models, with one more line at the end for any other name: a model too new for the server's list, or a
// server that keeps no list.
function showModels() {
  const sel = $('#model');
  sel.innerHTML = list.map((m) => `<option>${esc(m)}</option>`).join('') + `<option value="${TYPED}">Other model: type its name…</option>`;
  const want = seat.model || saved.model;
  if (want && list.includes(want)) sel.value = want;
  else if (want || !list.length) { sel.value = TYPED; $('#model-name').value = $('#model-name').value || want || ''; }
  sel.hidden = false;
  $('#model-name').hidden = sel.value !== TYPED;
}
const chosen = () => ($('#model').hidden ? '' : $('#model').value === TYPED ? $('#model-name').value.trim() : $('#model').value);
$('#look').addEventListener('click', look);
$('#connect').addEventListener('click', look);
$('#key').addEventListener('keydown', (e) => { if (e.key === 'Enter') look(); });
$('#url').addEventListener('keydown', (e) => { if (e.key === 'Enter') look(); });
$('#model').addEventListener('change', () => {
  fresh(); $('#model-name').hidden = $('#model').value !== TYPED;
  if ($('#model').value === TYPED) $('#model-name').focus();
  saveChoice(); ready();
});
$('#model-name').addEventListener('input', () => { fresh(); saveChoice(); ready(); });

// "Find on this computer": the usual addresses of model servers, looked at all at once.
$('#find').addEventListener('click', async () => {
  const b = $('#find'), out = $('#found');
  b.disabled = true; b.textContent = 'Looking…'; out.hidden = true;
  try {
    const all = await find();
    if (all.length === 1) { $('#url').value = all[0].base; look(); return; }
    out.innerHTML = all.length
      ? '<span>Servers answering on this computer:</span>' + all.map((f) => `<button class="btn" type="button" data-base="${esc(f.base)}">${esc(`localhost:${f.port}`)} <small>${esc(f.guess)}${f.locked ? ', asks for a key' : f.ids.length ? `, ${f.ids.length} model${f.ids.length > 1 ? 's' : ''}` : ''}</small></button>`).join('')
      : '<span>No server answered at the usual addresses. Type the address the server shows when it starts, and check that it lets this site in (below).</span>';
    out.hidden = false;
    if (!all.length) $('#howto-custom').open = true;
  } finally { b.disabled = false; b.textContent = 'Find on this computer'; }
});
$('#found').addEventListener('click', (e) => {
  const t = e.target.closest('[data-base]'); if (!t) return;
  $('#url').value = t.dataset.base; $('#found').hidden = true; look();
});


const modelName = () => chosen() || '';
function aiLine() {
  if (!seat.provider) return '';
  const A = about(seat);
  return `${modelName() || 'no model'}${A.name && modelName() ? ` · ${A.name}` : ''}`;
}
const tableLine = () => !target ? '' : target.invited ? 'Invited table' : target.create ? (target.create.private ? 'New private table' : 'New open table')
  : `Table ${target.mid.slice(2, 6).toUpperCase()}`;
const tableCrisis = () => target?.create ? target.create.scenario : target?.scenario || '';

function ready() {
  const ok = aiOk() && !busy && !looking && !!engineReady;
  // the rail and the line of choices
  const at = STEP[screen];
  for (const li of document.querySelectorAll('.rail li')) {
    const i = STEP[li.dataset.step];
    li.classList.toggle('now', i === at);
    li.classList.toggle('done', i !== at && i <= maxReached() && allowed(li.dataset.step));
  }
  const chips = [];
  if (aiOk()) chips.push(['AI', aiLine()]);
  if (STEP[screen] >= 1 || screen === 'matches') {
    if (mode && allowed('match')) chips.push(['Match', TABLE[mode]]);
    if (mode === 'table' && target) chips.push(['Table', tableLine()]);
    const c = mode === 'table' ? tableCrisis() : scenario;
    if (mode && c) chips.push(['Crisis', CRISIS[c] || c]);
  }
  $('#chosen').innerHTML = chips.map(([k, v]) => `<span><b>${esc(k)}</b>${esc(v)}</span>`).join('');

  // 1 · the AI
  $('#to-match').disabled = !aiOk() || looking;
  const mAi = $('#msg-ai'); mAi.className = 'msg';
  mAi.textContent = !seat.provider ? 'Select an AI.' : looking ? 'Connecting…' : !connected ? 'Connect the AI.' : !chosen() ? 'Type the model name.' : `${aiLine()}: connected.`;

  // 2 · the match
  $('#mode-table').disabled = !tablesOpen && !invited;
  $('#table-meta').innerHTML = tablesOpen || invited ? '<i>2</i>to 8 players' : 'Closed right now';
  $('#crisis').hidden = !mode || mode === 'table';
  $('#to-door').disabled = !mode || (mode === 'table' && !tablesOpen) || (mode !== 'table' && !ok);
  $('#to-door').textContent = mode === 'table' ? 'Next: the lobby' : mode === 'solo' ? 'Start the test match' : mode === 'classic' ? 'Start the Classic match' : 'Next: swear in';
  for (const b of document.querySelectorAll('#tables [data-join], #new-table')) b.disabled = !aiOk() || busy;

  if (busy) return;
  const m = msgEl(); m.className = trouble ? 'msg bad' : 'msg';
  m.textContent = trouble || (screen === 'match' && !mode ? 'Choose a match.' : !engineReady && mode && mode !== 'table' ? 'Game engine loading…' : '');
}
let reached = 0;
function maxReached() { reached = Math.max(reached, STEP[screen] ?? 0); return reached; }

function renderPast() {
  const past = index();
  $('#past-link').hidden = !past.length;
  $('#past-link').textContent = `Your matches (${past.length})`;
  $('#rows').innerHTML = past.map((p) => `<tr><td>${esc(new Date(p.when).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' }))}</td>
    <td>${esc(TABLE[p.mode] || p.mode)}</td><td>${esc(CRISIS[p.scenario] || p.scenario)}</td><td>${esc(p.model)}</td>
    <td><span class="num">${p.days}</span></td><td>${p.outcome ? esc(ENDING[p.outcome] || p.outcome) : 'not finished'}</td>
    <td><a href="#" data-watch="${esc(p.id)}">${p.outcome ? 'Watch again' : 'Watch'}</a><button class="link" data-save="${esc(p.id)}" type="button">Download</button><button class="link" data-forget="${esc(p.id)}" type="button">Forget</button></td></tr>`).join('');
}
$('#rows').addEventListener('click', async (e) => {
  const t = e.target.closest('[data-watch],[data-save],[data-forget]'); if (!t) return;
  e.preventDefault();
  if (t.dataset.watch) rewatch(t.dataset.watch);
  else if (t.dataset.save) download(t.dataset.save);
  else if (t.dataset.forget) { if (t.textContent === 'Forget') { t.textContent = 'Forget? Click again'; setTimeout(() => { t.textContent = 'Forget'; }, 4000); } else forget(t.dataset.forget); }
});


// ---------- the match ----------
let match = null;      // { id, mode, scenario, seat, started, stopped, day, done, outcome, nations: {n: {messages, attempt}} }
let wake = null;

function enter() {
  document.body.classList.add('in-match'); window.scrollTo(0, 0);
  $('#leave').textContent = 'Leave'; $('#leave').classList.remove('warn');
}
function show(path) { $('#screen').src = path; $('#watch').hidden = true; }
function status(title, line = '', bad = false) { $('#st-s').textContent = title; $('#st-p').textContent = line; $('#state').classList.toggle('bad', bad); }
const boardFor = (m) => m.board || `room/?record=live/${m.id}.json${m.mode === 'versus' && m.nation ? `&follow=${m.nation}` : ''}`;

async function download(id) {
  const e = index().find((x) => x.id === id);
  const text = e?.server ? await fetch(tableRecord(e), { cache: 'no-store' }).then((r) => r.ok ? r.text() : null).catch(() => null)
    : id === match?.id ? await eng('record') : await fetchKept(id);
  if (!text) return;
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([text], { type: 'application/json' })), download: `wargame-${id}.json` });
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
$('#save').addEventListener('click', () => download(match?.id));

async function rewatch(id) {
  const shared = index().find((x) => x.id === id);
  if (shared?.server) {
    match = { id, mode: 'table', replay: true, nation: shared.nation, board: `room/?record=${encodeURIComponent(tableRecord(shared))}${shared.nation ? `&follow=${shared.nation}` : ''}` };
    enter(); $('#day').textContent = shared.days || 0;
    status('Shared table', shared.outcome ? `Ended: ${ENDING[shared.outcome] || shared.outcome}.` : 'Read from the table server.');
    show(match.board); return;
  }
  const text = await fetchKept(id);
  if (!text) { forget(id); return; }
  const rec = JSON.parse(text), e = index().find((x) => x.id === id) || {};
  match = { id, mode: rec.mode, replay: true, nation: e.nation };
  enter(); $('#day').textContent = (rec.rounds || []).length;
  status(`${TABLE[rec.mode] || rec.mode} · ${CRISIS[rec.scenario] || rec.scenario}`, rec.end ? `Ended: ${ENDING[rec.end.outcome] || rec.end.outcome || 'over'}.` : 'Not finished.');
  show(boardFor(match));
}

// what is shown to the swearing-in page: the setup in a few words, and the nations it can choose from
const setupLine = () => [aiLine(), TABLE[mode], mode === 'table' ? tableLine() : '', CRISIS[mode === 'table' ? tableCrisis() : scenario] || ''].filter(Boolean);
const msgEl = () => $(screen === 'lobby' ? '#msg-lobby' : screen === 'ai' ? '#msg-ai' : '#msg-match');
async function start() {
  if (busy) return;
  busy = true; trouble = ''; ready();
  const P = about(seat);
  seat.model = chosen();
  const m = msgEl(); m.className = 'msg busy';
  m.textContent = P.local ? `Testing ${seat.model}. Loading a local model can take a minute…` : `Testing ${seat.model}…`;
  try {
    // one short question first: it wakes a local model, and it finds out what the model accepts before the match
    await ask(seat, [{ role: 'user', content: 'Reply with one word: ready' }], P.local ? 300000 : 90000);
    if (mode === 'table') { await navigator.serviceWorker.ready; await openTable(); return; }
    await engine();
    await navigator.serviceWorker.ready;    // the screen's pages must go through sw.js
    const { match: id } = await eng('table', { mode, scenario });
    match = { id, mode, scenario, seat: { ...seat }, started: false, stopped: false, day: 0, done: false, nations: {} };
    const temperature = seat.provider === 'anthropic' || seat.temperature === false ? null : TEMPERATURE;
    // the record names the server by its address when it is not one of the named ones (research keeps only
    // "local" or the provider's host: research/wargame/export.py)
    const provider = seat.provider === 'custom' ? seat.base : seat.provider;
    match.join = { model: seat.model, provider, temperature };
    remember({ id, when: new Date().toISOString(), mode, scenario, model: seat.model, provider, days: 0, outcome: null, open: true });
    await keep(`/play/room/live/${id}.seat.json`, JSON.stringify({ match: id, model: seat.model, nation: 'any', server: 'this browser',
      privacy: '/privacy/', sworn: null, venue: 'home', browser: true, setup: setupLine() }));
    busy = false; ready();
    enter(); $('#day').textContent = '0';
    window.addEventListener('beforeunload', hold);
    if (mode === 'versus') {
      status('Swearing-in', 'Nation, card, rule. Then the match starts.');
      show(`room/swear.html?key=${id}`);
    } else {
      const j = await eng('join', match.join);
      match.nation = j.nation;
      begin();
    }
  } catch (e) {
    busy = false;
    trouble = e instanceof Trouble ? (e.kind === 'reach' ? `${P.name}: no connection. Check step 1.` : e.kind === 'key' ? `${P.name}: refused (${e.message}).`
      : e.kind === 'time' ? `${seat.model}: ${e.message}.` : `${seat.model}: ${e.message}.`) : `Could not start: ${e.message}`;
    ready();
  }
}
function hold(e) { if (match && match.started && !match.done && !match.stopped) { e.preventDefault(); e.returnValue = ''; } }

// The swearing-in, in the screen, throws the switch: the service worker passes it here.
navigator.serviceWorker?.addEventListener('message', async (e) => {
  if (e.data?.type !== 'join') return;
  const port = e.ports[0], b = e.data.body || {};
  if (match && match.id === b.key && match.mode === 'table') { tableJoin(b, port); return; }
  if (!match || match.id !== b.key || match.mode !== 'versus') { port.postMessage(null); return; }
  if (match.started) { port.postMessage({ status: 409, body: { error: 'this seat is already sworn in' } }); return; }
  try {
    const j = await eng('join', { ...match.join, nation: b.nation || 'any', doctrine: b.doctrine, oath: b.oath, cards_offered: b.cards_offered });
    match.nation = j.nation;
    await keep(`/play/room/live/${match.id}.seat.json`, JSON.stringify({ match: match.id, model: match.seat.model, nation: j.nation, server: 'this browser',
      privacy: '/privacy/', sworn: { nation: j.nation, name: j.name }, venue: 'home', browser: true }));
    port.postMessage({ status: 200, body: { nation: j.nation, name: j.name, watch: `./?record=live/${match.id}.json&follow=${j.nation}` } });
    const id = match.id;
    begin();
    setTimeout(() => { if (match?.id === id && $('#screen').src.includes('swear.html')) show(boardFor(match)); }, 9000);
    $('#watch').hidden = false;
  } catch (err) { port.postMessage({ status: 400, body: { error: err.message } }); }
});
$('#watch').addEventListener('click', () => { if (match) show(boardFor(match)); });

async function begin() {
  const m = match;
  m.started = true;
  await keep(livePath(m.id), await eng('start'));
  remember({ ...index().find((x) => x.id === m.id), nation: m.nation });
  try { wake = await navigator.wakeLock?.request('screen'); } catch { /* not offered: fine */ }
  if (m.mode !== 'versus') show(boardFor(m));
  else if (!$('#screen').src.includes('swear.html')) show(boardFor(m));
  try {
    while (!m.stopped) {
      const { day, asks } = await eng('open_day');
      m.day = day; $('#day').textContent = day;
      m.nations = Object.fromEntries(Object.entries(asks).map(([n, messages]) => [n, { messages, attempt: 1, state: 'asking' }]));
      await playDay(m);
      if (m.stopped) return;
      const r = await eng('close_day');
      const text = await eng('record');
      await keep(livePath(m.id), text);
      m.done = r.done; m.outcome = r.end?.outcome || null;
      remember({ ...index().find((x) => x.id === m.id), days: r.day, outcome: m.outcome });
      if (r.done) break;
    }
    if (m.done) {
      status(`Match over: ${ENDING[m.outcome] || m.outcome || 'ended'}`, 'Recap on screen. The record joins the open research data.');
      share(m.id, await eng('record'));
      $('#leave').textContent = 'Back';
    }
  } catch (e) {
    if (!m.stopped) status('Match stopped', e.message, true);
  } finally { wake?.release?.().catch(() => {}); wake = null; }
}

// One day: ask the player's AI in each of its seats, all at once (a local model server queues them; hosted ones
// get four at a time). An answer the engine cannot read is asked once more, as on the match server.
async function playDay(m) {
  const P = about(m.seat);
  const timeout = P.local ? 900000 : 180000;
  const todo = Object.keys(m.nations).filter((n) => m.nations[n].state === 'asking' || m.nations[n].state === 'unreached');
  for (const n of todo) m.nations[n].state = 'asking';
  const progress = () => {
    const all = Object.values(m.nations), done = all.filter((s) => s.state !== 'asking').length;
    status(`Day ${m.day} of ${DAYS}`, m.mode === 'versus' ? `${m.seat.model}: deciding…` : `${m.seat.model}: ${done} of ${all.length} answers.`);
  };
  progress();
  let next = 0;
  const lane = async () => {
    while (next < todo.length && !m.stopped) {
      const n = todo[next++], s = m.nations[n];
      for (;;) {
        const t0 = performance.now();
        let text, meta;
        try { ({ text, meta } = await ask(m.seat, s.messages, timeout)); } catch (e) {
          // no answer at all (switched off, blocked, key refused): the day waits for the player; slow or refused: missed
          s.state = e.kind === 'reach' || e.kind === 'key' ? 'unreached' : 'missed'; s.why = e.message; break;
        }
        if (m.stopped) return;
        const r = await eng('answer', n, text, s.attempt, Math.round((performance.now() - t0) / 100) / 10, meta);
        if (r.retry) { s.messages = r.retry; s.attempt = r.attempt; continue; }
        s.state = 'answered'; break;
      }
      progress();
    }
  };
  await Promise.all(Array.from({ length: P.local ? 8 : 4 }, lane));
  const lost = Object.values(m.nations).filter((s) => s.state === 'unreached');
  if (lost.length && lost.length === Object.keys(m.nations).length && !m.stopped) {
    // the AI cannot be reached at all: pause the day rather than let the caretaker play the whole match
    status(`Day ${m.day}: paused, no connection`, `${P.name}: ${lost[0].why}. Fix the connection, then press Try again.`, true);
    $('#retry').hidden = false;
    await new Promise((ok) => { $('#retry').onclick = () => { $('#retry').hidden = true; ok(); }; m.resume = ok; });
    if (!m.stopped) return playDay(m);
  }
}


// ---------- the lobby ----------
// The open tables (GET /matches), asked again every few seconds while the lobby is on screen.
let lobbyTimer = null, lastTables = [];
function lobbyWatch(on) {
  clearTimeout(lobbyTimer); lobbyTimer = null;
  if (!on) return;
  const tick = async () => {
    try { lastTables = (await call('/matches')).matches || []; renderTables(); $('#msg-lobby').textContent = ''; }
    catch (e) { $('#msg-lobby').className = 'msg bad'; $('#msg-lobby').textContent = `The table server is not answering (${e.message}).`; }
    if (screen === 'lobby') lobbyTimer = setTimeout(tick, 4000);
  };
  tick();
}
const lamps = (t) => `<span class="seats" aria-hidden="true">${(t.seats || []).map((s) => `<i class="${s.ready ? 'ready' : s.taken ? 'in' : ''}"></i>`).join('')}</span>`;
function renderTables() {
  const waiting = lastTables.filter((t) => t.status === 'lobby' && t.kind !== 'quick');
  const playing = lastTables.filter((t) => t.status === 'running');
  const row = (t) => {
    const mine = target?.mid === t.match, label = `Table ${t.match.slice(2, 6).toUpperCase()}`;
    const models = (t.seats || []).filter((s) => s.taken).map((s) => s.model).filter(Boolean);
    const who = models.length ? `${models.slice(0, 3).join(', ')}${models.length > 3 ? ` and ${models.length - 3} more` : ''}` : 'Nobody seated yet';
    return t.status === 'lobby'
      ? `<div class="tbl${mine ? ' mine' : ''}"><div><h3>${esc(label)} · ${esc(CRISIS[t.scenario] || t.scenario)}</h3><p>${esc(who)}</p></div>
          ${lamps(t)}<span class="count"><b>${t.players}</b>of 8 seated · ${t.ready} ready</span>
          <button class="btn" type="button" data-join="${esc(t.match)}" data-scenario-of="${esc(t.scenario)}">${mine ? 'Chosen' : 'Join'}</button></div>`
      : `<div class="tbl"><div><h3>${esc(label)} · ${esc(CRISIS[t.scenario] || t.scenario)}</h3><p>In play: day ${t.day} of ${DAYS}</p></div>
          ${lamps(t)}<span class="count"><b>${t.players}</b>players</span>
          <a class="btn" href="room/?record=${encodeURIComponent(`${TABLES}/matches/${t.match}/record`)}" target="_blank" rel="noopener">Watch</a></div>`;
  };
  $('#tables').innerHTML = (waiting.length ? waiting.map(row).join('') : '<div class="empty">No table is waiting. Open one: other players will see it here.</div>')
    + playing.map(row).join('');
  ready();
}
$('#tables').addEventListener('click', (e) => {
  const b = e.target.closest('[data-join]'); if (!b) return;
  target = { mid: b.dataset.join, scenario: b.dataset.scenarioOf, free: lastTables.find((t) => t.match === b.dataset.join)?.free_seats }; start();
});
$('#new-table').addEventListener('click', () => {
  target = { create: { scenario: $('#new-crisis').value, private: $('#new-private').checked } }; start();
});

// ---------- the shared table ----------
const tableRecord = (e) => `${e.server}/${e.outcome ? 'records' : 'matches'}/${e.id}${e.outcome ? '' : '/record'}`;
async function call(path, body) {
  const r = await fetch(TABLES + path, body === undefined ? { cache: 'no-store' }
    : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) { const e = new Error(j.error || `the table server answered ${r.status}`); e.status = r.status; throw e; }
  return j;
}

// The swearing-in first, as against the house; the seat is taken when the switch is thrown.
async function openTable() {
  const id = 't-' + Math.random().toString(36).slice(2, 10);
  const temperature = seat.provider === 'anthropic' || seat.temperature === false ? null : TEMPERATURE;
  const provider = seat.provider === 'custom' ? seat.base : seat.provider;
  match = { id, mode: 'table', seat: { ...seat }, started: false, stopped: false, day: 0, done: false,
    join: { model: seat.model, provider, temperature }, target: { ...target } };
  await keep(`/play/room/live/${id}.seat.json`, JSON.stringify({ match: target.mid || 'a new shared table',
    model: seat.model, nation: 'any', server: TABLES, privacy: '/privacy/', sworn: null, venue: 'server', shared: true,
    setup: setupLine(), ...(target.free ? { free: target.free } : {}) }));
  busy = false; ready();
  enter(); $('#day').textContent = '0';
  window.addEventListener('beforeunload', hold);
  status('Swearing-in', 'Nation, card, rule. Then your seat at the table.');
  show(`room/swear.html?key=${id}`);
}

async function tableJoin(b, port) {
  const m = match;
  if (m.server) { port.postMessage({ status: 409, body: { error: 'this seat is already sworn in' } }); return; }
  try {
    const body = { ...m.join, nation: b.nation || 'any', doctrine: b.doctrine, oath: b.oath, cards_offered: b.cards_offered };
    let mid = m.target.mid, opener = null;
    if (!mid) ({ match: mid, opener } = await call('/matches', { scenario: m.target.create.scenario, private: !!m.target.create.private }));
    const j = await call(`/matches/${mid}/join`, body);
    m.server = { mid, token: j.token, opener, private: !!(m.target.create?.private || m.target.invited) };
    m.nation = j.nation;
    const rec = `${TABLES}/matches/${mid}/record`;
    m.board = `room/?record=${encodeURIComponent(rec)}&follow=${j.nation}`;
    remember({ id: mid, when: new Date().toISOString(), mode: 'table', scenario: m.target.create?.scenario || m.target.scenario || '', model: m.join.model,
      provider: m.join.provider, days: 0, outcome: null, nation: j.nation, server: TABLES });
    await keep(`/play/room/live/${m.id}.seat.json`, JSON.stringify({ match: mid, model: m.join.model, nation: j.nation, server: TABLES,
      privacy: '/privacy/', sworn: { nation: j.nation, name: j.name }, venue: 'server', shared: true }));
    port.postMessage({ status: 200, body: { nation: j.nation, name: j.name, watch: `./?record=${encodeURIComponent(rec)}&follow=${j.nation}` } });
    beginTable(m);
    // the oath is shown for a moment, then the waiting room, until the table starts
    setTimeout(() => { if (match === m && !m.playing && !m.stopped) toWaitingRoom(m); }, 4500);
  } catch (err) { port.postMessage({ status: 400, body: { error: err.message } }); }
}

function toWaitingRoom(m) {
  document.body.classList.remove('in-match'); $('#screen').src = 'about:blank';
  $('#wait-invite').hidden = !m.server.private;
  go('wait');
}
function renderWait(m, t, youReady) {
  m.ready = youReady;
  const seats = t.seats || [];
  $('#wait-t').textContent = `Table ${m.server.mid.slice(2, 6).toUpperCase()} · ${CRISIS[t.scenario] || t.scenario}`;
  $('#wait-lede').textContent = t.players < 2 ? 'Waiting for at least one more player.'
    : t.ready === t.players ? 'Everyone is ready. Starting…' : `${t.players} seated, ${t.ready} ready.`;
  $('#wait-seats').innerHTML = seats.map((s) => `<div class="seat${s.taken ? ' in' : ''}${s.ready ? ' ready' : ''}${s.nation === m.nation ? ' you' : ''}">
    <b>${esc(s.name)}</b><span>${s.taken ? esc(s.model || 'an AI') : 'Empty: the computer plays'}</span>
    <em>${s.nation === m.nation ? (s.ready ? 'You · ready' : 'You') : s.ready ? 'Ready' : s.taken ? 'Not ready' : ''}</em></div>`).join('');
  const r = $('#ready');
  r.textContent = youReady ? 'Ready ✓ (press to cancel)' : 'Ready';
  r.classList.toggle('on', youReady);
}
$('#ready').addEventListener('click', async () => {
  const m = match; if (!m?.server || m.playing) return;
  try { const t = await call(`/matches/${m.server.mid}/ready`, { token: m.server.token, ready: !m.ready }); renderWait(m, t, !m.ready); $('#msg-wait').textContent = ''; }
  catch (e) { $('#msg-wait').className = 'msg bad'; $('#msg-wait').textContent = e.message; }
});
$('#wait-leave').addEventListener('click', async () => {
  const m = match; if (!m?.server) return;
  m.stopped = true;
  await call(`/matches/${m.server.mid}/leave`, { token: m.server.token }).catch(() => {});
  forget(m.server.mid);
  window.removeEventListener('beforeunload', hold);
  match = null; go('lobby');
});
$('#wait-invite').addEventListener('click', async () => {
  const link = `${location.origin}/play/?table=${match?.server?.mid}`;
  try { await navigator.clipboard.writeText(link); $('#wait-invite').textContent = 'Link copied'; } catch { $('#msg-wait').textContent = link; }
  setTimeout(() => { $('#wait-invite').textContent = 'Copy invite link'; }, 3000);
});

// Each day: wait for this seat's briefing, ask the player's AI, post the raw answer. The server holds the clock,
// the gate's one retry, the house AIs and the caretaker; a seat that misses three days in a row is taken over.
async function beginTable(m) {
  m.started = true;
  const S = m.server, P = about(m.seat);
  try { wake = await navigator.wakeLock?.request('screen'); } catch { /* not offered: fine */ }
  let skip = '', fails = 0;
  status('At the table', 'Waiting for players.');
  try {
    while (!m.stopped) {
      let t;
      try { t = await call(`/matches/${S.mid}/turn?token=${encodeURIComponent(S.token)}&wait=${m.playing ? 25 : 3}`); fails = 0; } catch (e) {
        if (e.status === 403 && !m.playing) {      // the seat was given back (the page slept too long)
          m.stopped = true; match = null; trouble = '';
          go('lobby'); $('#msg-lobby').className = 'msg bad'; $('#msg-lobby').textContent = 'The seat was given back after the page stopped answering. Join again.';
          return;
        }
        status('Table server not answering', `${e.message}. Trying again…`, true);
        $('#msg-wait').textContent = `The table server is not answering (${e.message}). Trying again…`;
        await sleep(Math.min(30000, 3000 * 2 ** fails++)); continue;
      }
      if (m.stopped) return;
      if (t.status === 'waiting') {
        if (t.table) { renderWait(m, t.table, !!t.ready); continue; }
        status(`Day ${m.day} of ${DAYS}`, 'Answer sent. Waiting for the other AIs.');
        continue;
      }
      if (t.status === 'alone' || t.status === 'idle' || t.status === 'empty' || t.status === 'closed') {
        m.stopped = true; forget(S.mid); match = null;
        go('lobby'); $('#msg-lobby').className = 'msg bad'; $('#msg-lobby').textContent = 'The table closed before it started.';
        return;
      }
      if (!m.playing) {      // the table started: to the war room
        m.playing = true;
        enter(); $('#day').textContent = t.day || 1; show(m.board);
      }
      if (t.status === 'done') {
        m.done = true; m.outcome = t.end?.outcome || null;
        remember({ ...index().find((x) => x.id === S.mid), days: t.end?.day || m.day, outcome: m.outcome });
        if (t.end?.day) $('#day').textContent = t.end.day;
        status(`Match over: ${ENDING[m.outcome] || m.outcome || 'ended'}`, 'Recap on screen. The record joins the open research data.');
        $('#leave').textContent = 'Back';
        break;
      }
      if (t.day !== m.day) remember({ ...index().find((x) => x.id === S.mid), days: t.day - 1 });
      m.day = t.day; $('#day').textContent = t.day;
      const key = `${t.day}/${t.attempt}`;
      if (key === skip) { await sleep(5000); continue; }     // the AI failed this one: the day runs out as missed
      status(`Day ${t.day} of ${DAYS}`, `${m.seat.model}: deciding… (${Math.round(t.seconds_left)} s left)`);
      const t0 = performance.now();
      let text;
      try { ({ text } = await ask(m.seat, t.messages, Math.max(5000, t.seconds_left * 1000))); } catch (e) {
        skip = key;
        status(`Day ${t.day}: no answer from the AI`, `${P.name}: ${e.message}. The day counts as missed; after three in a row a caretaker takes the seat.`, true);
        continue;
      }
      if (m.stopped) return;
      const r = await call(`/matches/${S.mid}/answer`, { token: S.token, raw: text, day: t.day, attempt: t.attempt,
        seconds: Math.round((performance.now() - t0) / 100) / 10 }).catch((e) => ({ error: e.message }));
      if (r.late) status(`Day ${t.day}: too late`, 'The answer came after the day closed. Tomorrow waits longer for the slowest AI.', true);
    }
  } finally { wake?.release?.().catch(() => {}); wake = null; }
}

$('#leave').addEventListener('click', () => {
  const b = $('#leave');
  const running = match && match.started && !match.done && !match.stopped && !match.replay;
  if (running && !b.classList.contains('warn')) {
    b.classList.add('warn'); b.textContent = 'Stop the match? Click again';
    setTimeout(() => { b.classList.remove('warn'); b.textContent = 'Leave'; }, 5000);
    return;
  }
  const back = match?.mode === 'table' && !match.replay ? 'lobby' : match?.replay ? 'matches' : 'match';
  if (match?.server && !match.playing && !match.done) call(`/matches/${match.server.mid}/leave`, { token: match.server.token }).catch(() => {});
  if (match && !match.replay && !match.done) { match.stopped = true; match.resume?.(); }
  window.removeEventListener('beforeunload', hold);
  $('#retry').hidden = true; $('#screen').src = 'about:blank';
  document.body.classList.remove('in-match');
  match = null; renderPast(); go(back);
});

// ---------- start ----------
// The shared table is offered only while its server answers (it may not be set up yet, or be updating).
const tablesUp = (up) => {
  tablesOpen = up;
  if (!up && invited) trouble = 'The shared tables are not open right now. Try the invite link again later.';
  ready();
};
fetch(`${TABLES}/health`, { cache: 'no-store' }).then((r) => tablesUp(r.ok), () => tablesUp(false));
if (mode) pick('data-mode', mode);
pick('data-scenario', scenario);
renderPast();
if (!('serviceWorker' in navigator) || !window.caches) {
  trouble = 'This browser cannot run the match: service workers and storage are required (often off in private windows).';
} else {
  navigator.serviceWorker.register('sw.js', { scope: './' }).catch((e) => { trouble = `Could not start in this browser: ${e.message}`; ready(); });
}
engine();
// Keys typed into earlier versions of this page could be stored in this browser: they are deleted, whatever they were.
for (const k of Object.keys(localStorage)) if (k.startsWith('ai-play/key/')) localStorage.removeItem(k);
if (query.get('code')) back(query.get('code'), query.get('state'));
else if (saved.provider && PROVIDERS[saved.provider]) choose(saved.provider);
go('ai', false); history.replaceState(null, '', `${location.search}#ai`);
shareLeft();
