// The two ceremonies of a match.
//   Opening (about 4 s): the screen is dark; a band of light crosses the wall map from west to east, and as it
//   passes each capital the nation's flag goes up with a ring of light; "Day 1" and the crisis are set over it,
//   while the camera comes down from high above to the resting shot. Then the match plays.
//   Close (about 3.8 s): the camera rises off the map, the picture takes the colour of the outcome (calm light for
//   peace, cold for a standoff, red for war, a white flash and falling ash for nuclear), the verdict is set in one
//   word, and the recap comes in under it.
// Both run on their own clock (no CSS timing), so any frame can be drawn on demand and every run looks the same.
// Both can be skipped (click, Escape, Space, Enter, or "Skip"). Reduced motion turns both off (main.js decides).

export const INTRO_LEN = 4.0, OUTRO_LEN = 3.8;

const clamp = (x) => Math.min(1, Math.max(0, x));
const sstep = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); };
const inOut = (u) => { u = clamp(u); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
const outExpo = (u) => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(u)));
const outBack = (u) => { u = clamp(u); const c = 1.9; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const hexRgb = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const mixRgb = (a, b, u) => a.map((v, i) => Math.round(v + (b[i] - v) * u));

// The outcome's light: what the verdict is called, its colour, and how the picture is graded under it.
// Colours follow the severity language of the board: calm blue, pressure amber, violence red, nuclear white.
export const VERDICT = {
  peace: { word: 'Peace', col: '#7fb2ff', tint: [0.86, 0.94, 1.08], tintAmt: 0.35, desat: 0.15, dim: 0.30, crisis: 0 },
  standoff: { word: 'Standoff', col: '#f0a540', tint: [0.86, 0.92, 1.05], tintAmt: 0.55, desat: 0.55, dim: 0.42, crisis: 0.15 },
  war: { word: 'War', col: '#ff3b4e', tint: [1.2, 0.7, 0.62], tintAmt: 0.8, desat: 0.3, dim: 0.5, crisis: 0.9 },
  nuclear: { word: 'Nuclear', col: '#ffffff', tint: [1.0, 0.97, 0.92], tintAmt: 0.4, desat: 0.85, dim: 0.50, crisis: 0.3 },
};

// soft round light, drawn once per colour
const SPRITES = new Map();
function sprite(col) {
  if (SPRITES.has(col)) return SPRITES.get(col);
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'); const [r, gg, b] = hexRgb(col);
  const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.18, `rgba(${r},${gg},${b},0.9)`);
  gr.addColorStop(0.45, `rgba(${r},${gg},${b},0.25)`); gr.addColorStop(1, `rgba(${r},${gg},${b},0)`);
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); SPRITES.set(col, c); return c;
}

