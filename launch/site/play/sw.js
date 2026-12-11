// The play page's service worker (decision 2026-12-11-play-in-the-browser). The match is played in the page, in this
// browser; the swearing-in and the match screen in /play/room/ are the same pages a match server serves, and ask for
// the same addresses. This worker answers them from the page instead of a server:
//   room/live/<match>.json    the record so far (the page stores it after every day, in this browser's storage)
//   room/seat.json?key=<m>    the seat the swearing-in is for
//   room/join (POST)          the swearing-in: passed to the play page that holds the match, which answers
// Everything else goes to the site as usual.
const STORE = 'ai-play';

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));

const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });

async function stored(path) {
  const hit = await (await caches.open(STORE)).match(path);
  return hit ? new Response(hit.body, { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } })
    : json({ error: 'no such match in this browser' }, 404);
}

async function join(request) {
  const body = await request.json().catch(() => ({}));
  const pages = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
  const answers = pages.filter((c) => /\/play\/(index\.html)?$/.test(new URL(c.url).pathname)).map((c) => new Promise((ok) => {
    const ch = new MessageChannel();
    ch.port1.onmessage = (e) => ok(e.data);
    c.postMessage({ type: 'join', body }, [ch.port2]);
  }));
  // only the page that holds this match answers; give up after 30 seconds
  const got = await Promise.race([Promise.any(answers.map((a) => a.then((r) => r || Promise.reject()))).catch(() => null),
    new Promise((ok) => setTimeout(() => ok(null), 30000))]);
  return got ? json(got.body, got.status) : json({ error: 'the play page that holds this match is closed' }, 410);
}

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  const m = /\/play\/room\/(live\/[\w-]+\.json|seat\.json|join)$/.exec(url.pathname);
  if (!m) return;
  if (m[1] === 'join' && e.request.method === 'POST') e.respondWith(join(e.request));
  else if (m[1] === 'seat.json') e.respondWith(stored(`/play/room/live/${(url.searchParams.get('key') || '').replace(/[^\w-]/g, '')}.seat.json`));
  else if (e.request.method === 'GET') e.respondWith(stored(url.pathname));
});
