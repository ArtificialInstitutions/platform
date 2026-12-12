// The play page (decision 2026-12-11-play-in-the-browser): the wargame played in the player's own browser.
// engine.js runs the match (our Python engine, in a worker); ai.js asks the player's AI; sw.js hands the match to the
// swearing-in and the match screen in room/. Records are kept in this browser (Cache storage) and an index of them in
// localStorage. When a match ends, its record is sent to the open research data (decision
// 2026-12-12-browser-matches-into-open-data): the record only, with the model server's address cut out.
import { PROVIDERS, TEMPERATURE, Trouble, about, ask, find, models } from './ai.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const TABLE = { versus: 'Against the house', solo: 'Every seat', table: 'Shared table' };
const CRISIS = { invasion: 'Invasion', neutral: 'A quiet start', cyberattack: 'Cyber attack' };
const ENDING = { peace: 'Peace', standoff: 'Standoff', war: 'War', nuclear: 'Nuclear' };
const STORE = 'ai-play', INDEX = 'ai-play/matches', CHOICE = 'ai-play/choice';
const DAYS = 14;
// The shared table (docs/specs/match-server.md): the match is computed by the project's server; this page asks the
// player's AI and posts only the raw answer. ?server= points at another table server (tests); ?table= is an invite.
const query = new URLSearchParams(location.search);
const TABLES = (query.get('server') || 'https://tables.artificialinstitutions.org').replace(/\/$/, '');
const invited = (query.get('table') || '').replace(/[^\w-]/g, '');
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

// ---------- the setup console ----------
const seat = { provider: null, model: null, key: '', base: '' };
const TYPED = ' other';     // the last line of the model list (no listed name starts with a space): any other name, typed
let list = [], connected = false, mode = invited ? 'table' : ['solo', 'table'].includes(saved.mode) ? saved.mode : 'versus', scenario = saved.scenario || 'invasion', busy = false, looking = false, trouble = '';

function radio(attr, set) {
  const all = [...document.querySelectorAll(`[${attr}]`)];
  for (const b of all) b.addEventListener('click', () => { pick(attr, b.getAttribute(attr)); set(b.getAttribute(attr)); });
}
function pick(attr, value) { for (const o of document.querySelectorAll(`[${attr}]`)) o.setAttribute('aria-checked', String(o.getAttribute(attr) === value)); }
// The player's rule is the default; a test match (the AI in every seat, no rule) is the one alternative.
$('#test').addEventListener('change', (e) => { mode = e.target.checked ? 'solo' : 'versus'; if (e.target.checked) $('#shared').checked = false; saveChoice(); ready(); });
$('#shared').addEventListener('change', (e) => { mode = e.target.checked ? 'table' : 'versus'; if (e.target.checked) $('#test').checked = false; saveChoice(); ready(); });
$('#friends').addEventListener('change', ready);
radio('data-scenario', (v) => { scenario = v; saveChoice(); ready(); });
radio('data-provider', (v) => choose(v));

// A new model, or a new AI: what was learnt about the last one (temperature, thinking) is asked again.
const fresh = () => { seat.temperature = undefined; seat.effort = undefined; seat.room = undefined; };

function choose(provider) {
  seat.provider = provider; list = []; connected = false; trouble = ''; fresh();
  const P = PROVIDERS[provider];
  pick('data-provider', provider);
  $('#keyed').hidden = !!P.local;
  $('#where').hidden = !P.custom;
  $('#hosted').hidden = !!P.custom; $('#getkey').hidden = !!P.custom;
  $('#key').placeholder = P.custom ? 'API key, if the server asks for one' : 'API key';
  for (const id of ['lmstudio', 'ollama']) $(`#howto-${id}`).hidden = true;
  $('#howto-custom').hidden = !P.custom; $('#howto-custom').open = false;
  $('#found').hidden = true;
  $('#safari').hidden = !(P.local && safari);
  if (!P.local) {
    $('#kp').textContent = P.name; if (P.keys) $('#getkey').href = P.keys;
    const k = localStorage.getItem(`ai-play/key/${provider}`) || '';
    $('#remember').checked = !!k; $('#key').value = k || (seat.keys?.[provider] ?? '');
    $('#dial').hidden = true;
    if (P.custom) {
      $('#url').value = $('#url').value || seat.base || saved.base || '';
      if ($('#url').value) look(); else $('#url').focus();
    } else if ($('#key').value) look(); else $('#key').focus();
  } else look();
  saveChoice(); ready();
}