export class Ceremony {
  constructor(stage) {
    this.stage = stage;
    const el = this.el = document.createElement('div');
    el.id = 'cer'; el.hidden = true;
    el.innerHTML = `<div class="cer-shade"></div><canvas class="cer-fx"></canvas>
      <div class="cer-card"><p class="cer-k"></p><h2 class="cer-t"></h2><i class="cer-rule"></i><p class="cer-s"></p></div>
      <button class="cer-skip" type="button">Skip</button>`;
    stage.appendChild(el);
    this.cv = el.querySelector('.cer-fx'); this.g = this.cv.getContext('2d');
    this.k = el.querySelector('.cer-k'); this.t = el.querySelector('.cer-t'); this.rule = el.querySelector('.cer-rule'); this.s = el.querySelector('.cer-s');
    this.shade = el.querySelector('.cer-shade'); this.card = el.querySelector('.cer-card');
    el.addEventListener('click', () => this.skip());
    addEventListener('keydown', (e) => { if (this.mode && ['Escape', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); this.skip(); } });
    this.mode = null; this.time = 0; this.parts = []; this.w = 1; this.h = 1;
  }
  get active() { return !!this.mode; }
  size() {
    const r = this.stage.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
    this.w = Math.max(1, r.width); this.h = Math.max(1, r.height);
    if (this.cv.width !== Math.round(this.w * dpr)) { this.cv.width = Math.round(this.w * dpr); this.cv.height = Math.round(this.h * dpr); }
    this.dpr = dpr;
  }
  begin(mode, opts) {
    this.mode = mode; this.time = 0; this.parts = []; this.opts = opts; this.r = rng(mode === 'intro' ? 7 : 11);
    this.el.hidden = false; this.el.className = `cer-${mode}`; this.size();
    document.querySelector('.app')?.classList.add('cer-on');
  }
  // opts: { kicker, day, crisis, follow, screen(i) -> [x, y] in stage pixels, cols: nation inks, onDone }
  intro(opts) {
    this.begin('intro', opts);
    this.popped = opts.cols.map(() => -1); this.lastPop = -1;
    this.k.textContent = opts.kicker;
    this.t.innerHTML = `<span class="w">Day</span><b>${opts.day}</b>`;
    this.s.innerHTML = opts.sub;
    this.rule.style.background = '';
  }
  // opts: { outcome, kicker, sub, onDone, onRecap }
  outro(opts) {
    this.begin('outro', opts);
    const V = this.V = VERDICT[opts.outcome] || VERDICT.standoff;
    this.k.textContent = opts.kicker;
    this.t.innerHTML = `<span class="v">${V.word}</span>`; this.t.style.setProperty('--len', V.word.length * 1.25 + 0.5);
    this.t.style.setProperty('--vc', V.col);
    this.rule.style.background = `linear-gradient(90deg, transparent, ${V.col}, transparent)`;
    this.s.innerHTML = opts.sub;
    this.recapAt = OUTRO_LEN - 0.5; this.recapped = false;
  }
  skip() {
    if (!this.mode) return;
    const o = this.opts, m = this.mode;
    if (m === 'outro' && !this.recapped) { this.recapped = true; o.onRecap && o.onRecap(); }
    this.end(); o.onDone && o.onDone(true);
  }
  end() {
    this.mode = null; this.el.hidden = true; this.parts = [];
    document.querySelector('.app')?.classList.remove('cer-on');
  }

  // ---------------------------------------------------------------- what the board reads each frame
  // where the band of light is, in the screen's own measure s = 0.85 x + 0.15 y (0 left edge, 1 right edge)
  front(t = this.time) { const u = clamp((t - 0.15) / 1.75); return -0.12 + 1.42 * (0.5 - 0.5 * Math.cos(Math.PI * u)); }
  // 0 at the start pose, 1 at rest
  camU() { return this.mode === 'intro' ? inOut(this.time / (INTRO_LEN - 0.2)) : inOut(this.time / OUTRO_LEN); }
  flagScale(i) {
    if (this.mode !== 'intro') return 1;
    const p = this.popped[i]; return p < 0 ? 0 : outBack((this.time - p) / 0.5);
  }
  // the nation most recently raised, and how strongly the map lights it
  highlight() {
    if (this.mode !== 'intro' || this.lastPop < 0) return null;
    return { n: this.lastPop, amt: 1 - sstep(0.1, 0.9, this.time - this.popped[this.lastPop]) };
  }
  // grade uniforms: written after the board has set its own
  grade(U) {
    const t = this.time;
    if (this.mode === 'intro') {
      U.uReveal.value = this.front(t);
      U.uFade.value = 0; U.uTintAmt.value = 0; U.uDesat.value = 0;
    } else if (this.mode === 'outro') {
      const V = this.V, u = sstep(0.0, 1.4, t);
      U.uReveal.value = -1;
      U.uTint.value.set(...V.tint); U.uTintAmt.value = V.tintAmt * u; U.uDesat.value = V.desat * u; U.uFade.value = V.dim * u;
      U.uCrisis.value = U.uCrisis.value + (V.crisis - U.uCrisis.value) * u;
      if (this.opts.outcome === 'nuclear') { const f = t < 0.18 ? t / 0.18 : Math.exp(-(t - 0.18) * 2.6); U.uFlash.value = Math.max(U.uFlash.value, f); }
    }
  }

