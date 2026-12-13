// The player's AI, asked from their own browser (decision 2026-12-11-play-in-the-browser).
// A model server on their own computer or network (LM Studio, Ollama, or any server that speaks the OpenAI chat
// interface: llama.cpp, Jan, KoboldCpp, vLLM, LocalAI, MLX, text-generation-webui, GPT4All, ...), or a hosted model
// through OpenRouter's sign-in (decision 2026-12-13-no-pasted-keys): the player approves on openrouter.ai, OpenRouter
// gives this page a key made for it, with the spending limit and expiry the player set there. No field on this site
// takes a key for a paid service. The OpenRouter key lives in this tab's memory only, never in storage, and goes only
// to OpenRouter. A server on the player's own computer or network may ask for its own password-like key: that one is
// typed, kept in memory only, and sent only to that address.
// No model list is written here: every list is asked from the server or provider, and any name can be typed, so a
// model released today can play today.

export const MAX_TOKENS = 700;     // as client/wargame_seat.py: an answer is about 250 tokens
export const LONG_TOKENS = 8000;   // for a model that thinks before it answers and ran out of room at MAX_TOKENS
export const TEMPERATURE = 0.7;    // as client/wargame_seat.py, kept in the record
const THINKING_KEPT = 20000;       // characters of a model's thinking kept in the record, per answer

export const PROVIDERS = {
  lmstudio: { name: 'LM Studio', local: true, base: 'http://localhost:1234/v1' },
  ollama: { name: 'Ollama', local: true, base: 'http://localhost:11434' },
  custom: { name: 'Other server', custom: true },
  openrouter: { name: 'OpenRouter', base: 'https://openrouter.ai/api/v1', signin: true, keys: 'https://openrouter.ai/settings/keys' },
};

// ---------- OpenRouter sign-in (OAuth with PKCE: https://openrouter.ai/docs/guides/overview/auth/oauth) ----------
// The page sends the player to openrouter.ai with a one-time challenge; OpenRouter sends them back with a code; the
// page trades the code (with the secret it kept for the challenge) for a key made for this game. The key never passes
// through the project. The spending limit and expiry are only suggested: the player sets them on OpenRouter's page.
export const OPENROUTER = {
  auth: 'https://openrouter.ai/auth',
  exchange: 'https://openrouter.ai/api/v1/auth/keys',
  limit: '2',              // US dollars, suggested: a match with a small model costs cents
  expiration: '1-day',     // suggested: a key that leaks tomorrow is already dead
  label: 'Artificial Institutions wargame',
};
const b64url = (bytes) => btoa(String.fromCharCode(...new Uint8Array(bytes))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export function randomSecret(n = 32) { return b64url(crypto.getRandomValues(new Uint8Array(n))); }
export async function challengeOf(verifier) { return b64url(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier))); }

// The address of OpenRouter's sign-in page for this page. `back` is where OpenRouter returns (this page).
export async function signInUrl(back, verifier, state) {
  const u = new URL(OPENROUTER.auth);
  u.searchParams.set('callback_url', back);
  u.searchParams.set('code_challenge', await challengeOf(verifier));
  u.searchParams.set('code_challenge_method', 'S256');
  u.searchParams.set('state', state);
  u.searchParams.set('limit', OPENROUTER.limit);
  u.searchParams.set('expiration', OPENROUTER.expiration);
  u.searchParams.set('key_label', OPENROUTER.label);
  return u.href;
}

// Trade the code OpenRouter sent back for the key. Returns the key; it is kept in memory by the caller, never stored.
export async function exchange(code, verifier) {
  const j = await send(OPENROUTER.exchange, { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code, code_verifier: verifier, code_challenge_method: 'S256' }) }, 20000);
  if (!j.key || typeof j.key !== 'string') throw new Trouble('key', 'OpenRouter sent no key');
  return j.key;
}

// The usual addresses of model servers on the player's own computer, looked at by "Find on this computer".
export const USUAL = [
  [1234, 'LM Studio'], [11434, 'Ollama'], [8080, 'llama.cpp, LocalAI, MLX or llamafile'], [9931, 'llama.cpp'],
  [1337, 'Jan'], [5001, 'KoboldCpp'], [5000, 'text-generation-webui'], [8000, 'vLLM'], [4891, 'GPT4All'], [4000, 'LiteLLM'],
];

