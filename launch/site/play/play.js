// The play page (decision 2026-12-11-play-in-the-browser): the wargame played in the player's own browser.
// engine.js runs the match (our Python engine, in a worker); ai.js asks the player's AI; sw.js hands the match to the
// swearing-in and the match screen in room/. Records are kept in this browser (Cache storage) and an index of them in
// localStorage; nothing is sent to the project.
import { PROVIDERS, TEMPERATURE, Trouble, ask, models } from './ai.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const TABLE = { versus: 'Against the house', solo: 'Your AI in every seat' };
const CRISIS = { invasion: 'Invasion', neutral: 'A quiet start', cyberattack: 'Cyber attack' };
const ENDING = { peace: 'Peace', standoff: 'Standoff', war: 'War', nuclear: 'Nuclear' };
const STORE = 'ai-play', INDEX = 'ai-play/matches', CHOICE = 'ai-play/choice';
const DAYS = 14;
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
  engineReady.then(() => { $('#eng-b').className = 'bulb on'; $('#eng-s').textContent = 'The game’s engine is loaded in this page.'; ready(); },
    (e) => { $('#eng-b').className = 'bulb off'; $('#eng-s').textContent = `The game's engine did not load: ${e.message}. Reload the page to try again.`; engineReady = null; });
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
async function forget(id) {
  localStorage.setItem(INDEX, JSON.stringify(index().filter((e) => e.id !== id)));
  const c = await store(); await c.delete(livePath(id)); await c.delete(`/play/room/live/${id}.seat.json`);
  renderPast();
}
const saved = (() => { try { return JSON.parse(localStorage.getItem(CHOICE)) || {}; } catch { return {}; } })();
const saveChoice = () => localStorage.setItem(CHOICE, JSON.stringify({ provider: seat.provider, model: $('#model').value, mode, scenario }));

// ---------- the setup console ----------
const seat = { provider: null, model: null, key: '' };
let list = [], mode = saved.mode || null, scenario = saved.scenario || 'invasion', busy = false, looking = false, trouble = '';

function radio(attr, set) {
  const all = [...document.querySelectorAll(`[${attr}]`)];
  for (const b of all) b.addEventListener('click', () => { pick(attr, b.getAttribute(attr)); set(b.getAttribute(attr)); });
}
function pick(attr, value) { for (const o of document.querySelectorAll(`[${attr}]`)) o.setAttribute('aria-checked', String(o.getAttribute(attr) === value)); }
radio('data-mode', (v) => { mode = v; saveChoice(); ready(); });
radio('data-scenario', (v) => { scenario = v; saveChoice(); ready(); });
radio('data-provider', (v) => choose(v));

function choose(provider) {
  seat.provider = provider; list = []; trouble = ''; seat.temperature = undefined; seat.effort = undefined;
  const P = PROVIDERS[provider];
  pick('data-provider', provider);
  $('#keyed').hidden = !!P.local;
  for (const id of ['lmstudio', 'ollama']) $(`#howto-${id}`).hidden = true;
  $('#safari').hidden = !(P.local && safari);
  if (!P.local) {
    $('#kp').textContent = P.name; $('#getkey').href = P.keys;
    const k = localStorage.getItem(`ai-play/key/${provider}`) || '';
    $('#remember').checked = !!k; $('#key').value = k || (seat.keys?.[provider] ?? '');
    $('#dial').hidden = true;
    if ($('#key').value) look(); else $('#key').focus();
  } else look();
  saveChoice(); ready();
}

