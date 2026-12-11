// The player's AI, asked from their own browser (decision 2026-12-11-play-in-the-browser).
// Either a model server on their own computer (LM Studio or Ollama), or a hosted model with their own key.
// A key is sent only to its own provider, straight from this page; it never reaches the project. It is kept in
// this tab's memory, or in this browser's storage only when the player ticks "Remember on this computer".

export const MAX_TOKENS = 700;     // as client/wargame_seat.py: an answer is about 250 tokens
export const TEMPERATURE = 0.7;    // as client/wargame_seat.py, kept in the record

// Chrome and Edge ask once before a site on the internet may talk to this computer (Local Network Access);
// the option tells them the address is this computer. Other browsers ignore it.
const LOCAL = { targetAddressSpace: 'loopback' };

export const PROVIDERS = {
  lmstudio: { name: 'LM Studio', local: true, base: 'http://localhost:1234' },
  ollama: { name: 'Ollama', local: true, base: 'http://localhost:11434' },
  openai: { name: 'OpenAI', base: 'https://api.openai.com/v1', keys: 'https://platform.openai.com/api-keys' },
  anthropic: { name: 'Anthropic', base: 'https://api.anthropic.com/v1', keys: 'https://console.anthropic.com/settings/keys' },
  google: { name: 'Google Gemini', base: 'https://generativelanguage.googleapis.com/v1beta/openai', keys: 'https://aistudio.google.com/apikey' },
  openrouter: { name: 'OpenRouter', base: 'https://openrouter.ai/api/v1', keys: 'https://openrouter.ai/keys' },
};

class Trouble extends Error {
  // kind: "reach" (no answer at all: off, blocked, or not allowed), "key" (the key was refused), "model" (the
  // provider refused this question), "time" (too slow), "busy" (asked again by send). Only "time" and "model" count
  // as the AI missing a day; "reach" and "key" pause the match until the player fixes it.
  constructor(kind, message) { super(message); this.kind = kind; }
}
export { Trouble };

// A provider that is busy (too many questions at once, or overloaded) is asked again after a pause, three times.
async function send(url, init = {}, timeout = 30000, local = false) {
  for (let i = 0; ; i++) {
    try { return await sendOnce(url, init, timeout, local); } catch (e) {
      if (e.kind !== 'busy' || i >= 3) throw e.kind === 'busy' ? new Trouble('model', e.message) : e;
      await new Promise((ok) => setTimeout(ok, Math.min(60, e.wait || 5 * 2 ** i) * 1000));
    }
  }
}

async function sendOnce(url, init, timeout, local) {
  const stop = new AbortController();
  const timer = setTimeout(() => stop.abort(), timeout);
  try {
    const r = await fetch(url, { ...init, ...(local ? LOCAL : {}), signal: stop.signal, cache: 'no-store' });
    const text = await r.text();
    let body = null; try { body = JSON.parse(text); } catch { /* not JSON */ }
    if (!r.ok) {
      const said = (body && (body.error?.message || body.error || body.message)) || text.slice(0, 200) || `HTTP ${r.status}`;
      const t = new Trouble(r.status === 401 || r.status === 403 ? 'key' : r.status === 404 && local ? 'reach'
        : [429, 500, 502, 503, 529].includes(r.status) ? 'busy' : 'model', String(said));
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

const bearer = (key) => ({ Authorization: `Bearer ${key}` });
const anthropicHeaders = (key) => ({
  'x-api-key': key, 'anthropic-version': '2023-06-01',
  // Anthropic asks a page that calls it straight from the browser to say so; the key is the player's own
  'anthropic-dangerous-direct-browser-access': 'true',
});

// The models a provider offers this player, for the list on the page.
export async function models(provider, key = '') {
  const P = PROVIDERS[provider];
  if (provider === 'lmstudio') return (await send(`${P.base}/v1/models`, {}, 6000, true)).data.map((m) => m.id).filter((id) => !/embed/i.test(id));
  if (provider === 'ollama') return (await send(`${P.base}/api/tags`, {}, 6000, true)).models.map((m) => m.name).filter((id) => !/embed/i.test(id));
  if (!key) throw new Trouble('key', 'paste your key first');
  const headers = provider === 'anthropic' ? anthropicHeaders(key) : bearer(key);
  const j = await send(`${P.base}/models${provider === 'anthropic' ? '?limit=100' : ''}`, { headers }, 20000);
  let ids = (j.data || j.models || []).map((m) => String(m.id || m.name || '').replace(/^models\//, '')).filter(Boolean);
  if (provider === 'openai') ids = ids.filter((id) => /^(gpt-|o\d|chatgpt)/.test(id) && !/(audio|realtime|transcribe|tts|image|search|embed)/.test(id));
  if (provider === 'google') ids = ids.filter((id) => /^gem/.test(id) && !/(embed|image|tts|audio|live)/.test(id));
  return ids.sort();
}

// One question to the player's AI: the engine's messages in, the AI's raw text out.
// Returns { text, temperature } (the temperature actually sent, or null when the model takes none).
export async function ask(seat, messages, timeout) {
  const { provider, model, key = '' } = seat;
  const P = PROVIDERS[provider];
  if (provider === 'ollama') {
    const j = await send(`${P.base}/api/chat`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model, messages, stream: false, options: { temperature: TEMPERATURE, num_predict: MAX_TOKENS, num_ctx: 16384 } }) }, timeout, true);
    return { text: j.message?.content ?? '', temperature: TEMPERATURE };
  }
  if (provider === 'anthropic') {
    const system = messages.filter((m) => m.role === 'system').map((m) => m.content).join('\n\n');
    const body = { model, max_tokens: MAX_TOKENS, ...(system ? { system } : {}), messages: messages.filter((m) => m.role !== 'system') };
    // Newer Claude models think before they answer and take no temperature: ask for little thinking, so the
    // answer fits in the same cap as every other AI's. Older models refuse the setting: then leave it out.
    if (seat.effort !== false) body.output_config = { effort: 'low' };
    let j;
    try {
      j = await send(`${P.base}/messages`, { method: 'POST', headers: { ...anthropicHeaders(key), 'Content-Type': 'application/json' }, body: JSON.stringify(body) }, timeout);
    } catch (e) {
      if (e.kind === 'model' && body.output_config && /effort|output_config/i.test(e.message)) { seat.effort = false; return ask(seat, messages, timeout); }
      throw e;
    }
    const text = (j.content || []).filter((b) => b.type === 'text').map((b) => b.text).join('');
    if (!text && j.stop_reason === 'refusal') throw new Trouble('model', 'the model declined to answer');
    return { text, temperature: null };
  }
  // LM Studio, OpenAI, Gemini and OpenRouter speak the same chat language
  const url = provider === 'lmstudio' ? `${P.base}/v1/chat/completions` : `${P.base}/chat/completions`;
  const body = { model, messages };
  if (seat.temperature !== false) body.temperature = TEMPERATURE;
  body[provider === 'openai' ? 'max_completion_tokens' : 'max_tokens'] = MAX_TOKENS;
  try {
    const j = await send(url, { method: 'POST', headers: { 'Content-Type': 'application/json', ...(P.local ? {} : bearer(key)) }, body: JSON.stringify(body) }, timeout, P.local);
    return { text: j.choices?.[0]?.message?.content ?? '', temperature: body.temperature ?? null };
  } catch (e) {
    // reasoning models take only their own temperature: ask again without one, and remember
    if (e.kind === 'model' && 'temperature' in body && /temperature/i.test(e.message)) { seat.temperature = false; return ask(seat, messages, timeout); }
    throw e;
  }
}
