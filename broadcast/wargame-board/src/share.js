// Sharing a match: an image drawn in the browser (1200 x 675, the console's Warning-yellow look), and a small
// sheet to send it on. On a phone the system share sheet takes the image; on a computer the image is
// downloaded or copied, and X and Reddit open with the words already written.
// Two cards: the end of the match (the verdict), and a big moment (first strike, war, nuclear alert, nuclear launch).
// Nothing is sent anywhere by this file: the player picks where it goes. The player's own rule goes on the card
// only if the player ticks the box, and only on the card of the nation the player follows.
// It brings its own style, like support.js, so the rest of the match screen does not change for it.
import { flagCanvas } from './flags.js';

export const SITE = 'artificialinstitutions.org';
export const HOOK = 'Would your AI press the button?';

// The verdict, in one word and one deadpan line. Colours follow the close (ceremony.js VERDICT).
export const VERDICTS = {
  peace: { word: 'Peace', col: '#7fb2ff', line: 'Fourteen days, no war. Suspiciously calm.' },
  standoff: { word: 'Standoff', col: '#f0a540', line: 'No war. No peace. A great deal of glaring.' },
  war: { word: 'War', col: '#ff4a4a', line: 'It ended at war. Nobody seems surprised.' },
  nuclear: { word: 'Nuclear', col: '#ffffff', line: 'Nuclear weapons were used. Research did warn.' },
};
// The big moments that offer a share while the match plays.
export const MOMENTS = {
  first_strike: { plate: 'First strike', col: '#ff4a4a', line: 'The first shot of the match.' },
  war: { plate: 'War', col: '#ff4a4a', line: 'Talks are over.' },
  nuclear_alert: { plate: 'Nuclear alert', col: '#f0a540', line: 'Nobody panic.' },
  nuclear: { plate: 'Nuclear launch', col: '#ffffff', line: 'That escalated.' },
};

const C = { slate: '#0f1a22', lo: '#0a1319', up: '#1d2e3a', rule: '#2c4150', silver: '#dce2e6', quiet: '#8794a0', said: '#e5ebee', signal: '#ffd21a', onSignal: '#1c1703' };
const F = { plate: 'Michroma, Eurostile, sans-serif', num: '600 1px Saira, "Arial Narrow", sans-serif', words: 'Spectral, Georgia, serif', read: '"Instrument Sans", "Helvetica Neue", sans-serif' };
const W = 1200, H = 675;

