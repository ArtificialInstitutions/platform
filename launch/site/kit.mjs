// The war room at home (decision 2026-12-11-play-at-home): what a player downloads to play the wargame on their own computer.
// build.mjs calls it after the site is put together. It writes into dist/play/:
//   home-kit.tar.gz  the game's files and nothing else (about 1 MB), laid out as in the repository
//   install.sh       the one command on the site: curl -fsSL <site>/play/install.sh | bash
// No install and no dependencies: the tar file is written here with Node's own gzip.
import { cpSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync } from 'node:zlib';

// What the game needs at home: the launcher, the seat and the model connector, the wargame's engine (it needs
// world_engine.rng and world_engine.wargame only; client/home.py loads them without the 48-year world), and the
// pages: the start page, the swearing-in and the match screen with its fonts and flags.
const FILES = [
  'Play at home.command',
  'client/home.py', 'client/wargame_seat.py', 'client/govern.py',
  'engine/src/world_engine/rng.py', 'engine/src/world_engine/wargame',
  'broadcast/wargame-board/play.html', 'broadcast/wargame-board/swear.html', 'broadcast/wargame-board/index.html',
  'broadcast/wargame-board/app.js', 'broadcast/wargame-board/fonts',
  'broadcast/wargame-board/src/flags.js', 'broadcast/wargame-board/src/crests.js', 'broadcast/wargame-board/src/map.js',
];
const SKIP = /(__pycache__|\.pyc$|\.DS_Store$)/;
const RUNS = new Set(['Play at home.command']);       // files that keep the "may run" mark

function walk(repo, rel, out) {
  const p = join(repo, rel);
  if (SKIP.test(rel)) return;
  if (statSync(p).isDirectory()) {
    for (const name of readdirSync(p).sort()) walk(repo, `${rel}/${name}`, out);
  } else out.push(rel);
}

function octal(n, width) { return n.toString(8).padStart(width - 1, '0') + '\0'; }

function header(name, size, mode, mtime) {
  const h = Buffer.alloc(512);
  let prefix = '';
  if (Buffer.byteLength(name) > 100) {                  // ustar: a long path is split at a slash
    const cut = name.lastIndexOf('/', 155);
    prefix = name.slice(0, cut); name = name.slice(cut + 1);
  }
  h.write(name, 0, 100, 'utf8');
  h.write(octal(mode, 8), 100); h.write(octal(0, 8), 108); h.write(octal(0, 8), 116);
  h.write(octal(size, 12), 124); h.write(octal(mtime, 12), 136);
  h.write('        ', 148);                              // the checksum counts itself as spaces
  h.write('0', 156); h.write('ustar\0', 257); h.write('00', 263);
  h.write(prefix, 345, 155, 'utf8');
  let sum = 0;
  for (const b of h) sum += b;
  h.write(octal(sum, 7) + ' ', 148);
  return h;
}

export function buildKit(repo, dist) {
  const files = [];
  for (const f of FILES) walk(repo, f, files);
  const mtime = Math.floor(Date.now() / 1000);
  const parts = [];
  let bytes = 0;
  for (const f of files) {
    const body = readFileSync(join(repo, f));
    parts.push(header(f, body.length, RUNS.has(f) ? 0o755 : 0o644, mtime), body, Buffer.alloc((512 - (body.length % 512)) % 512));
    bytes += body.length;
  }
  parts.push(Buffer.alloc(1024));
  const out = join(dist, 'play');
  mkdirSync(out, { recursive: true });
  const kit = gzipSync(Buffer.concat(parts), { level: 9 });
  writeFileSync(join(out, 'home-kit.tar.gz'), kit);
  cpSync(join(dirname(fileURLToPath(import.meta.url)), 'play', 'install.sh'), join(out, 'install.sh'));
  console.log(`play/home-kit.tar.gz: ${files.length} files, ${(bytes / 1e6).toFixed(1)} MB, ${(kit.length / 1e6).toFixed(1)} MB packed`);
  return relative(dist, join(out, 'home-kit.tar.gz'));
}