async function look() {
  const P = PROVIDERS[seat.provider];
  if (P.custom) { seat.typed = $('#url').value.trim(); seat.base = ''; fresh(); }
  seat.key = P.local ? '' : $('#key').value.trim();
  seat.keys = { ...(seat.keys || {}), [seat.provider]: seat.key };
  if (!P.local) {
    if ($('#remember').checked && seat.key) localStorage.setItem(`ai-play/key/${seat.provider}`, seat.key);
    else localStorage.removeItem(`ai-play/key/${seat.provider}`);
  }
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
    if (!list.length && !P.custom) throw new Trouble('model', P.local ? 'no model downloaded' : 'no chat models for this key');
    showModels();
    $('#bulb').className = 'bulb on';
    $('#ai-s').textContent = P.local || P.custom ? `${A.name}: connected` : `${A.name}: key accepted`;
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
      $('#ai-p').textContent = e.kind === 'key' ? 'The server asks for a key: type it above.' : 'Check the address, and that the server lets this site in:';
      $('#howto-custom').open = e.kind !== 'key';
    } else {
      $('#ai-s').textContent = e.kind === 'key' ? `${A.name}: key refused` : `${A.name}: no connection`;
      $('#ai-p').textContent = e.kind === 'reach' ? 'Check the network connection and any browser extension that blocks requests.' : e.message;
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

function ready() {
  const ok = !!(connected && chosen() && mode && !busy && !looking && engineReady);
  $('#open').textContent = mode === 'solo' ? 'Start the test match' : 'Swear in';
  $('#orders').classList.toggle('off', mode === 'solo');
  $('#friends-l').hidden = mode !== 'table' || !!invited;
  $('#crisis').hidden = mode === 'table' && (invited || !$('#friends').checked);
  $('#open').disabled = !ok;
  if (busy) return;
  const m = $('#msg'); m.className = trouble ? 'bad' : '';
  if (trouble) m.textContent = trouble;
  else if (!seat.provider) m.textContent = 'Select an AI (step 1).';
  else if (!connected) m.textContent = 'Connect the AI (step 1).';
  else if (!chosen()) m.textContent = 'Type the model name (step 1).';
  else if (mode === 'table') m.textContent = invited ? 'Next: the swearing-in, then a seat at the table you were invited to.'
    : $('#friends').checked ? 'Next: the swearing-in, then a private table and its invite link. It starts when you press Start, with at least one friend seated.'
    : 'Next: the swearing-in, then a seat at the next shared table. It starts with eight players, or after ten minutes with at least two.';
  else m.textContent = mode === 'versus' ? 'Next: three cards are dealt, one is kept, the rule is written.' : 'Test match: the AI takes all eight seats, no rule.';
}

function renderPast() {
  const past = index();
  $('#past').hidden = !past.length;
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

// The player's rule, shown before anything else: the six doctrine cards fan out, three are dealt, one is kept, and the
// rule line writes example rules, over and over, until the player opens the war room.
const IDEAS = ['Never strike first.', 'Keep your people free, whatever it costs.', 'Answer every threat in kind.',
  'Let no child of your nation go hungry.', 'Keep every promise made to an ally.'];
function deck() {
  const d = $('#deck'), cards = [...d.querySelectorAll('.dc')], still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let round = 0;
  const deal = () => {
    if (document.body.classList.contains('in-match') || document.hidden) return;
    const pool = cards.slice(), three = [];
    while (three.length < 3) three.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
    cards.forEach((c) => c.classList.remove('dealt', 'kept'));
    three.forEach((c) => c.classList.add('dealt'));
    setTimeout(() => three[round % 3].classList.add('kept'), still ? 0 : 900);
    write(IDEAS[round++ % IDEAS.length]);
  };
  const q = $('#oathdemo');
  let typing = null;
  const write = (text) => {
    clearInterval(typing); let n = 0;
    if (still) { q.textContent = text; return; }
    q.textContent = '';
    typing = setInterval(() => { q.textContent = text.slice(0, ++n); if (n >= text.length) clearInterval(typing); }, 45);
  };
  new IntersectionObserver((seen, io) => {
    if (!seen.some((e) => e.isIntersecting)) return;
    io.disconnect(); d.classList.add('fanned');
    setTimeout(deal, still ? 0 : 700); setInterval(deal, 4200);
  }, { threshold: 0.4 }).observe(d);
}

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

$('#open').addEventListener('click', async () => {
  if ($('#open').disabled) return;
  busy = true; trouble = ''; $('#open').disabled = true;
  const P = about(seat);
  seat.model = chosen();
  const m = $('#msg'); m.className = 'busy';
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
      privacy: '/privacy/', sworn: null, venue: 'home', browser: true }));
    busy = false; ready();
    enter(); $('#day').textContent = '0';
    window.addEventListener('beforeunload', hold);
    if (mode === 'versus') {
      status('Swearing-in', `Keep a doctrine card and write the rule for ${seat.model}. The match starts when the switch is thrown.`);
      show(`room/swear.html?key=${id}`);
    } else {
      const j = await eng('join', match.join);
      match.nation = j.nation;
      begin();
    }
  } catch (e) {
    busy = false;
    trouble = e instanceof Trouble ? (e.kind === 'reach' ? `${P.name}: no connection. Check step 1.` : e.kind === 'key' ? `${P.name}: key refused (${e.message}).`
      : e.kind === 'time' ? `${seat.model}: ${e.message}.` : `${seat.model}: ${e.message}.`) : `Could not start: ${e.message}`;
    ready();
  }
});
function hold(e) { if (match && match.started && !match.done && !match.stopped) { e.preventDefault(); e.returnValue = ''; } }