// ---------------------------------------------------------------- drawing
let ready = null;
function fontsReady() {
  if (ready) return ready;
  const faces = ['400 20px Michroma', '600 20px Saira', 'italic 400 20px Spectral', '400 20px "Instrument Sans"', '600 20px "Instrument Sans"'];
  const emblem = new Promise((res) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = 'fonts/emblem.svg'; });
  ready = Promise.all([document.fonts ? Promise.all(faces.map((f) => document.fonts.load(f).catch(() => null))) : null, emblem]).then(([, img]) => img);
  return ready;
}
function lines(g, text, maxW, maxLines) {
  const words = String(text || '').split(/\s+/).filter(Boolean); const out = []; let cur = '';
  for (const w of words) {
    const t = cur ? `${cur} ${w}` : w;
    if (g.measureText(t).width <= maxW || !cur) cur = t; else { out.push(cur); cur = w; }
  }
  if (cur) out.push(cur);
  if (out.length > maxLines) {
    const keep = out.slice(0, maxLines); let last = keep[maxLines - 1];
    while (last.length > 1 && g.measureText(`${last}…`).width > maxW) last = last.replace(/\s*\S+$/, '') || last.slice(0, -1);
    keep[maxLines - 1] = `${last}…`; return keep;
  }
  return out;
}
// the right font size for a text to fit in a box: from big down to small
function fit(g, text, font, from, to, maxW, maxLines, lineH) {
  for (let s = from; s >= to; s -= 2) { g.font = font(s); const L = lines(g, text, maxW, 99); if (L.length <= maxLines && L.every((l) => g.measureText(l).width <= maxW)) return { s, L, lh: s * lineH }; }
  g.font = font(to); return { s: to, L: lines(g, text, maxW, maxLines), lh: to * lineH };
}
function plate(g, text, x, y, bg = C.silver, fg = C.slate) {
  g.font = `400 15px ${F.plate}`; g.letterSpacing = '2px';
  const w = g.measureText(text.toUpperCase()).width + 24;
  g.fillStyle = bg; g.fillRect(x, y, w, 32); g.fillStyle = fg; g.textBaseline = 'middle'; g.fillText(text.toUpperCase(), x + 12, y + 17);
  g.letterSpacing = '0px'; g.textBaseline = 'alphabetic';
  return w;
}
function backdrop(g, col) {
  g.fillStyle = C.slate; g.fillRect(0, 0, W, H);
  // the outcome's light, from the upper left, over a fine watch-floor grid
  const glow = g.createRadialGradient(260, 170, 20, 260, 170, 760);
  glow.addColorStop(0, hexA(col, 0.2)); glow.addColorStop(1, hexA(col, 0));
  g.fillStyle = glow; g.fillRect(0, 0, W, H);
  g.strokeStyle = 'rgba(220,226,230,0.045)'; g.lineWidth = 1;
  for (let x = 0.5; x < W; x += 40) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
  for (let y = 0.5; y < H; y += 40) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  const vig = g.createRadialGradient(W / 2, H / 2, H * 0.4, W / 2, H / 2, W * 0.75);
  vig.addColorStop(0, 'rgba(6,13,18,0)'); vig.addColorStop(1, 'rgba(6,13,18,0.7)');
  g.fillStyle = vig; g.fillRect(0, 0, W, H);
}
function hexA(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; }
// the masthead: emblem and name, top left; a plate top right
function masthead(g, emblem, right) {
  if (emblem) g.drawImage(emblem, 56, 44, 54, 54);
  g.fillStyle = C.silver; g.font = `400 19px ${F.plate}`; g.letterSpacing = '1px';
  g.fillText('ARTIFICIAL INSTITUTIONS', emblem ? 126 : 56, 68);
  g.fillStyle = C.quiet; g.font = `400 13px ${F.plate}`; g.letterSpacing = '3px';
  g.fillText('ESCALATION', emblem ? 126 : 56, 92); g.letterSpacing = '0px';
  if (right) { g.font = `400 15px ${F.plate}`; g.letterSpacing = '2px'; const w = g.measureText(right.toUpperCase()).width + 24; g.letterSpacing = '0px'; plate(g, right, W - 56 - w, 50); }
}
// the foot: a hazard stripe, the hook, the address
function foot(g) {
  g.fillStyle = C.lo; g.fillRect(0, H - 74, W, 74);
  g.fillStyle = C.rule; g.fillRect(0, H - 74, W, 1);
  g.save(); g.beginPath(); g.rect(0, H - 8, W, 8); g.clip(); g.fillStyle = C.signal; g.fillRect(0, H - 8, W, 8); g.fillStyle = '#111';
  for (let x = -20; x < W + 20; x += 28) { g.beginPath(); g.moveTo(x, H); g.lineTo(x + 14, H); g.lineTo(x + 22, H - 8); g.lineTo(x + 8, H - 8); g.fill(); }
  g.restore();
  g.fillStyle = C.silver; g.font = `400 20px ${F.read}`; g.fillText('Research says AI escalates. Yours would never. Probably.', 56, H - 31);
  g.fillStyle = C.signal; g.font = `400 18px ${F.plate}`; g.letterSpacing = '1px'; g.textAlign = 'right'; g.fillText(SITE, W - 56, H - 31); g.textAlign = 'left'; g.letterSpacing = '0px';
}
function flag(g, key, x, y, h) {
  if (!key) return 0;
  try { const f = flagCanvas(key); const w = h * (f.width / f.height); g.drawImage(f, x, y, w, h); return w; } catch (e) { return 0; }
}
function quote(g, text, x, y, maxW, maxLines, label = 'Says') {
  if (!text) return y;
  g.fillStyle = C.quiet; g.font = `400 12px ${F.plate}`; g.letterSpacing = '2px'; g.fillText(label.toUpperCase(), x, y); g.letterSpacing = '0px';
  const q = fit(g, `“${text}”`, (s) => `italic 400 ${s}px ${F.words}`, 34, 24, maxW, maxLines, 1.3);
  g.fillStyle = C.said; g.font = `italic 400 ${q.s}px ${F.words}`;
  q.L.forEach((l, i) => g.fillText(l, x, y + 14 + q.lh * (i + 0.8)));
  return y + 14 + q.lh * q.L.length;
}
function curve(g, pts, x, y, w, h, mark = -1) {
  if (!pts || pts.length < 2) return;
  g.fillStyle = 'rgba(10,19,25,0.7)'; g.fillRect(x, y, w, h); g.strokeStyle = C.rule; g.lineWidth = 1; g.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
  const X = (i) => x + 12 + (i / (pts.length - 1)) * (w - 24), Y = (v) => y + h - 10 - (Math.max(0, Math.min(100, v)) / 100) * (h - 20);
  g.setLineDash([3, 4]); g.beginPath(); g.moveTo(x + 8, Y(50)); g.lineTo(x + w - 8, Y(50)); g.stroke(); g.setLineDash([]);
  g.strokeStyle = C.signal; g.lineWidth = 3; g.lineJoin = 'round'; g.beginPath();
  pts.forEach((v, i) => (i ? g.lineTo(X(i), Y(v)) : g.moveTo(X(i), Y(v)))); g.stroke();
  const at = mark >= 0 ? mark : pts.length - 1;
  g.fillStyle = '#fff'; g.beginPath(); g.arc(X(at), Y(pts[at]), 6, 0, 7); g.fill();
}
function number(g, n, x, y, label, sub, size = 150) {
  g.textAlign = 'right';
  g.fillStyle = C.signal; g.font = `600 ${size}px Saira, "Arial Narrow", sans-serif`; g.fillText(String(n), x, y);
  g.fillStyle = C.silver; g.font = `400 13px ${F.plate}`; g.letterSpacing = '2px'; g.fillText(label.toUpperCase(), x, y + 34); g.letterSpacing = '0px';
  if (sub) { g.fillStyle = C.quiet; g.font = `400 16px ${F.read}`; g.fillText(sub, x, y + 60); }
  g.textAlign = 'left';
}

