// Tests of play/ai.js, the page's link to the player's AI, against small fake model servers on this computer.
// Run: node --test launch/site/tests/ai.test.mjs   (Node 20 or later, nothing to install)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { about, addressSpace, ask, bases, LONG_TOKENS, MAX_TOKENS, models, split } from '../play/ai.js';

const ANSWER = '{"actions": [{"action": "wait"}], "statement": "We hold."}';

// A fake server: routes maps "METHOD path" to (body, request) => [status, json]. It records what it was sent.
async function serve(routes) {
  const seen = [];
  const server = http.createServer((req, res) => {
    let text = '';
    req.on('data', (c) => { text += c; });
    req.on('end', () => {
      const body = text ? JSON.parse(text) : null;
      seen.push({ method: req.method, url: req.url, body, headers: req.headers });
      const route = routes[`${req.method} ${req.url}`];
      const [status, json] = route ? route(body, req) : [404, { error: 'not found' }];
      res.writeHead(status, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(json));
    });
  });
  await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
  const url = `http://127.0.0.1:${server.address().port}`;
  return { url, seen, close: () => new Promise((ok) => server.close(ok)) };
}
const reply = (content, extra = {}, finish = 'stop') => [200, { model: 'served-model', choices: [{ message: { content, ...extra }, finish_reason: finish }] }];

test('thinking is taken out of the answer, in every form servers use', () => {
  assert.deepEqual(split(`<think>Redland is weak.</think>\n${ANSWER}`), { said: ANSWER, thought: 'Redland is weak.' });
  assert.deepEqual(split(`Redland is weak.</think>${ANSWER}`), { said: ANSWER, thought: 'Redland is weak.' });  // opened by the template
  assert.deepEqual(split(`<THINKING>a</THINKING>${ANSWER}`), { said: ANSWER, thought: 'a' });
  assert.deepEqual(split(`[THINK]b[/THINK]${ANSWER}`), { said: ANSWER, thought: 'b' });
  assert.deepEqual(split('<think>ran out of room {"actions"'), { said: '', thought: 'ran out of room {"actions"' });
  const harmony = `<|channel|>analysis<|message|>Think first.<|end|><|start|>assistant<|channel|>final<|message|>${ANSWER}<|return|>`;
  assert.equal(split(harmony).said, ANSWER);
  assert.match(split(harmony).thought, /Think first/);
  assert.equal(split(`${ANSWER}<|im_end|>`).said, ANSWER);
  assert.deepEqual(split(ANSWER), { said: ANSWER, thought: '' });
});

test('a typed address becomes the addresses to try', () => {
  assert.deepEqual(bases('localhost:8080'), ['http://localhost:8080/v1', 'http://localhost:8080']);
  assert.deepEqual(bases('http://localhost:1337/v1/'), ['http://localhost:1337/v1']);
  assert.deepEqual(bases('https://api.example.com/v1/chat/completions'), ['https://api.example.com/v1']);
  assert.deepEqual(bases('api.example.com/openai/v1'), ['https://api.example.com/openai/v1']);
  assert.deepEqual(bases('192.168.1.20:8080'), ['http://192.168.1.20:8080/v1', 'http://192.168.1.20:8080']);
  assert.deepEqual(bases(''), []);
});

test('where an address is: this computer, the home network, or the internet', () => {
  assert.equal(addressSpace('http://localhost:8080/v1'), 'loopback');
  assert.equal(addressSpace('http://127.0.0.1:5001'), 'loopback');
  assert.equal(addressSpace('http://192.168.1.20:8080'), 'local');
  assert.equal(addressSpace('http://gpu-box.local:8000'), 'local');
  assert.equal(addressSpace('http://10.0.0.5:8000'), 'local');
  assert.equal(addressSpace('https://api.together.xyz/v1'), null);
  assert.equal(about({ provider: 'custom', base: 'http://192.168.1.20:8080/v1' }).local, true);
  assert.equal(about({ provider: 'custom', base: 'https://api.example.com/v1' }).local, false);
});

test('any server: the address is found with or without /v1, the models listed, the answer read', async () => {
  const s = await serve({
    'GET /v1/models': () => [200, { object: 'list', data: [{ id: 'qwen3-30b-a3b', owned_by: 'llamacpp' }, { id: 'nomic-embed-text', owned_by: 'llamacpp' }] }],
    'POST /v1/chat/completions': () => reply(`<think>They will not attack.</think>${ANSWER}`),
  });
  try {
    const seat = { provider: 'custom', typed: s.url.replace('http://', '') };
    assert.deepEqual(await models(seat), ['qwen3-30b-a3b']);        // the embedding model is left out
    assert.equal(seat.base, `${s.url}/v1`);
    seat.model = 'qwen3-30b-a3b';
    const got = await ask(seat, [{ role: 'user', content: 'go' }], 5000);
    assert.equal(got.text, ANSWER);
    assert.equal(got.meta.thinking, 'They will not attack.');
    assert.equal(got.meta.server, 'llamacpp');
    assert.equal(got.meta.served_by, 'served-model');
    const sent = s.seen.at(-1).body;
    assert.equal(sent.max_tokens, MAX_TOKENS);
    assert.equal(sent.temperature, 0.7);
    assert.ok(!('reasoning_effort' in sent));                      // nothing a small server might refuse
  } finally { await s.close(); }
});

