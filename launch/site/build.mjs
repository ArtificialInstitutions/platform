// Puts together the public site in dist/ from files already in the repository.
// No install and no bundling: the match screen's app.js is built and committed by
// the design side (broadcast/wargame-board, `npm run build`). Run: node build.mjs
import { cpSync, mkdirSync, rmSync, readdirSync, statSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const repo = join(here, '..', '..');
const dist = join(here, 'dist');
const board = join(repo, 'broadcast', 'wargame-board');

// What goes public, and nothing else. Source code, package files and screenshots stay out.
const pages = [
  [join(here, 'home'), dist],                                   // the front page and the 404 page
  [join(board, 'index.html'), join(dist, 'board', 'index.html')], // the match screen
  [join(board, 'app.js'), join(dist, 'board', 'app.js')],
  [join(board, 'fonts'), join(dist, 'board', 'fonts')],           // fonts carry their OFL licences
  [join(board, 'swear.html'), join(dist, 'board', 'swear.html')], // the swearing-in, as a demo when no seat script serves it
  ...['map.js', 'crests.js', 'flags.js'].map((f) => [join(board, 'src', f), join(dist, 'board', 'src', f)]), // the flags the swearing-in draws
  [join(board, 'dev', 'engine-sample-invasion-7.json'), join(dist, 'board', 'dev', 'engine-sample-invasion-7.json')],
  [join(board, 'dev', 'sample-record.json'), join(dist, 'board', 'dev', 'sample-record.json')],
];

rmSync(dist, { recursive: true, force: true });
for (const [from, to] of pages) {
  mkdirSync(dirname(to), { recursive: true });
  cpSync(from, to, { recursive: true });
}

// The Ko-fi link (decision 193) comes from launch/support.json, the one place its address is kept:
// filled in where a page marks it, and left out when the address is empty.
// "Buy me a bunker" is drawn once, in bunker.html, and put where a page marks it with <!--bunker-->.
// The open record's address on Hugging Face (launch/open-data.json), for the counts and the download on /research/.
const hfDataset = JSON.parse(readFileSync(join(repo, 'launch', 'open-data.json'), 'utf8')).huggingface || '';
const kofi = JSON.parse(readFileSync(join(repo, 'launch', 'support.json'), 'utf8')).kofi_url || '';
// <!--bunker:compact--> is the smaller one, for a screen where a match is playing. Its style is bunker.css.
const bunker = readFileSync(join(here, 'bunker.html'), 'utf8').trim();
const compact = (extra = '') => bunker.replace('class="bunker"', `class="bunker compact${extra}"`);
cpSync(join(here, 'bunker.css'), join(dist, 'bunker.css'));
function fill(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) { fill(p); continue; }
    if (!name.endsWith('.html')) continue;
    let html = readFileSync(p, 'utf8').replaceAll('{{hf_dataset}}', hfDataset);
    if (!html.includes('<!--kofi-->')) { writeFileSync(p, html); continue; }
    html = html.replaceAll('<!--bunker:compact-->', compact()).replaceAll('<!--bunker-->', bunker);
    writeFileSync(p, kofi ? html.replaceAll('{{kofi_url}}', kofi) : html.replace(/<!--kofi-->[\s\S]*?<!--\/kofi-->/g, ''));
  }
}
// The stand-alone match screen, /board/, keeps the bunker in a corner while a match plays. It is added here, so the
// match screen's own files (broadcast/wargame-board) stay as the design side wrote them. The copy in /play/room/
// gets none: /play/ has the bunker in its strip.
{
  const p = join(dist, 'board', 'index.html');
  const html = readFileSync(p, 'utf8');
  writeFileSync(p, html.replace('</body>', `<!--kofi--><link rel="stylesheet" href="/bunker.css">\n${compact(' corner').replace('class="bunker', 'style="--bunker-at:4s" class="bunker')}\n<!--/kofi-->\n</body>`));
}
fill(dist);