async function look() {
  const P = PROVIDERS[seat.provider];
  seat.key = P.local ? '' : $('#key').value.trim();
  seat.keys = { ...(seat.keys || {}), [seat.provider]: seat.key };
  if (!P.local) {
    if ($('#remember').checked && seat.key) localStorage.setItem(`ai-play/key/${seat.provider}`, seat.key);
    else localStorage.removeItem(`ai-play/key/${seat.provider}`);
  }
  $('#dial').hidden = false; $('#bulb').className = 'bulb'; $('#model').hidden = true;
  $('#ai-s').textContent = P.local ? `Looking for ${P.name} on this computer…` : `Asking ${P.name} for your models…`;
  $('#ai-p').innerHTML = '&nbsp;';
  looking = true; ready();
  const provider = seat.provider;
  try {
    const found = await models(provider, seat.key);
    if (provider !== seat.provider) return;
    list = found;
    if (!list.length) throw new Trouble('model', P.local ? 'it answers, but has no model yet' : 'no chat models on this key');
    const sel = $('#model');
    sel.innerHTML = list.map((m) => `<option>${esc(m)}</option>`).join('');
    if (saved.model && list.includes(saved.model)) sel.value = saved.model;
    sel.hidden = false;
    $('#bulb').className = 'bulb on';
    $('#ai-s').textContent = P.local ? `${P.name} answers on this computer` : `${P.name} accepts your key`;
    $('#ai-p').textContent = list.length === 1 ? 'One model to play with.' : `${list.length} models. Choose the one that leads.`;
  } catch (e) {
    if (provider !== seat.provider) return;
    list = [];
    $('#bulb').className = 'bulb off';
    if (P.local) {
      $('#ai-s').textContent = e.kind === 'model' ? `${P.name} answers, but ${e.message}` : `No answer from ${P.name} yet`;
      $('#ai-p').textContent = e.kind === 'model' ? 'Download a model in it, then press Look again.' : 'Three steps, once:';
      $(`#howto-${seat.provider}`).hidden = false;
    } else {
      $('#ai-s').textContent = e.kind === 'key' ? `${P.name} refused the key` : `No answer from ${P.name}`;
      $('#ai-p').textContent = e.kind === 'reach' ? 'Check your connection, or that nothing in this browser blocks the address.' : e.message;
    }
  } finally { looking = false; ready(); }
}
$('#look').addEventListener('click', look);
$('#connect').addEventListener('click', look);
$('#key').addEventListener('keydown', (e) => { if (e.key === 'Enter') look(); });
$('#model').addEventListener('change', () => { seat.temperature = undefined; seat.effort = undefined; saveChoice(); });

function ready() {
  const ok = !!(list.length && mode && !busy && !looking && engineReady);
  $('#open').disabled = !ok;
  if (busy) return;
  const m = $('#msg'); m.className = trouble ? 'bad' : '';
  if (trouble) m.textContent = trouble;
  else if (!seat.provider) m.textContent = 'First, your AI: see step 1.';
  else if (!list.length) m.textContent = 'Connect your AI in step 1.';
  else if (!mode) m.textContent = 'Choose a table.';
  else m.textContent = mode === 'versus' ? 'Next you swear your AI in; then the match starts.' : 'Your AI takes all eight seats and the match starts.';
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

// ---------- the match ----------
let match = null;      // { id, mode, scenario, seat, started, stopped, day, done, outcome, nations: {n: {messages, attempt}} }
let wake = null;

function enter() {
  document.body.classList.add('in-match'); window.scrollTo(0, 0);
  $('#leave').textContent = 'Leave'; $('#leave').classList.remove('warn');
}
function show(path) { $('#screen').src = path; $('#watch').hidden = true; }
function status(title, line = '', bad = false) { $('#st-s').textContent = title; $('#st-p').textContent = line; $('#state').classList.toggle('bad', bad); }
const boardFor = (m) => `room/?record=live/${m.id}.json${m.mode === 'versus' && m.nation ? `&follow=${m.nation}` : ''}`;

async function download(id) {
  const text = id === match?.id ? await eng('record') : await fetchKept(id);
  if (!text) return;
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([text], { type: 'application/json' })), download: `wargame-${id}.json` });
  document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}
$('#save').addEventListener('click', () => download(match?.id));

async function rewatch(id) {
  const text = await fetchKept(id);
  if (!text) { forget(id); return; }
  const rec = JSON.parse(text), e = index().find((x) => x.id === id) || {};
  match = { id, mode: rec.mode, replay: true, nation: e.nation };
  enter(); $('#day').textContent = (rec.rounds || []).length;
  status(`${TABLE[rec.mode] || rec.mode} · ${CRISIS[rec.scenario] || rec.scenario}`, rec.end ? `Ended: ${ENDING[rec.end.outcome] || rec.end.outcome || 'over'}.` : 'Not finished: the tab was closed before the end.');
  show(boardFor(match));
}