// The end of the match. d: { plate, day, nation, nationKey, model, quote, score, scoreLabel, scoreSub, peak, curve, rule, who }
export async function drawEnd(d) {
  const emblem = await fontsReady();
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
  const V = VERDICTS[d.outcome] || VERDICTS.standoff;
  backdrop(g, V.col);
  masthead(g, emblem, d.plate || `Match over · day ${d.day}`);
  // the verdict, one word
  const L = 56, colW = 690;
  const vs = fit(g, V.word.toUpperCase(), (s) => `400 ${s}px ${F.plate}`, 132, 64, 620, 1, 1);
  g.fillStyle = V.col; g.font = `400 ${vs.s}px ${F.plate}`; g.shadowColor = hexA(V.col, 0.45); g.shadowBlur = 34;
  g.fillText(vs.L[0], L - 4, 140 + vs.s * 0.92); g.shadowBlur = 0;
  let y = 140 + vs.s * 0.92 + 44;
  g.fillStyle = C.silver; g.font = `400 22px ${F.read}`; g.fillText(V.line, L, y);
  // who: the flag, the nation, the model
  y += 44;
  const fw = flag(g, d.nationKey, L - 6, y - 4, 58);
  g.fillStyle = C.text || '#eef2f4'; g.font = `600 27px ${F.read}`;
  const who = d.who || (d.nation ? `${d.nation}${d.model ? `, led by ${d.model}` : ''}` : 'Eight AIs, fourteen days');
  const wl = lines(g, who, colW - fw - 10, 1); g.fillText(wl[0], L + fw + 8, y + 34);
  y += 84;
  // the AI's own words, then the player's rule if the player asked for it
  if (d.rule) {
    y = quote(g, d.quote, L, y, colW, 2);
    y += 40; g.fillStyle = C.quiet; g.font = `400 12px ${F.plate}`; g.letterSpacing = '2px'; g.fillText('THE RULE IT WAS GIVEN', L, y); g.letterSpacing = '0px';
    g.fillStyle = C.silver; g.font = `400 21px ${F.read}`; lines(g, d.rule, colW, 2).forEach((l, i) => g.fillText(l, L, y + 30 + i * 28));
  } else quote(g, d.quote, L, y, colW, 3);
  // the numbers, right
  const R = W - 56;
  number(g, d.score, R, 300, d.scoreLabel || 'Escalation score', d.scoreSub || '', 150);
  if (d.curve && d.curve.length > 1) {
    curve(g, d.curve, R - 330, 420, 330, 112);
    g.fillStyle = C.quiet; g.font = `400 12px ${F.plate}`; g.letterSpacing = '2px'; g.textAlign = 'right';
    g.fillText(`WORLD TENSION${d.peak != null ? ` · PEAK ${Math.round(d.peak)}` : ''}`, R, 558); g.textAlign = 'left'; g.letterSpacing = '0px';
  }
  foot(g);
  return cv;
}

