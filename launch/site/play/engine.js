// The wargame engine, running in the player's own browser (decision 2026-12-11-play-in-the-browser).
// A module worker: it loads Python (Pyodide, served from this site, ./pyodide/), numpy (the match's dice), and the
// engine's own Python files (./engine.json, written by build.mjs from engine/src and client/wargame_browser.py),
// then answers the play page's calls on one match table. Nothing here talks to any server.
import { loadPyodide } from './pyodide/pyodide.mjs';

let py = null, table = null;

async function boot() {
  const base = new URL('./pyodide/', import.meta.url).href;
  py = await loadPyodide({ indexURL: base, lockFileURL: base + 'pyodide-lock.json', stdout: () => {}, stderr: () => {} });
  await py.loadPackage('numpy', { messageCallback: () => {}, errorCallback: () => {} });
  const files = await (await fetch(new URL('./engine.json', import.meta.url), { cache: 'no-cache' })).json();
  for (const [path, text] of Object.entries(files.files)) {
    const full = '/engine/' + path;
    py.FS.mkdirTree(full.slice(0, full.lastIndexOf('/')));
    py.FS.writeFile(full, text);
  }
  py.runPython("import sys; sys.path.insert(0, '/engine'); import wargame_browser");
  return { engine: files.engine, python: py.version };
}

const calls = {
  boot,
  // a new table; the engine's errors come back as plain sentences
  table: (config) => {
    table?.destroy?.();
    table = py.pyimport('wargame_browser').Table(JSON.stringify(config));
    return { match: table.id };
  },
  join: (body) => JSON.parse(table.join(JSON.stringify(body))),
  start: () => table.start(),            // text: the record at the start
  open_day: () => JSON.parse(table.open_day()),
  // meta: what the page knows about the answer (the model that served it, its thinking, the cap), kept beside it
  answer: (nation, raw, attempt, seconds, meta) => JSON.parse(table.answer(nation, raw ?? null, attempt, seconds ?? null,
    meta ? JSON.stringify(meta) : null)),
  close_day: () => JSON.parse(table.close_day()),
  record: () => table.record(),          // text: the page stores it as it is
};

let queue = Promise.resolve();            // one call at a time, in the order they came
self.onmessage = (e) => {
  const { id, fn, args = [] } = e.data;
  queue = queue.then(async () => {
    try {
      if (!calls[fn]) throw new Error(`no call ${fn}`);
      if (fn !== 'boot' && !py) throw new Error('the engine is not loaded');
      self.postMessage({ id, ok: true, value: await calls[fn](...args) });
    } catch (err) {
      // Python's ValueError arrives as "...ValueError: <the sentence>": keep the sentence
      const m = String(err && err.message || err).trim().split('\n').filter(Boolean);
      const last = m[m.length - 1] || 'the engine failed';
      self.postMessage({ id, ok: false, error: last.replace(/^\w*Error: /, '') });
    }
  });
};