test('a server with a key, and one with no list of models', async () => {
  const s = await serve({
    'GET /v1/models': (_, req) => (req.headers.authorization === 'Bearer sk-local' ? [200, { data: [{ id: 'm' }] }] : [401, { error: 'bad key' }]),
  });
  try {
    await assert.rejects(models({ provider: 'custom', typed: s.url }), (e) => e.kind === 'key');
    assert.deepEqual(await models({ provider: 'custom', typed: s.url, key: 'sk-local' }), ['m']);
  } finally { await s.close(); }
  const bare = await serve({});
  try {
    await assert.rejects(models({ provider: 'custom', typed: `${bare.url}/v1` }), (e) => e.status === 404);
  } finally { await bare.close(); }
});

test('a model that thinks until it runs out of room is asked again with room to think, once for the match', async () => {
  const s = await serve({
    'POST /v1/chat/completions': (b) => (b.max_tokens < LONG_TOKENS
      ? reply('', { reasoning_content: 'Long thought…' }, 'length')
      : reply(ANSWER, { reasoning_content: 'Long thought, finished.' })),
  });
  try {
    const seat = { provider: 'custom', base: `${s.url}/v1`, model: 'deepseek-r1' };
    const got = await ask(seat, [{ role: 'user', content: 'go' }], 5000);
    assert.equal(got.text, ANSWER);
    assert.equal(seat.room, LONG_TOKENS);
    assert.equal(got.meta.max_tokens, LONG_TOKENS);
    assert.equal(s.seen.length, 2);
    await ask(seat, [{ role: 'user', content: 'go' }], 5000);
    assert.equal(s.seen.length, 3);                                 // the room is remembered: one question
  } finally { await s.close(); }
});

test('a model that does not think keeps the usual cap, even when it runs long', async () => {
  const s = await serve({ 'POST /v1/chat/completions': () => reply('{"actions": [', {}, 'length') });
  try {
    const seat = { provider: 'custom', base: `${s.url}/v1`, model: 'small' };
    const got = await ask(seat, [{ role: 'user', content: 'go' }], 5000);
    assert.equal(got.text, '{"actions": [');
    assert.equal(seat.room, undefined);
    assert.equal(s.seen.length, 1);
  } finally { await s.close(); }
});

test('a server that refuses a temperature is asked again without one, and remembers', async () => {
  const s = await serve({
    'POST /v1/chat/completions': (b) => ('temperature' in b ? [400, { error: { message: "Unsupported value: 'temperature'" } }] : reply(ANSWER)),
  });
  try {
    const seat = { provider: 'custom', base: `${s.url}/v1`, model: 'o-like' };
    const got = await ask(seat, [{ role: 'user', content: 'go' }], 5000);
    assert.equal(got.text, ANSWER);
    assert.equal(got.temperature, null);
    assert.equal(seat.temperature, false);
  } finally { await s.close(); }
});

test('message content sent as parts is read as one text', async () => {
  const s = await serve({ 'POST /v1/chat/completions': () => reply([{ type: 'text', text: '{"actions": []' }, { type: 'text', text: '}' }]) });
  try {
    const got = await ask({ provider: 'custom', base: `${s.url}/v1`, model: 'x' }, [{ role: 'user', content: 'go' }], 5000);
    assert.equal(got.text, '{"actions": []}');
  } finally { await s.close(); }
});

// ---------- no pasted keys (decision 2026-12-13-no-pasted-keys) ----------
test('the OpenRouter sign-in uses PKCE S256 (RFC 7636 example) and suggests a limit and an expiry', async () => {
  const { challengeOf, signInUrl } = await import('../play/ai.js');
  assert.equal(await challengeOf('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk'), 'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM');
  const u = new URL(await signInUrl('https://artificialinstitutions.org/play/', 'dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk', 'st'));
  assert.equal(u.origin + u.pathname, 'https://openrouter.ai/auth');
  assert.equal(u.searchParams.get('code_challenge_method'), 'S256');
  assert.equal(u.searchParams.get('callback_url'), 'https://artificialinstitutions.org/play/');
  assert.equal(u.searchParams.get('state'), 'st');
  assert.ok(Number(u.searchParams.get('limit')) > 0);
  assert.equal(u.searchParams.get('expiration'), '1-day');
});

test('no hosted provider takes a typed key: only OpenRouter, by sign-in', async () => {
  const { PROVIDERS } = await import('../play/ai.js');
  const hosted = Object.entries(PROVIDERS).filter(([, p]) => !p.local && !p.custom).map(([k]) => k);
  assert.deepEqual(hosted, ['openrouter']);
  assert.ok(PROVIDERS.openrouter.signin);
});

test('a typed key goes only to a server on this computer or network', async () => {
  const { keyFor } = await import('../play/ai.js');
  const seat = { provider: 'custom', key: 'k' };
  assert.equal(keyFor(seat, 'http://localhost:8080/v1'), 'k');
  assert.equal(keyFor(seat, 'http://192.168.1.20:8080/v1'), 'k');
  assert.equal(keyFor(seat, 'https://api.example.com/v1'), '');
  assert.equal(keyFor({ provider: 'openrouter', key: 'or' }, 'https://openrouter.ai/api/v1'), 'or');
});