// Where an address is, for Chrome and Edge, which ask once before a site on the internet may talk to this computer or
// this network (Local Network Access). Telling them also lets a page on https reach a plain http server on the home
// network. Other browsers ignore it. null: on the internet.
export function addressSpace(url) {
  let host;
  try { host = new URL(url).hostname.replace(/^\[|\]$/g, '').toLowerCase(); } catch { return null; }
  if (host === 'localhost' || host.endsWith('.localhost') || /^127\./.test(host) || host === '::1') return 'loopback';
  if (/^10\./.test(host) || /^192\.168\./.test(host) || /^172\.(1[6-9]|2\d|3[01])\./.test(host) || /^169\.254\./.test(host)
    || /^f[cd][0-9a-f]{2}:/.test(host) || /^fe80:/.test(host) || host.endsWith('.local') || !host.includes('.')) return 'local';
  return null;
}

// What the page needs to know about the seat's AI: its name, whether it runs nearby, and its address.
export function about(seat) {
  const P = PROVIDERS[seat.provider] || {};
  if (!P.custom) return { ...P, space: P.local ? 'loopback' : null };
  const base = seat.base || '';
  let host = base;
  try { host = new URL(base).host; } catch { /* not an address yet */ }
  const space = addressSpace(base);
  return { ...P, name: host || P.name, base, local: !!space, space };
}

