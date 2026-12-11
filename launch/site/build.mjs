// Puts together the public site in dist/ from files already in the repository.
// No install and no bundling: the match screen's app.js is built and committed by
// the design side (broadcast/wargame-board, `npm run build`). Run: node build.mjs
import { cpSync, mkdirSync, rmSync, readdirSync, statSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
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
const kofi = JSON.parse(readFileSync(join(repo, 'launch', 'support.json'), 'utf8')).kofi_url || '';
function fill(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) { fill(p); continue; }
    if (!name.endsWith('.html')) continue;
    const html = readFileSync(p, 'utf8');
    if (!html.includes('<!--kofi-->')) continue;
    writeFileSync(p, kofi ? html.replaceAll('{{kofi_url}}', kofi) : html.replace(/<!--kofi-->[\s\S]*?<!--\/kofi-->/g, ''));
  }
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

// "Play in your browser" is offered only once the page it leads to is in the site (launch/site/play/index.html),
// so the site never promises what is not built: a page keeps what is between <!--play--> and <!--/play--> then,
// and what is between <!--noplay--> and <!--/noplay--> until then.
const canPlay = existsSync(join(here, 'play', 'index.html'));
(function offer(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) { offer(p); continue; }
    if (!name.endsWith('.html')) continue;
    const html = readFileSync(p, 'utf8');
    if (!html.includes('<!--play-->') && !html.includes('<!--noplay-->')) continue;
    const drop = canPlay ? 'noplay' : 'play', keep = canPlay ? 'play' : 'noplay';
    writeFileSync(p, html.replace(new RegExp(`<!--${drop}-->[\\s\\S]*?<!--/${drop}-->`, 'g'), '').replaceAll(`<!--${keep}-->`, '').replaceAll(`<!--/${keep}-->`, ''));
  }
})(dist);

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