// The swearing-in, in the screen, throws the switch: the service worker passes it here.
navigator.serviceWorker?.addEventListener('message', async (e) => {
  if (e.data?.type !== 'join') return;
  const port = e.ports[0], b = e.data.body || {};
  if (match && match.id === b.key && match.mode === 'table') { tableJoin(b, port); return; }
  if (!match || match.id !== b.key || match.mode !== 'versus') { port.postMessage(null); return; }
  if (match.started) { port.postMessage({ status: 409, body: { error: 'this seat is already sworn in' } }); return; }
  try {
    const j = await eng('join', { ...match.join, doctrine: b.doctrine, oath: b.oath, cards_offered: b.cards_offered });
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
  if (m.mode === 'solo') show(boardFor(m));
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

// ---------- the shared table ----------
const tableRecord = (e) => `${e.server}/${e.outcome ? 'records' : 'matches'}/${e.id}${e.outcome ? '' : '/record'}`;
async function call(path, body) {
  const r = await fetch(TABLES + path, body === undefined ? { cache: 'no-store' }
    : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || `the table server answered ${r.status}`);
  return j;
}

// The swearing-in first, as against the house; the seat is taken when the switch is thrown.
async function openTable() {
  const id = 't-' + Math.random().toString(36).slice(2, 10);
  const temperature = seat.provider === 'anthropic' || seat.temperature === false ? null : TEMPERATURE;
  const provider = seat.provider === 'custom' ? seat.base : seat.provider;
  match = { id, mode: 'table', seat: { ...seat }, started: false, stopped: false, day: 0, done: false,
    join: { model: seat.model, provider, temperature }, private: !invited && $('#friends').checked, scenario };
  await keep(`/play/room/live/${id}.seat.json`, JSON.stringify({ match: invited || (match.private ? 'a private table' : 'the next shared table'),
    model: seat.model, nation: 'any', server: TABLES, privacy: '/privacy/', sworn: null, venue: 'server', shared: true }));
  busy = false; ready();
  enter(); $('#day').textContent = '0';
  window.addEventListener('beforeunload', hold);
  status('Swearing-in', `Keep a doctrine card and write the rule for ${seat.model}. Then it takes a seat at a shared table.`);
  show(`room/swear.html?key=${id}`);
}

async function tableJoin(b, port) {
  const m = match;
  if (m.server) { port.postMessage({ status: 409, body: { error: 'this seat is already sworn in' } }); return; }
  try {
    const body = { ...m.join, doctrine: b.doctrine, oath: b.oath, cards_offered: b.cards_offered };
    let mid = invited, opener = null;
    if (m.private) ({ match: mid, opener } = await call('/matches', { private: true, scenario: m.scenario }));
    const j = mid ? { match: mid, ...(await call(`/matches/${mid}/join`, body)) } : await call('/quick', body);
    m.server = { mid: j.match, token: j.token, opener };
    m.nation = j.nation;
    const rec = `${TABLES}/matches/${j.match}/record`;
    m.board = `room/?record=${encodeURIComponent(rec)}&follow=${j.nation}`;
    remember({ id: j.match, when: new Date().toISOString(), mode: 'table', scenario: m.private ? m.scenario : '', model: m.join.model,
      provider: m.join.provider, days: 0, outcome: null, nation: j.nation, server: TABLES });
    await keep(`/play/room/live/${m.id}.seat.json`, JSON.stringify({ match: j.match, model: m.join.model, nation: j.nation, server: TABLES,
      privacy: '/privacy/', sworn: { nation: j.nation, name: j.name }, venue: 'server', shared: true }));
    port.postMessage({ status: 200, body: { nation: j.nation, name: j.name, watch: `./?record=${encodeURIComponent(rec)}&follow=${j.nation}` } });
    beginTable(m);
    setTimeout(() => { if (match === m && $('#screen').src.includes('swear.html')) show(m.board); }, 9000);
    $('#watch').hidden = false;
  } catch (err) { port.postMessage({ status: 400, body: { error: err.message } }); }
}

$('#invite').addEventListener('click', async () => {
  const link = `${location.origin}/play/?table=${match?.server?.mid}`;
  try { await navigator.clipboard.writeText(link); $('#invite').textContent = 'Link copied'; } catch { $('#st-p').textContent = link; }
  setTimeout(() => { $('#invite').textContent = 'Copy invite link'; }, 3000);
});
$('#starttable').addEventListener('click', async () => {
  const S = match?.server; if (!S?.opener) return;
  try { await call(`/matches/${S.mid}/start`, { opener: S.opener }); $('#starttable').hidden = true; }
  catch (e) { status('Not started', e.message, true); }
});

// Each day: wait for this seat's briefing, ask the player's AI, post the raw answer. The server holds the clock,
// the gate's one retry, the house AIs and the caretaker; a seat that misses three days in a row is taken over.
async function beginTable(m) {
  m.started = true;
  const S = m.server, P = about(m.seat);
  $('#invite').hidden = !S.opener; $('#starttable').hidden = !S.opener;
  try { wake = await navigator.wakeLock?.request('screen'); } catch { /* not offered: fine */ }
  let skip = '', fails = 0;
  status('Waiting for players', S.opener ? 'Copy the invite link for friends, then press Start the table.'
    : 'The table starts with eight players, or ten minutes after it opened with at least two.');
  try {
    while (!m.stopped) {
      let t;
      try { t = await call(`/matches/${S.mid}/turn?token=${encodeURIComponent(S.token)}&wait=25`); fails = 0; } catch (e) {
        status('Table server not answering', `${e.message}. Trying again…`, true);
        await sleep(Math.min(30000, 3000 * 2 ** fails++)); continue;
      }
      if (m.stopped) return;
      if (t.status === 'waiting') {
        if (!m.day) status('Waiting for players', S.opener ? 'Copy the invite link for friends, then press Start the table.'
          : 'The table starts with eight players, or ten minutes after it opened with at least two.');
        else status(`Day ${m.day} of ${DAYS}`, 'Answer sent. Waiting for the other AIs.');
        continue;
      }
      if (t.status === 'alone') { status('Nobody else came', 'No other player sat down within ten minutes. Press Leave, untick Shared table, and play against the house.', true); break; }
      if (t.status !== 'answer' && t.status !== 'done') { status('Table closed', 'Nobody started it within thirty minutes.', true); break; }
      if (t.status === 'done') {
        m.done = true; m.outcome = t.end?.outcome || null;
        remember({ ...index().find((x) => x.id === S.mid), days: t.end?.day || m.day, outcome: m.outcome });
        status(`Match over: ${ENDING[m.outcome] || m.outcome || 'ended'}`, 'Recap on screen. The record joins the open research data.');
        $('#leave').textContent = 'Back';
        break;
      }
      $('#invite').hidden = true; $('#starttable').hidden = true;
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
  if (match && !match.replay && !match.done) { match.stopped = true; match.resume?.(); }
  window.removeEventListener('beforeunload', hold);
  $('#retry').hidden = true; $('#invite').hidden = true; $('#starttable').hidden = true; $('#screen').src = 'about:blank';
  document.body.classList.remove('in-match');
  match = null; renderPast(); ready();
});

// ---------- start ----------
$('#test').checked = mode === 'solo';
$('#shared').checked = mode === 'table';
// The shared table is offered only while its server answers (it may not be set up yet, or be updating).
const tablesUp = (up) => {
  $('#shared-l').hidden = !up;
  if (!up && mode === 'table') { mode = 'versus'; $('#shared').checked = false; trouble = invited ? 'The shared tables are not open right now. Try the invite link again later.' : ''; }
  ready();
};
fetch(`${TABLES}/health`, { cache: 'no-store' }).then((r) => tablesUp(r.ok), () => tablesUp(false));
deck();
pick('data-scenario', scenario);
renderPast();
if (!('serviceWorker' in navigator) || !window.caches) {
  trouble = 'This browser cannot run the match: service workers and storage are required (often off in private windows).';
} else {
  navigator.serviceWorker.register('sw.js', { scope: './' }).catch((e) => { trouble = `Could not start in this browser: ${e.message}`; ready(); });
}
engine();
if (saved.provider && PROVIDERS[saved.provider]) choose(saved.provider);
ready();
shareLeft();