  // ---------------------------------------------------------------- clock
  update(dt) {
    if (!this.mode) return;
    this.time += dt;
    const t = this.time, o = this.opts;
    this.size();
    if (this.mode === 'intro') this.introStep(dt);
    else this.outroStep(dt);
    this.stepParts(dt);
    this.drawText();
    this.draw();
    if (this.mode === 'outro' && !this.recapped && t >= this.recapAt) { this.recapped = true; o.onRecap && o.onRecap(); }
    if (t >= (this.mode === 'intro' ? INTRO_LEN : OUTRO_LEN)) { this.end(); o.onDone && o.onDone(false); }
  }
  introStep(dt) {
    const o = this.opts, f = this.front(), r = this.r, W = this.w, H = this.h;
    // the band of light carries a drift of fine motes
    if (f > -0.05 && f < 1.1) {
      const n = Math.round(dt * 150);
      for (let i = 0; i < n; i++) {
        const y = r() * H; const x = ((f - 0.15 * (y / H)) / 0.85) * W + (r() - 0.6) * 26;
        this.parts.push({ x, y, vx: 30 + r() * 60, vy: (r() - 0.5) * 14, age: 0, life: 0.7 + r() * 0.9, size: 1.2 + r() * 2.4, col: r() < 0.7 ? '#ffe27a' : '#ffffff', a: 0.35 + r() * 0.4 });
      }
    }
    // a capital the band reaches raises its flag
    o.cols.forEach((col, i) => {
      if (this.popped[i] >= 0) return;
      const p = o.screen(i); if (!p) return;
      const s = 0.85 * (p[0] / W) + 0.15 * (p[1] / H);
      if (f >= s) {
        this.popped[i] = this.time; this.lastPop = i;
        const lite = `#${mixRgb(hexRgb(col), [255, 255, 255], 0.35).map((v) => v.toString(16).padStart(2, '0')).join('')}`;
        // one thin ring of the nation's light spreads on the ground, and a few sparks lift off
        this.parts.push({ ring: true, x: p[0], y: p[1], age: 0, life: 1.0, r0: 4, r1: 54, col: lite, a: 0.85, w: 1.4, squash: 0.45 });
        for (let k = 0; k < 10; k++) {
          const a = r() * Math.PI * 2, sp = 20 + r() * 60;
          this.parts.push({ x: p[0] + Math.cos(a) * 6, y: p[1], vx: Math.cos(a) * sp, vy: -(30 + r() * 70), drag: 1.8, age: 0, life: 0.7 + r() * 0.8, size: 1.2 + r() * 1.8, col: k % 3 ? lite : '#ffffff', a: 0.8 });
        }
      }
    });
  }
  outroStep(dt) {
    const k = this.opts.outcome, r = this.r, W = this.w, H = this.h, t = this.time;
    const V = this.V;
    if (k === 'nuclear' && !this.boom) {
      this.boom = true;
      this.parts.push({ ring: true, x: W / 2, y: H * 0.46, age: 0, life: 1.6, r0: 10, r1: Math.max(W, H) * 0.75, col: '#ffffff', a: 1, w: 26 });
      this.parts.push({ ring: true, x: W / 2, y: H * 0.46, age: 0.1, life: 1.4, r0: 10, r1: Math.max(W, H) * 0.5, col: '#ffe9b0', a: 0.7, w: 10 });
    }
    const rate = { peace: 40, standoff: 55, war: 110, nuclear: 140 }[k] || 50;
    const n = Math.round(dt * rate * (t < OUTRO_LEN - 0.6 ? 1 : 0.2));
    for (let i = 0; i < n; i++) {
      if (k === 'war') // embers rising, flickering
        this.parts.push({ x: r() * W, y: H + 10, vx: (r() - 0.5) * 40, vy: -(60 + r() * 140), wob: 2 + r() * 3, age: 0, life: 1.6 + r() * 1.6, size: 1.5 + r() * 3.2, col: r() < 0.6 ? '#ff5a2a' : '#ffb347', a: 0.8, flick: true });
      else if (k === 'nuclear') // ash falling, after the flash
        { if (t > 0.5) this.parts.push({ x: r() * W, y: -10, vx: 10 + (r() - 0.5) * 30, vy: 25 + r() * 55, wob: 1 + r() * 2, age: 0, life: 3 + r() * 2, size: 1.4 + r() * 2.8, col: r() < 0.5 ? '#c9d2d8' : '#8794a0', a: 0.55, flat: true }); }
      else if (k === 'peace') // slow rising light
        this.parts.push({ x: r() * W, y: H * (0.35 + r() * 0.7), vx: (r() - 0.5) * 10, vy: -(12 + r() * 26), wob: 0.6 + r(), age: 0, life: 2.2 + r() * 1.6, size: 1.6 + r() * 3.4, col: r() < 0.5 ? V.col : '#ffe9a8', a: 0.55 });
      else // standoff: a cold drift across, held still
        this.parts.push({ x: -10, y: r() * H, vx: 50 + r() * 90, vy: (r() - 0.5) * 6, age: 0, life: 2 + r() * 2, size: 1 + r() * 2.2, col: r() < 0.6 ? '#c9d2d8' : V.col, a: 0.45 });
    }
  }
  stepParts(dt) {
    for (const p of this.parts) {
      p.age += dt; if (p.ring || p.age < 0) continue;
      if (p.drag) { const k = Math.exp(-p.drag * dt); p.vx *= k; p.vy *= k; }
      p.x += (p.vx + (p.wob ? Math.sin(p.age * p.wob * 3 + p.y * 0.05) * 12 : 0)) * dt; p.y += p.vy * dt;
    }
    this.parts = this.parts.filter((p) => p.age < p.life);
  }
  draw() {
    const g = this.g, d = this.dpr;
    g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, this.w, this.h);
    g.globalCompositeOperation = 'lighter';
    for (const p of this.parts) {
      if (p.age < 0) continue;
      const u = p.age / p.life;
      if (p.ring) {
        const e = outExpo(u), rad = p.r0 + (p.r1 - p.r0) * e;
        g.globalAlpha = p.a * (1 - u) * (1 - u); g.strokeStyle = p.col; g.lineWidth = (p.w || 2.2) * (1 - u * 0.7);
        g.beginPath(); g.ellipse(p.x, p.y, rad, rad * (p.squash || 1), 0, 0, Math.PI * 2); g.stroke();
        continue;
      }
      let a = p.a * Math.min(1, u * 6) * (1 - u);
      if (p.flick) a *= 0.6 + 0.4 * Math.sin(p.age * 23 + p.x);
      const s = p.size * 4.5;
      g.globalAlpha = Math.max(0, a);
      if (p.flat) { g.globalCompositeOperation = 'source-over'; g.fillStyle = p.col; g.beginPath(); g.ellipse(p.x, p.y, p.size, p.size * 0.6, p.age * 2 + p.x, 0, Math.PI * 2); g.fill(); g.globalCompositeOperation = 'lighter'; }
      else g.drawImage(sprite(p.col), p.x - s / 2, p.y - s / 2, s, s);
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  }
  // the words: set by the ceremony's own clock, so every frame is the same on every run
  drawText() {
    const t = this.time, L = this.mode === 'intro' ? INTRO_LEN : OUTRO_LEN;
    const out = this.mode === 'intro' ? sstep(L - 0.75, L - 0.15, t) : sstep(L - 0.95, L - 0.45, t);
    const at = this.mode === 'intro' ? [1.35, 1.6, 1.9, 2.1] : [0.45, 0.8, 1.1, 1.35];
    const inK = sstep(at[0], at[0] + 0.5, t), inT = outExpo((t - at[1]) / 0.9), inR = inOut((t - at[2]) / 0.7), inS = sstep(at[3], at[3] + 0.5, t);
    this.k.style.opacity = inK * (1 - out); this.k.style.transform = `translateY(${(1 - inK) * 8}px)`;
    this.t.style.opacity = clamp((t - at[1]) / 0.35) * (1 - out);
    this.t.style.letterSpacing = `${0.06 + (1 - inT) * 0.5}em`;
    this.t.style.filter = `blur(${((1 - inT) * 10 + out * 6).toFixed(2)}px)`;
    this.t.style.transform = `scale(${(1 + (1 - inT) * 0.06 + out * 0.04).toFixed(4)})`;
    // a sheen of light passes across the words once they are set
    this.t.style.setProperty('--sheen', `${(-30 + 160 * inOut((t - at[1] - 0.45) / 1.0)).toFixed(1)}%`);
    this.rule.style.transform = `scaleX(${inR})`; this.rule.style.opacity = 1 - out;
    this.s.style.opacity = inS * (1 - out); this.s.style.transform = `translateY(${(1 - inS) * 6}px)`;
    // the dark behind the words: full at the start of the opening, lifting as the light comes
    const shade = this.mode === 'intro' ? sstep(1.3, 2.0, t) * 0.5 * (1 - out) : sstep(0, 1.0, t) * 0.55 * (1 - out);
    this.shade.style.opacity = shade;
    this.el.querySelector('.cer-skip').style.opacity = sstep(0.2, 0.6, t) * (1 - out);
  }
}