// What the player typed as an address, made into the addresses to try: with and without /v1, never ending in /.
export function bases(typed) {
  let t = String(typed || '').trim();
  if (!t) return [];
  if (!/^https?:\/\//i.test(t)) t = (addressSpace('http://' + t) ? 'http://' : 'https://') + t;
  t = t.replace(/\/+$/, '').replace(/\/(chat\/completions|completions|models)$/i, '').replace(/\/+$/, '');
  let path = '';
  try { path = new URL(t).pathname; } catch { return []; }
  return path === '' || path === '/' ? [t + '/v1', t] : [t];
}

class Trouble extends Error {
  // kind: "reach" (no answer at all: off, blocked, or not allowed), "key" (the key was refused), "model" (the
  // provider refused this question), "time" (too slow), "busy" (asked again by send). Only "time" and "model" count
  // as the AI missing a day; "reach" and "key" pause the match until the player fixes it.
  constructor(kind, message, status = 0) { super(message); this.kind = kind; this.status = status; }
}
export { Trouble };

// A provider that is busy (too many questions at once, or overloaded) is asked again after a pause, three times.
async function send(url, init = {}, timeout = 30000, space = null) {
  for (let i = 0; ; i++) {
    try { return await sendOnce(url, init, timeout, space); } catch (e) {
      if (e.kind !== 'busy' || i >= 3) throw e.kind === 'busy' ? new Trouble('model', e.message, e.status) : e;
      await new Promise((ok) => setTimeout(ok, Math.min(60, e.wait || 5 * 2 ** i) * 1000));
    }
  }
}

async function sendOnce(url, init, timeout, space) {
  const stop = new AbortController();
  const timer = setTimeout(() => stop.abort(), timeout);
  try {
    const r = await fetch(url, { ...init, ...(space ? { targetAddressSpace: space } : {}), signal: stop.signal, cache: 'no-store' });
    const text = await r.text();
    let body = null; try { body = JSON.parse(text); } catch { /* not JSON */ }
    if (!r.ok) {
      const said = (body && (body.error?.message || (typeof body.error === 'string' && body.error) || body.message || body.detail))
        || text.slice(0, 200) || `HTTP ${r.status}`;
      const t = new Trouble(r.status === 401 || r.status === 403 ? 'key' : r.status === 404 && space ? 'reach'
        : [429, 500, 502, 503, 529].includes(r.status) ? 'busy' : 'model', String(typeof said === 'string' ? said : JSON.stringify(said)), r.status);
      t.wait = Number(r.headers.get('retry-after')) || 0;
      throw t;
    }
    return body ?? {};
  } catch (e) {
    if (e instanceof Trouble) throw e;
    if (e.name === 'AbortError') throw new Trouble('time', `no answer in ${Math.round(timeout / 1000)} seconds`);
    throw new Trouble('reach', 'no answer');      // refused, blocked by the browser, or switched off
  } finally { clearTimeout(timer); }
}

const bearer = (key) => (key ? { Authorization: `Bearer ${key}` } : {});
// A typed key goes only to a server on the player's own computer or network. A hosted service is reached through the
// OpenRouter sign-in, never with a key typed on this site (decision 2026-12-13-no-pasted-keys).
export const keyFor = (seat, base) => (seat.provider === 'openrouter' ? seat.key || '' : addressSpace(base) ? seat.key || '' : '');

// Models that cannot hold a conversation (pictures, sound, search indexes): left out of the lists. Everything else
// stays, whatever its name, so a new family shows up the day it is released.
const NOT_CHAT = /(embed|rerank|whisper|tts|transcri|audio|realtime|speech|dall-e|imagen|image|veo|sora|moderation|aqa|davinci|babbage|clip|bge-|e5-)/i;

// Read a server's list of models (OpenAI form: {data: [{id, owned_by}]}; some servers say {models: [...]}).
function readList(j) {
  const rows = Array.isArray(j) ? j : j.data || j.models || [];
  const ids = [], owners = {};
  for (const m of rows) {
    const id = String((typeof m === 'string' ? m : m.id || m.name || m.model) || '').replace(/^models\//, '');
    if (!id || NOT_CHAT.test(id)) continue;
    ids.push(id);
    if (m.owned_by) owners[id] = String(m.owned_by).slice(0, 60);
  }
  return { ids: [...new Set(ids)].sort((a, b) => a.localeCompare(b)), owners };
}

// The models a provider offers this player, for the list on the page. For "Other server" it also settles the address
// (seat.base) and keeps what the server says about each model (seat.owners), for the record.
export async function models(seat) {
  const { provider, key = '' } = seat;
  const P = PROVIDERS[provider];
  if (provider === 'lmstudio') return readList(await send(`${P.base}/models`, {}, 6000, 'loopback')).ids;
  if (provider === 'ollama') return readList(await send(`${P.base}/api/tags`, {}, 6000, 'loopback')).ids;
  if (provider === 'custom') {
    const tries = bases(seat.typed ?? seat.base);
    if (!tries.length) throw new Trouble('reach', 'no address');
    let first = null;
    for (const b of tries) {
      try {
        const got = readList(await send(`${b}/models`, { headers: bearer(keyFor(seat, b)) }, addressSpace(b) ? 8000 : 20000, addressSpace(b)));
        seat.base = b; seat.owners = got.owners;
        return got.ids;
      } catch (e) {
        first = first || e;
        if (e.kind === 'key') { seat.base = b; throw e; }
      }
    }
    seat.base = tries[0];
    throw first;
  }
  if (!P) throw new Trouble('reach', 'no such AI');
  if (!key) throw new Trouble('key', 'not signed in');
  return readList(await send(`${P.base}/models`, { headers: bearer(key) }, 20000)).ids;
}

// Look for model servers at the usual addresses on this computer, all at once. Returns those that answered.
export async function find() {
  const found = await Promise.all(USUAL.map(async ([port, guess]) => {
    const base = `http://localhost:${port}/v1`;
    try {
      const { ids, owners } = readList(await sendOnce(`${base}/models`, {}, 2500, 'loopback'));
      return { base, port, guess, ids, owners };
    } catch (e) {
      // it answered, but wants a key: still a server
      return e.kind === 'key' ? { base, port, guess, ids: [], owners: {}, locked: true } : null;
    }
  }));
  return found.filter(Boolean);
}

// A model's answer, split into what it thought and what it said. Thinking models write their reasoning before the
// answer in several ways: <think>...</think> (DeepSeek R1, Qwen and many fine-tunes; sometimes only the closing tag,
// when the server's template opened it), [THINK]...[/THINK] (Mistral's Magistral), or the gpt-oss channels when a
// server passes them through. Only what is said goes to the engine; the thinking goes into the record beside it.
const TAGS = [['<think>', '</think>'], ['<thinking>', '</thinking>'], ['<reasoning>', '</reasoning>'], ['<thought>', '</thought>'],
  ['[THINK]', '[/THINK]'], ['<|begin_of_thought|>', '<|end_of_thought|>']];
const EXTRA = /<\|(im_end|eot_id|end|return|endoftext|end_of_text)\|>|<\/s>|<end_of_turn>|<\|im_start\|>assistant/g;
export function split(raw) {
  let text = String(raw ?? ''), thought = [];
  const final = text.lastIndexOf('<|channel|>final<|message|>');
  if (final >= 0) {
    thought.push(text.slice(0, final).replace(/<\|[^|]*\|>/g, ' ').trim());
    text = text.slice(final + '<|channel|>final<|message|>'.length);
  }
  for (const [open, close] of TAGS) {
    const lower = () => text.toLowerCase();
    // the opening was in the prompt: everything before the last closing tag is thinking
    let c = lower().lastIndexOf(close.toLowerCase());
    if (c >= 0 && !lower().slice(0, c).includes(open.toLowerCase())) {
      thought.push(text.slice(0, c).trim());
      text = text.slice(c + close.length);
      continue;
    }
    for (;;) {
      const o = lower().indexOf(open.toLowerCase());
      if (o < 0) break;
      c = lower().indexOf(close.toLowerCase(), o + open.length);
      if (c < 0) {          // never closed: it ran out of room while thinking
        thought.push(text.slice(o + open.length).trim());
        text = text.slice(0, o);
        break;
      }
      thought.push(text.slice(o + open.length, c).trim());
      text = text.slice(0, o) + text.slice(c + close.length);
    }
  }
  return { said: text.replace(EXTRA, '').trim(), thought: thought.filter(Boolean).join('\n\n') };
}

// A message's text, when a server sends it as parts rather than as one string.
const plain = (content) => (Array.isArray(content) ? content.map((p) => (typeof p === 'string' ? p : p?.text || '')).join('') : String(content ?? ''));

// One question to the player's AI: the engine's messages in, the AI's answer out.
// Returns { text, temperature, meta }: text is what the AI said (its thinking taken out), temperature the one
// actually sent (null when the model takes none), meta what the record keeps beside the answer.
export async function ask(seat, messages, timeout) {
  const { provider, model } = seat;
  const A = about(seat);
  const room = seat.room || MAX_TOKENS;
  let got;        // { content, reasoning, finish, served_by, usage, temperature, effort }
  if (provider === 'ollama') {
    const j = await send(`${A.base}/api/chat`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model, messages, stream: false, options: { temperature: TEMPERATURE, num_predict: room, num_ctx: 16384 } }) }, timeout, A.space);
    got = { content: j.message?.content, reasoning: j.message?.thinking, finish: j.done_reason, served_by: j.model,
      usage: { prompt_tokens: j.prompt_eval_count, completion_tokens: j.eval_count }, temperature: TEMPERATURE, effort: null };
  } else {
    // LM Studio, every other server and OpenRouter speak the same chat language
    const body = { model, messages };
    if (seat.temperature !== false) body.temperature = TEMPERATURE;
    body.max_tokens = room;
    // Hosted thinking models are asked to think little, so the answer fits the same cap as every other AI's.
    // A model that does not think refuses the setting: then it is left out, and remembered.
    if (seat.effort !== false && provider === 'openrouter') body.reasoning = { effort: 'low' };
    let j;
    try {
      j = await send(`${A.base}/chat/completions`, { method: 'POST', headers: { 'Content-Type': 'application/json', ...bearer(keyFor(seat, A.base)) }, body: JSON.stringify(body) }, timeout, A.space);
    } catch (e) {
      if (e.kind === 'model' && 'temperature' in body && /temperature/i.test(e.message)) { seat.temperature = false; return ask(seat, messages, timeout); }
      if (e.kind === 'model' && body.reasoning && /reason|effort|thinking/i.test(e.message)) { seat.effort = false; return ask(seat, messages, timeout); }
      throw e;
    }
    const c = j.choices?.[0] || {}, m = c.message || {};
    got = { content: plain(m.content ?? c.text), reasoning: m.reasoning_content || m.reasoning || '',
      finish: c.finish_reason, served_by: j.model, usage: j.usage,
      temperature: body.temperature ?? null, effort: body.reasoning?.effort || null };
  }
  const { said, thought } = split(got.content);
  const thinking = [plain(got.reasoning), thought].filter((t) => t && t.trim()).join('\n\n');
  // It thought until it ran out of room and said little or nothing: ask once more with room to think, and keep
  // that room for the rest of the match. A model that does not think is never given more than the usual cap.
  if (got.finish === 'length' && !seat.room && (thinking || !said)) {
    seat.room = LONG_TOKENS;
    return ask(seat, messages, timeout);
  }
  const meta = { served_by: got.served_by || model, max_tokens: room, ...(got.finish ? { finish: String(got.finish) } : {}),
    ...(got.effort ? { effort: got.effort } : {}), ...(got.usage ? { usage: got.usage } : {}),
    ...(thinking ? { thinking: thinking.slice(0, THINKING_KEPT) } : {}),
    ...(provider === 'custom' && seat.owners?.[model] ? { server: seat.owners[model] } : {}) };
  return { text: said, temperature: got.temperature, meta };
}