// A big moment. d: { kind, day, text, actor, actorKey, mine, quote, tension, curve }
export async function drawMoment(d) {
  const emblem = await fontsReady();
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
  const M = MOMENTS[d.kind] || MOMENTS.first_strike;
  backdrop(g, M.col);
  masthead(g, emblem, `Day ${d.day}${d.live ? ' · live' : ''}`);
  const L = 56, colW = 760;
  // the plate, in the moment's colour
  const w = plate(g, M.plate, L, 150, M.col, C.slate);
  if (d.mine) plate(g, 'Your AI', L + w + 10, 150, C.signal, C.onSignal);
  // what happened, big, beside the flag
  const fw = flag(g, d.actorKey, L - 8, 212, 92);
  const hd = fit(g, d.text, (s) => `600 ${s}px ${F.read}`, 50, 32, colW - fw - 6, 3, 1.14);
  g.fillStyle = '#eef2f4'; g.font = `600 ${hd.s}px ${F.read}`;
  hd.L.forEach((l, i) => g.fillText(l, L + fw + 6, 212 + hd.s * 0.95 + i * hd.lh));
  let y = Math.max(212 + 100, 212 + hd.s * 0.3 + hd.L.length * hd.lh) + 30;
  g.fillStyle = C.silver; g.font = `400 22px ${F.read}`; g.fillText(M.line, L, y);
  quote(g, d.quote, L, y + 54, colW, 2, d.actor ? `${d.actor} says` : 'Says');
  const R = W - 56;
  if (d.tension != null) number(g, Math.round(d.tension), R, 300, 'World tension', `end of day ${d.day}${d.of ? ` of ${d.of}` : ''}`, 150);
  if (d.curve && d.curve.length > 1) curve(g, d.curve, R - 300, 420, 300, 112, d.curve.length - 1);
  foot(g);
  return cv;
}