// Play in the browser (decision 2026-12-11-play-in-the-browser): /play/ runs the wargame in the player's own browser.
// The page and its scripts, Python and numpy (vendor/pyodide, see its README), the engine's Python files in one
// engine.json, and a copy of the swearing-in and the match screen in /play/room/, where the page's service worker
// hands them the match being played.
const play = join(dist, 'play');
cpSync(join(here, 'play'), play, { recursive: true });
fill(play);
cpSync(join(here, 'vendor', 'pyodide'), join(play, 'pyodide'), { recursive: true, filter: (f) => !f.endsWith('README.md') });
const room = join(play, 'room');
for (const f of ['index.html', 'app.js', 'swear.html', 'fonts', 'src/map.js', 'src/crests.js', 'src/flags.js']) {
  mkdirSync(dirname(join(room, f)), { recursive: true });
  cpSync(join(board, f), join(room, f), { recursive: true });
}
const engineFiles = {
  'world_engine/__init__.py': '',      // the wargame needs only rng and wargame, not the 48-year world the package loads
  'world_engine/rng.py': null,
  ...Object.fromEntries(['__init__.py', 'data.py', 'house.py', 'match.py', 'rules.py', 'map-1.json']
    .map((f) => [`world_engine/wargame/${f}`, null])),
};
const sources = {};
for (const [path, text] of Object.entries(engineFiles)) sources[path] = text ?? readFileSync(join(repo, 'engine', 'src', path), 'utf8');
sources['wargame_browser.py'] = readFileSync(join(repo, 'client', 'wargame_browser.py'), 'utf8');
const format = /^FORMAT = "([^"]+)"/m.exec(sources['world_engine/wargame/match.py'])?.[1] || '';
writeFileSync(join(play, 'engine.json'), JSON.stringify({ engine: format, files: sources }));
console.log(`dist/play/: the wargame in the browser (${format})`);

// The shared table's server (docs/specs/match-server.md): the rented server takes its files from here every
// 10 minutes (engine/deploy/tables/update.py), so a merge to main reaches it with no key and no login.
const tables = join(dist, 'tables');
const deploy = join(repo, 'engine', 'deploy', 'tables');
mkdirSync(tables, { recursive: true });
const serverFiles = { ...sources };
delete serverFiles['wargame_browser.py'];
serverFiles['world_engine/wargame/server.py'] = readFileSync(join(repo, 'engine', 'src', 'world_engine', 'wargame', 'server.py'), 'utf8');
for (const f of ['tables.py', 'update.py']) serverFiles[f] = readFileSync(join(deploy, f), 'utf8');
writeFileSync(join(tables, 'server.json'), JSON.stringify({ engine: format, files: serverFiles }));
cpSync(join(deploy, 'update.py'), join(tables, 'update.py'));
cpSync(join(deploy, 'setup.sh'), join(tables, 'setup.sh'));
console.log(`dist/tables/: the shared table's server files (${format})`);

// Security headers for every page (decision 2026-12-13-no-pasted-keys), written to dist/_headers, which Cloudflare
// reads and does not serve. The content security policy lets a page run only this site's own scripts (and the few
// inline ones, by their exact hash), so text from a match record or an AI can never run as code here. Pages may
// connect anywhere (connect-src): /play/ must reach the player's own model server at any address on their computer or
// network, and OpenRouter. Nothing here may be framed by another site.
{
  const hashes = new Set();
  (function walk(dir) {
    for (const name of readdirSync(dir)) {
      const p = join(dir, name);
      if (statSync(p).isDirectory()) { walk(p); continue; }
      if (!name.endsWith('.html')) continue;
      for (const m of readFileSync(p, 'utf8').matchAll(/<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)<\/script>/g)) {
        if (/type="(application\/(ld\+)?json)"/.test(m[1])) continue;
        hashes.add(`'sha256-${createHash('sha256').update(m[2]).digest('base64')}'`);
      }
    }
  })(dist);
  const csp = ["default-src 'self'", `script-src 'self' 'wasm-unsafe-eval' ${[...hashes].sort().join(' ')}`,
    "style-src 'self' 'unsafe-inline'", "img-src 'self' data: blob:", "font-src 'self'", "connect-src 'self' https: http:",
    "frame-src 'self'", "worker-src 'self'", "object-src 'none'", "base-uri 'self'", "form-action 'self'", "frame-ancestors 'self'"].join('; ');
  const headers = ['/*', `  Content-Security-Policy: ${csp}`, '  X-Content-Type-Options: nosniff',
    '  Referrer-Policy: strict-origin-when-cross-origin', '  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()',
    '  Strict-Transport-Security: max-age=31536000', '  Cross-Origin-Opener-Policy: same-origin', ''];
  if (headers.some((l) => l.length > 2000)) throw new Error('a line of _headers is over 2,000 characters');
  writeFileSync(join(dist, '_headers'), headers.join('\n'));
  console.log(`dist/_headers: security headers, ${hashes.size} inline scripts allowed by hash`);
}

// Cloudflare serves at most 25 MiB per file: stop the build rather than fail the deploy.
const LIMIT = 25 * 1024 * 1024;
let files = 0, bytes = 0;
(function walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name), s = statSync(p);
    if (s.isDirectory()) { walk(p); continue; }
    if (s.size > LIMIT) throw new Error(`${p} is over 25 MiB`);
    files++; bytes += s.size;
  }
})(dist);
console.log(`dist/: ${files} files, ${(bytes / 1e6).toFixed(1)} MB`);