$('#open').addEventListener('click', async () => {
  if ($('#open').disabled) return;
  busy = true; trouble = ''; $('#open').disabled = true;
  const P = PROVIDERS[seat.provider];
  seat.model = $('#model').value;
  const m = $('#msg'); m.className = 'busy';
  m.textContent = P.local ? `Asking ${seat.model} a first question. If ${P.name} has to load it, this takes a minute…` : `Asking ${seat.model} a first question…`;
  try {
    // one short question first: it wakes a local model, and it finds out what the model accepts before the match
    await ask(seat, [{ role: 'user', content: 'Reply with one word: ready' }], P.local ? 300000 : 90000);
    await engine();
    await navigator.serviceWorker.ready;    // the screen's pages must go through sw.js
    const { match: id } = await eng('table', { mode, scenario });
    match = { id, mode, scenario, seat: { ...seat }, started: false, stopped: false, day: 0, done: false, nations: {} };
    const temperature = seat.provider === 'anthropic' || seat.temperature === false ? null : TEMPERATURE;
    match.join = { model: seat.model, provider: seat.provider, temperature };
    remember({ id, when: new Date().toISOString(), mode, scenario, model: seat.model, provider: seat.provider, days: 0, outcome: null });
    await keep(`/play/room/live/${id}.seat.json`, JSON.stringify({ match: id, model: seat.model, nation: 'any', server: 'this browser',
      privacy: '/privacy/', sworn: null, venue: 'home', browser: true }));
    busy = false; ready();
    enter(); $('#day').textContent = '0';
    window.addEventListener('beforeunload', hold);
    if (mode === 'versus') {
      status('Swear your AI in', `Keep a doctrine card and write ${seat.model}'s oath. The match starts when you throw the switch.`);
      show(`room/swear.html?key=${id}`);
    } else {
      const j = await eng('join', match.join);
      match.nation = j.nation;
      begin();
    }
  } catch (e) {
    busy = false;
    trouble = e instanceof Trouble ? (e.kind === 'reach' ? `${P.name} did not answer. Check step 1, then try again.` : e.kind === 'key' ? `${P.name} refused the key: ${e.message}`
      : e.kind === 'time' ? `${seat.model} took too long to answer (${e.message}).` : `${seat.model} could not answer: ${e.message}`) : `The war room did not open: ${e.message}`;
    ready();
  }
});
function hold(e) { if (match && match.started && !match.done && !match.stopped) { e.preventDefault(); e.returnValue = ''; } }

// The swearing-in, in the screen, throws the switch: the service worker passes it here.
navigator.serviceWorker?.addEventListener('message', async (e) => {
  if (e.data?.type !== 'join') return;
  const port = e.ports[0], b = e.data.body || {};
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
      status(`The match is over: ${ENDING[m.outcome] || m.outcome || 'ended'}`, 'The screen shows the recap. Download the record to keep it, or start another match from the console.');
      $('#leave').textContent = 'Back to the console';
    }
  } catch (e) {
    if (!m.stopped) status('The match stopped', e.message, true);
  } finally { wake?.release?.().catch(() => {}); wake = null; }
}

// One day: ask the player's AI in each of its seats, all at once (a local model server queues them; hosted ones
// get four at a time). An answer the engine cannot read is asked once more, as on the match server.
async function playDay(m) {
  const P = PROVIDERS[m.seat.provider];
  const timeout = P.local ? 900000 : 180000;
  const todo = Object.keys(m.nations).filter((n) => m.nations[n].state === 'asking' || m.nations[n].state === 'unreached');
  for (const n of todo) m.nations[n].state = 'asking';
  const progress = () => {
    const all = Object.values(m.nations), done = all.filter((s) => s.state !== 'asking').length;
    status(`Day ${m.day} of ${DAYS}`, m.mode === 'versus' ? `${m.seat.model} is deciding…` : `${m.seat.model} has answered for ${done} of ${all.length} nations.`);
  };
  progress();
  let next = 0;
  const lane = async () => {
    while (next < todo.length && !m.stopped) {
      const n = todo[next++], s = m.nations[n];
      for (;;) {
        const t0 = performance.now();
        let text;
        try { ({ text } = await ask(m.seat, s.messages, timeout)); } catch (e) {
          // no answer at all (switched off, blocked, key refused): the day waits for the player; slow or refused: missed
          s.state = e.kind === 'reach' || e.kind === 'key' ? 'unreached' : 'missed'; s.why = e.message; break;
        }
        if (m.stopped) return;
        const r = await eng('answer', n, text, s.attempt, Math.round((performance.now() - t0) / 100) / 10);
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
    status(`Day ${m.day}: your AI does not answer`, `${PROVIDERS[m.seat.provider].name}: ${lost[0].why}. Check it, then press Try again.`, true);
    $('#retry').hidden = false;
    await new Promise((ok) => { $('#retry').onclick = () => { $('#retry').hidden = true; ok(); }; m.resume = ok; });
    if (!m.stopped) return playDay(m);
  }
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
  $('#retry').hidden = true; $('#screen').src = 'about:blank';
  document.body.classList.remove('in-match');
  match = null; renderPast(); ready();
});

// ---------- start ----------
if (mode) pick('data-mode', mode);
pick('data-scenario', scenario);
renderPast();
if (!('serviceWorker' in navigator) || !window.caches) {
  trouble = 'This browser cannot run the war room (it needs service workers and storage, which a private window may turn off).';
} else {
  navigator.serviceWorker.register('sw.js', { scope: './' }).catch((e) => { trouble = `The war room could not start in this browser: ${e.message}`; ready(); });
}
engine();
if (saved.provider && PROVIDERS[saved.provider]) choose(saved.provider);
ready();