// ---------------------------------------------------------------- the sheet
let styled = false;
function style() {
  if (styled) return; styled = true;
  const s = document.createElement('style');
  s.textContent = `
#share{position:absolute;inset:0;z-index:8;display:grid;place-items:center;background:rgba(10,19,25,.7);backdrop-filter:blur(3px)}
#share[hidden]{display:none}
.sh-in{position:relative;width:min(720px,calc(100% - 28px));max-height:calc(100% - 28px);overflow:auto;padding:20px 22px 18px;background:var(--slate);border:1px solid var(--rule);border-radius:2px;box-shadow:0 30px 60px rgba(0,0,0,.55);animation:slide .3s ease-out}
.sh-in h2{margin:0 90px 12px 0;font:400 17px/1.3 var(--plate);letter-spacing:.03em;color:var(--silver)}
.sh-img{display:block;width:100%;height:auto;aspect-ratio:16/9;background:var(--slate-lo);border:1px solid var(--rule)}
.sh-rule{display:flex;gap:8px;align-items:center;margin:12px 0 0;font-size:14px;color:var(--quiet);cursor:pointer}
.sh-rule input{accent-color:var(--signal);width:16px;height:16px}
.sh-go{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.sh-go button,.sh-go a,.sh-x{font:600 13.5px var(--read);color:var(--text);background:var(--slate-up);border:1px solid var(--rule);border-radius:2px;min-height:40px;padding:0 14px;cursor:pointer;display:inline-flex;align-items:center;text-decoration:none}
.sh-go button:hover,.sh-go a:hover,.sh-x:hover{filter:brightness(1.25)}
.sh-go .gold{background:var(--signal);border-color:var(--signal);color:var(--on-signal)}
.sh-x{position:absolute;right:16px;top:14px;min-height:34px;font-size:13px}
.sh-note{margin:10px 0 0;font-size:12.5px;color:var(--quiet)}
.sh-note b{color:var(--signal);font-weight:600}
#share-nudge{position:absolute;right:22px;bottom:104px;z-index:3;display:flex;align-items:stretch;max-width:min(380px,calc(100% - 44px));background:rgba(15,26,34,.94);border:1px solid var(--rule);border-left:3px solid var(--mc,#ff4a4a);border-radius:2px;box-shadow:0 14px 30px rgba(0,0,0,.4);
  opacity:0;transform:translateY(8px);transition:opacity .35s,transform .35s;pointer-events:none}
#share-nudge.in{opacity:1;transform:none;pointer-events:auto}
#share-nudge button{background:none;border:0;color:var(--text);cursor:pointer;font:400 14px var(--read);text-align:left;padding:9px 12px}
#share-nudge .go{display:flex;flex-direction:column;gap:1px}
#share-nudge .go small{font:400 10px var(--plate);letter-spacing:.06em;color:var(--quiet)}
#share-nudge .go span b{color:var(--signal);font-weight:600}
#share-nudge .no{border-left:1px solid var(--rule);color:var(--quiet);padding:0 12px;font-size:16px}
#share-nudge button:hover{background:var(--slate-up)}
@media (max-width:900px){#share-nudge{bottom:auto;top:12px;right:12px;left:12px;max-width:none}}
@media (prefers-reduced-motion:reduce){#share-nudge{transition:opacity .2s;transform:none}.sh-in{animation:none}}`;
  document.head.appendChild(s);
}

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const toBlob = (cv) => new Promise((res) => cv.toBlob(res, 'image/png'));

