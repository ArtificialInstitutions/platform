// Puts together the public site in dist/ from files already in the repository.
// No install and no bundling: the match screen's app.js is built and committed by
// the design side (broadcast/wargame-board, `npm run build`). Run: node build.mjs
import { cpSync, mkdirSync, rmSync, readdirSync, statSync } from 'node:fs';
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
  [join(board, 'dev', 'engine-sample-invasion-7.json'), join(dist, 'board', 'dev', 'engine-sample-invasion-7.json')],
  [join(board, 'dev', 'sample-record.json'), join(dist, 'board', 'dev', 'sample-record.json')],
];

rmSync(dist, { recursive: true, force: true });
for (const [from, to] of pages) {
  mkdirSync(dirname(to), { recursive: true });
  cpSync(from, to, { recursive: true });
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

// The war room at home (decision 200): the kit a player downloads, and its one-line installer, in dist/play/.
const { buildKit } = await import('./kit.mjs');
buildKit(repo, dist);