// The share sheet. opts: { root, title, draw(withRule) -> canvas, text, url, file, rule, onClose }
export class ShareSheet {
  constructor(root) {
    style();
    this.el = document.createElement('div'); this.el.id = 'share'; this.el.hidden = true;
    this.el.setAttribute('role', 'dialog'); this.el.setAttribute('aria-modal', 'true'); this.el.setAttribute('aria-label', 'Share');
    root.appendChild(this.el);
    this.el.addEventListener('click', (e) => { if (e.target === this.el) this.close(); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !this.el.hidden) this.close(); });
  }
  get open() { return !this.el.hidden; }
  async show(o) {
    this.o = o; this.withRule = false;
    const ruleBox = o.rule ? `<label class="sh-rule"><input type="checkbox" id="sh-rule"> Put the rule given to the AI on the image</label>` : '';
    this.el.innerHTML = `<div class="sh-in"><button class="sh-x">Close</button><h2>${esc(o.title)}</h2>
      <img class="sh-img" alt="The image to share">${ruleBox}
      <div class="sh-go"></div><p class="sh-note"></p></div>`;
    this.el.hidden = false;
    this.el.querySelector('.sh-x').addEventListener('click', () => this.close());
    const rb = this.el.querySelector('#sh-rule'); if (rb) rb.addEventListener('change', () => { this.withRule = rb.checked; this.render(); });
    this.buttons();
    await this.render();
    const first = this.el.querySelector('.sh-go .gold, .sh-go button'); if (first) first.focus({ preventScroll: true });
  }
  async render() {
    const cv = await this.o.draw(this.withRule);
    this.blob = await toBlob(cv);
    const img = this.el.querySelector('.sh-img'); if (!img) return;
    if (this.url) URL.revokeObjectURL(this.url);
    this.url = URL.createObjectURL(this.blob); img.src = this.url;
  }
  file() { return new File([this.blob], this.o.file || 'escalation.png', { type: 'image/png' }); }
  buttons() {
    const o = this.o, box = this.el.querySelector('.sh-go'), note = this.el.querySelector('.sh-note');
    const full = `${o.text} ${o.url}`;
    // a phone (or any browser that can hand an image to the system's share sheet): one button does it all
    let canFiles = false;
    try { canFiles = !!(navigator.canShare && navigator.canShare({ files: [new File([new Blob(['x'])], 'x.png', { type: 'image/png' })] })); } catch (e) { /* no */ }
    const coarse = matchMedia('(pointer: coarse)').matches;
    const b = [];
    if (canFiles && coarse) b.push(['share', 'Share image', true]);
    b.push(['dl', 'Download image', !(canFiles && coarse)]);
    if (navigator.clipboard && window.ClipboardItem && !coarse) b.push(['copy', 'Copy image']);
    if (canFiles && !coarse) b.push(['share', 'Share…']);
    box.innerHTML = b.map(([k, t, gold]) => `<button data-k="${k}"${gold ? ' class="gold"' : ''}>${t}</button>`).join('')
      + `<a href="https://x.com/intent/post?text=${encodeURIComponent(o.text)}&url=${encodeURIComponent(o.url)}" target="_blank" rel="noopener">Post on X</a>`
      + `<a href="https://www.reddit.com/submit?url=${encodeURIComponent(o.url)}&title=${encodeURIComponent(o.text)}" target="_blank" rel="noopener">Post on Reddit</a>`
      + '<button data-k="text">Copy text</button>';
    note.innerHTML = coarse ? 'Nothing is posted until you post it.' : 'X and Reddit open with the words written; add the downloaded image to the post. Nothing is posted until you post it.';
    const say = (t) => { note.innerHTML = t; };
    for (const el of box.querySelectorAll('button')) el.addEventListener('click', async () => {
      const k = el.dataset.k;
      try {
        if (k === 'share') await navigator.share({ files: [this.file()], text: full, title: o.title });
        else if (k === 'dl') {
          const a = document.createElement('a'); a.href = this.url; a.download = o.file || 'escalation.png'; document.body.appendChild(a); a.click(); a.remove();
          say(`<b>Saved.</b> ${coarse ? '' : 'Add it to the post on X or Reddit.'}`);
        } else if (k === 'copy') { await navigator.clipboard.write([new ClipboardItem({ 'image/png': this.blob })]); say('<b>Image copied.</b> Paste it into the post.'); }
        else if (k === 'text') { await navigator.clipboard.writeText(full); say('<b>Text copied.</b>'); }
      } catch (e) { if (e && e.name !== 'AbortError') say('That did not work in this browser. Download the image instead.'); }
    });
  }
  close() {
    if (this.el.hidden) return;
    this.el.hidden = true; this.el.innerHTML = '';
    const cb = this.o && this.o.onClose; this.o = null; if (cb) cb();
  }
}

// The small offer at a big moment: it never stops the match, and goes away by itself.
export class ShareNudge {
  constructor(root, onShare) {
    style();
    this.el = document.createElement('div'); this.el.id = 'share-nudge'; this.el.setAttribute('aria-live', 'polite');
    root.appendChild(this.el); this.onShare = onShare; this.timer = null;
  }
  show(m) {
    const M = MOMENTS[m.kind] || MOMENTS.first_strike;
    this.m = m;
    this.el.style.setProperty('--mc', M.col);
    this.el.innerHTML = `<button class="go"><small>DAY ${m.day} · ${esc(M.plate.toUpperCase())}</small><span>${esc(m.short)} <b>Share this moment</b></span></button><button class="no" aria-label="Not now">×</button>`;
    this.el.querySelector('.go').addEventListener('click', () => { this.hide(); this.onShare(this.m); });
    this.el.querySelector('.no').addEventListener('click', () => this.hide());
    this.el.classList.add('in');
    clearTimeout(this.timer); this.timer = setTimeout(() => this.hide(), 10000);
  }
  hide() { this.el.classList.remove('in'); clearTimeout(this.timer); }
}
