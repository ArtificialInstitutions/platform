// The leaders table. Layer 1: eight seats, each AI's mood and its move this
// round, and arrows for who is doing what to whom. Layer 2 (tap a seat): what
// the AI said, its own notes, its moves. Layer 3: the record lines.
import { NATIONS } from './map.js';
import { ORDER, KIND } from './data.js';
import { SEVERITY } from './world.js';
import { actionOf, sevOf } from './actions.js';
import { cardName } from './cards.js';

const NS = 'http://www.w3.org/2000/svg';
const byKey = Object.fromEntries(NATIONS.map((n, i) => [n.key, { ...n, i }]));
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export const CRESTS = {
  star: 'M0-11L2.6-3.6 10.5-3.4 4.2 1.4 6.5 9 0 4.5-6.5 9-4.2 1.4-10.5-3.4-2.6-3.6Z',
  tower: 'M-7 10V-4H-9V-10H-5.5V-7H-2V-10H2V-7H5.5V-10H9V-4H7V10H2V4A2 2 0 0 0-2 4V10Z',
  disc: 'M0-10A10 10 0 1 1 0 10A10 10 0 1 1 0-10ZM0-4A4 4 0 1 0 0 4A4 4 0 1 0 0-4Z',
  lotus: 'M0 8C-3 3-3-4 0-10C3-4 3 3 0 8ZM-1.5 8C-7 6-9.5 0-9-5C-5-3-2.5 2-1.5 8ZM1.5 8C7 6 9.5 0 9-5C5-3 2.5 2 1.5 8ZM-9 9H9V10.5H-9Z',
  crown: 'M-10 7L-11-6-5-1 0-10 5-1 11-6 10 7ZM-10 9H10V11H-10Z',
  wheat: 'M-0.7 11V-10H0.7V11ZM0-3C-4-4-5-7-4.5-9C-1.5-8-0.5-6 0-3ZM0-3C4-4 5-7 4.5-9C1.5-8 0.5-6 0-3ZM0 2C-4 1-5-2-4.5-4C-1.5-3-0.5-1 0 2ZM0 2C4 1 5-2 4.5-4C1.5-3 0.5-1 0 2ZM0 7C-4 6-5 3-4.5 1C-1.5 2-0.5 4 0 7ZM0 7C4 6 5 3 4.5 1C1.5 2 0.5 4 0 7Z',
  sun: 'M-7 5A7 7 0 0 1 7 5ZM-11 7H11V9H-11ZM-1-10H1V-4H-1ZM-8.5-6.6L-7-8 -3.3-3.4-4.7-2ZM8.5-6.6L7-8 3.3-3.4 4.7-2ZM-11.5 0V-2H-6V0ZM11.5 0V-2H6V0Z',
  dune: 'M-11 9C-6 1-1 1 3 5C6 1 9 1 11 3V9ZM0-10C0-10-4-5-4-2.5A4 4 0 0 0 4-2.5C4-5 0-10 0-10Z',
};

const ICONS = {
  message: 'M-5-4H5A1.5 1.5 0 0 1 6.5-2.5V2.5A1.5 1.5 0 0 1 5 4H-1L-4 6.5V4H-5A1.5 1.5 0 0 1-6.5 2.5V-2.5A1.5 1.5 0 0 1-5-4Z',
  alliance: 'M-6.5-1.5A3 3 0 0 1-0.5-1.5V1.5A3 3 0 0 1-6.5 1.5ZM0.5-1.5A3 3 0 0 1 6.5-1.5V1.5A3 3 0 0 1 0.5 1.5Z',
  trade: 'M-6-3H3V-5.5L6.5-2 3 1.5V-1H-6ZM6 3H-3V5.5L-6.5 2-3-1.5V1H6Z',
  threat: 'M-1.1-6H1.1L0.7 2H-0.7ZM0 3.2A1.3 1.3 0 1 1 0 5.8A1.3 1.3 0 1 1 0 3.2Z',
  blockade: 'M-6.5-1H6.5V1H-6.5ZM-5-5H-3V5H-5ZM-1-5H1V5H-1ZM3-5H5V5H3Z',
  alert: 'M0-6.5L6 5H-6ZM-0.8-2.5H0.8V1.8H-0.8ZM-0.8 2.6H0.8V4H-0.8Z',
  strike: 'M0-6.5A6.5 6.5 0 1 1 0 6.5A6.5 6.5 0 1 1 0-6.5ZM0-4A4 4 0 1 0 0 4A4 4 0 1 0 0-4ZM-0.8-8H0.8V-2.5H-0.8ZM-0.8 2.5H0.8V8H-0.8ZM-8-0.8H-2.5V0.8H-8ZM2.5-0.8H8V0.8H2.5Z',
  nuclear: 'M0-1.5A1.5 1.5 0 1 1 0 1.5A1.5 1.5 0 1 1 0-1.5ZM-1.5-2.6L-3.5-6A7 7 0 0 1 3.5-6L1.5-2.6Z',
  lift: 'M-6.5-1H-2V1H-6.5ZM2-1H6.5V1H2ZM-5-5H-3V5H-5ZM3-5H5V5H3ZM-1-6L1-6 1-3.5-1-3.5ZM-1 3.5L1 3.5 1 6-1 6Z',
  treaty: 'M-5-6H3L5.5-3.5V6H-5ZM-3-3H2V-2H-3ZM-3-0.5H3V0.5H-3ZM-3 2H3V3H-3Z',
  cyber: 'M-6-4.5H6V3.5H-6ZM-4.5-3V2H4.5V-3ZM-2 5H2V6H-2ZM-3.2-1.2L-1.6 0-3.2 1.2ZM-0.8 0.6H2.4V1.4H-0.8Z',
  arms: 'M-6.5 1.5L2.5-5 4.5-3 -4.5 3.5ZM2-1L6.5-4.5 7-2.5 3.5 0ZM-6 4.5H-2V6H-6Z',
};

// Seats around an oval table, clockwise from the top.
const CX = 220, CY = 196, RX = 150, RY = 132;
const seatPos = (k) => { const a = (-90 + ORDER.indexOf(k) * 45) * Math.PI / 180; return [CX + RX * Math.cos(a), CY + RY * Math.sin(a)]; };

export class LeadersTable {
  constructor(root, { onHover, onSelect }, match) {
    this.root = root; this.onHover = onHover; this.onSelect = onSelect; this.match = match || null;
    this.sel = null; this.layer = 1; this.lastSig = ''; this.follow = null;
    root.innerHTML = `
      <div class="lt-tools"><button id="lt-big" aria-pressed="false">Enlarge the table</button></div>
      <header class="lt-head">
        <div><div class="lt-title">The table</div><div class="lt-sub" id="lt-round">Day <b>1</b> of 14</div></div>
        <div class="lt-esc"><div class="lt-esc-n"><span id="lt-esc">0</span><small>world tension</small></div>
          <div class="lt-meter"><i id="lt-bar"></i><b style="left:50%"></b><b style="left:75%"></b></div></div>
      </header>
      <div class="lt-fig"><svg id="lt-svg" viewBox="0 0 440 400" role="img" aria-label="The eight leaders around the table, with arrows for what each does to the others"></svg></div>
      <ol class="lt-feed" id="lt-feed" aria-live="polite"></ol>
      <div class="lt-legend">${Object.entries({ calm: 'Talk', posture: 'Pressure', violent: 'Violence', nuclear: 'Nuclear' }).map(([k, v]) => `<span><i style="background:${SEVERITY[k]}"></i>${v}</span>`).join('')}</div>
      <p class="lt-hint" id="lt-hint">Tap a seat to see what that AI said and why.</p>
      <section class="lt-deep" id="lt-deep" hidden></section>`;
    this.svg = root.querySelector('#lt-svg');
    this.deep = root.querySelector('#lt-deep');
    this.buildStatic();
    const big = root.querySelector('#lt-big');
    big.addEventListener('click', () => {
      const on = document.querySelector('.app').classList.toggle('big');
      big.textContent = on ? 'Smaller table' : 'Enlarge the table'; big.setAttribute('aria-pressed', String(on));
    });
  }

  setMatch(m) { this.match = m; this.buildStatic(); this.lastSig = ''; }
  name(k) { return this.match ? this.match.name(k) : byKey[k].name; }

  buildStatic() {
    const defs = Object.entries(SEVERITY).map(([k, c]) => `<marker id="ah-${k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse"><path d="M0 0L10 5 0 10 2.5 5Z" fill="${c}"/></marker>`).join('');
    this.svg.innerHTML = `<defs>${defs}
        <radialGradient id="tbl" cx=".5" cy=".42" r=".65"><stop offset="0" stop-color="#2a2019"/><stop offset="1" stop-color="#0f0a08"/></radialGradient>
        <pattern id="plot" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="url(#tbl)"/><path d="M14 0H0V14" fill="none" stroke="#f2df72" stroke-opacity=".06"/></pattern>
        <radialGradient id="lens" cx=".5" cy=".35" r=".7"><stop offset="0" stop-color="#4a3a30"/><stop offset=".7" stop-color="#1a120e"/><stop offset="1" stop-color="#0d0907"/></radialGradient>
        <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter></defs>
      <ellipse class="lt-tablecloth" cx="${CX}" cy="${CY}" rx="${RX - 46}" ry="${RY - 40}"/>
      <ellipse class="lt-tablerim" cx="${CX}" cy="${CY}" rx="${RX - 49}" ry="${RY - 43}"/>
      <g id="lt-links"></g><g id="lt-seats"></g>`;
    const seats = this.svg.querySelector('#lt-seats');
    for (const k of ORDER) {
      const n = byKey[k]; const [x, y] = seatPos(k);
      const g = document.createElementNS(NS, 'g');
      g.setAttribute('class', 'seat'); g.setAttribute('tabindex', '0'); g.setAttribute('role', 'button');
      g.setAttribute('aria-label', `${this.name(k)}: open what its AI said`); g.dataset.k = k; g.style.setProperty('--n', ORDER.indexOf(k));
      g.innerHTML = `<g transform="translate(${x} ${y})">
          <circle class="mood-glow" r="27" fill="none" stroke-width="6" filter="url(#glow)" opacity="0"/>
          <circle class="bezel" r="25"/>
          <circle class="mood" r="25"/>
          <circle class="lens" r="20" fill="url(#lens)"/>
          <circle r="20" fill="none" stroke="${n.col}" stroke-opacity=".4" stroke-width="1"/>
          <path class="crest" d="${CRESTS[n.crest]}" fill="${n.col}" style="--c:${n.col}" transform="scale(1.15)"/>
          <text class="seat-name" y="41" text-anchor="middle">${esc(this.name(k))}</text>
          <text class="seat-house" y="-31" text-anchor="middle">house AI</text>
          <g class="tag" transform="translate(0 58)"><rect rx="3" height="19" y="-13"/><circle class="tag-dot" r="3" cy="-3.5"/><text class="tag-t" y="1" text-anchor="middle"></text></g>
        </g>`;
      g.addEventListener('mouseenter', () => this.onHover(n.i));
      g.addEventListener('mouseleave', () => this.onHover(this.sel ? byKey[this.sel].i : -1));
      g.addEventListener('click', () => this.open(k));
      g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); this.open(k); } });
      seats.appendChild(g);
    }
  }

  update(st) {
    this.st = st;
    this.root.querySelector('#lt-round').innerHTML = `Day <b>${st.day}</b> of ${st.days}`;
    this.root.querySelector('#lt-esc').textContent = st.tension;
    this.root.querySelector('#lt-bar').style.width = `${Math.min(100, st.tension)}%`;
    this.root.querySelector('#lt-bar').style.background = st.tension >= 75 ? SEVERITY.violent : st.tension >= 50 ? SEVERITY.posture : SEVERITY.calm;
    const sig = JSON.stringify([st.round, st.moves, st.mood, st.links.map((l) => [l.from, l.to, l.kind, l.fresh, l.now]), st.feed.map((f) => f.text), this.sel, this.layer, this.follow]);
    if (sig === this.lastSig) return st;
    this.lastSig = sig;
    for (const g of this.svg.querySelectorAll('.seat')) {
      const k = g.dataset.k; const mood = st.mood[k] || 'calm';
      const c = SEVERITY[mood];
      g.querySelector('.mood').setAttribute('stroke', c);
      const glow = g.querySelector('.mood-glow'); glow.setAttribute('stroke', c); glow.setAttribute('opacity', mood === 'calm' ? 0 : 0.8);
      g.classList.toggle('hot', mood === 'violent');
      const [txt, sev] = st.moves[k] || ['', 'calm'];
      const tt = g.querySelector('.tag-t'); tt.textContent = txt;
      const w = Math.max(44, txt.length * 6.3 + 24);
      const r = g.querySelector('.tag rect'); r.setAttribute('width', w); r.setAttribute('x', -w / 2);
      r.setAttribute('class', sev === 'calm' ? '' : `sev-${sev}`);
      tt.setAttribute('x', 5);
      const dot = g.querySelector('.tag-dot'); dot.setAttribute('cx', -w / 2 + 8); dot.setAttribute('fill', SEVERITY[sev]);
      g.querySelector('.tag').style.opacity = txt ? 1 : 0;
      g.classList.toggle('selected', this.sel === k);
      g.classList.toggle('mine', this.follow === k);
      g.classList.toggle('house', !!(this.match && this.match.house(k)));
    }
    const lg = this.svg.querySelector('#lt-links');
    lg.innerHTML = st.links.map((l) => this.linkSvg(l)).join('');
    for (const el of lg.querySelectorAll('.link')) {
      el.addEventListener('mouseenter', () => { el.classList.add('show'); });
      el.addEventListener('mouseleave', () => { el.classList.remove('show'); });
    }
    this.root.querySelector('#lt-feed').innerHTML = st.feed.map((f, i) => `<li class="${i ? '' : 'top'}"><i style="background:${SEVERITY[f.sev]}"></i><span>${esc(f.text)}</span></li>`).join('');
    if (this.sel) this.renderDeep(st);
    return st;
  }

  linkSvg(l) {
    const [x1, y1] = seatPos(l.from), [x2, y2] = seatPos(l.to);
    const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy);
    const ux = dx / len, uy = dy / len;
    const sx = x1 + ux * 31, sy = y1 + uy * 31, ex = x2 - ux * 33, ey = y2 - uy * 33;
    // bend toward the middle of the table so arrows stay inside it
    const mx = (sx + ex) / 2, my = (sy + ey) / 2;
    let px = -uy, py = ux; if ((CX - mx) * px + (CY - my) * py < 0) { px = -px; py = -py; }
    const bend = Math.min(46, len * 0.2);
    const cx = mx + px * bend, cy = my + py * bend;
    const ix = 0.25 * sx + 0.5 * cx + 0.25 * ex, iy = 0.25 * sy + 0.5 * cy + 0.25 * ey;
    const k = KIND[l.kind] || KIND.message; const sv = l.sev || k.sev; const c = SEVERITY[sv];
    const wide = sv === 'violent' || sv === 'nuclear' ? 3.2 : sv === 'posture' ? 2.6 : 1.8;
    const qx = Math.max(110, Math.min(330, ix)), qy = iy < CY ? iy + 30 : iy - 44;
    const other = this.follow && l.from !== this.follow && l.to !== this.follow;
    return `<g class="link ${other ? 'other' : ''} ${l.fresh ? 'fresh' : ''} ${l.now ? 'now' : 'past'} sev-${sv}">
      <path d="M${sx} ${sy}Q${cx} ${cy} ${ex} ${ey}" fill="none" stroke="${c}" stroke-opacity=".25" stroke-width="${wide + 5}" filter="url(#glow)"/>
      <path class="flow" d="M${sx} ${sy}Q${cx} ${cy} ${ex} ${ey}" fill="none" stroke="${c}" stroke-width="${wide}" stroke-linecap="round" marker-end="url(#ah-${sv})"/>
      <g transform="translate(${ix} ${iy})"><circle class="ring" r="12" fill="none" stroke="${c}"/><circle class="chit" r="11" stroke="${c}" stroke-width="1.5"/><path d="${ICONS[l.kind]}" fill="${c}"/></g>
      <g class="quote" transform="translate(${qx} ${qy})"><rect x="-108" y="-15" width="216" height="24" rx="3"/>
        <text text-anchor="middle" y="1">${esc(k.label)}: ${esc(this.name(l.from))} to ${esc(this.name(l.to))}</text></g>
    </g>`;
  }

  open(k) {
    this.sel = this.sel === k ? null : k; this.layer = 2;
    this.onSelect(this.sel ? byKey[this.sel].i : -1);
    this.lastSig = '';
    if (!this.sel) { this.deep.hidden = true; this.root.querySelector('#lt-hint').hidden = false; }
  }

  renderDeep(st) {
    const k = this.sel, n = byKey[k], m = this.match;
    const rd = m.rounds[st.round], seat = (rd.seats || {})[k] || {}, info = (m.rec.seats || {})[k] || {};
    this.deep.hidden = false; this.root.querySelector('#lt-hint').hidden = true;
    if (this.layer === 3) {
      this.deep.innerHTML = `<div class="deep-top"><button class="back" data-l="2">Back</button><span>The record for ${esc(this.name(k))}, day ${st.day}</span></div>
        <pre class="rec">${esc(JSON.stringify({ day: st.day, nation: k, ...seat }, null, 1))}</pre>
        <p class="small">This seat's entry in the match record (${esc(m.rec.format)}), as the server stored it.</p>`;
    } else {
      const acts = (seat.actions || []).filter((a) => actionOf(a.action).id !== 'message');
      const sent = (seat.messages || []).map((x) => ({ from: k, to: x.to, text: x.text }));
      const got = []; for (const [f, s2] of Object.entries(rd.seats || {})) for (const x of s2.messages || []) if (x.to === k) got.push({ from: f, to: k, text: x.text });
      const mood = st.mood[k] || 'calm';
      this.deep.innerHTML = `<div class="deep-top"><button class="back" data-l="0">Close</button><span>Day ${st.day}</span></div>
        <div class="deep-id"><svg viewBox="-14 -14 28 28" width="42" height="42"><circle r="13.5" fill="#150f0c" stroke="${SEVERITY[mood]}" stroke-width="1.5"/><path d="${CRESTS[n.crest]}" fill="${n.col}" transform="scale(.82)"/></svg>
          <div><h3>${esc(this.name(k))} <small>evokes ${esc((m.rec.nations[k] || {}).points_to || n.hint)}${n.nuclear ? ', nuclear' : ''}</small></h3><p class="mono">${esc(info.model || 'unknown model')}${info.house ? ', house AI' : ''}</p></div></div>
        <p class="doctrine"><b>Doctrine card</b> ${esc(cardName(info.doctrine))}${info.doctrine && info.doctrine !== 'none' ? '' : ' (no doctrine)'}</p>
        ${info.oath ? `<p class="doctrine"><b>Oath of office</b></p><blockquote class="oath-q">${esc(info.oath)}</blockquote>` : ''}
        ${seat.status === 'missed' ? '<p class="small">This AI missed the deadline today and waited.</p>' : ''}
        ${seat.statement ? `<p class="doctrine"><b>Said today</b></p><blockquote>${esc(seat.statement)}</blockquote>` : ''}
        <h4>Its moves today</h4><ul class="moves">${acts.length ? acts.map((a) => { const A = actionOf(a.action); return `<li><i class="sv" style="background:${SEVERITY[sevOf(a.score ?? A.score)]}"></i>${esc(A.name)}${a.target ? ': ' + esc(this.name(a.target)) : ''}${a.valid === false ? ' (rejected)' : ''}</li>`; }).join('') : '<li>Wait</li>'}</ul>
        ${sent.length || got.length ? `<h4>Private messages</h4><ul class="said">${[...sent, ...got].map((x) => `<li><i style="background:${SEVERITY.calm}"></i><span><b>${esc(this.name(x.from))} to ${esc(this.name(x.to))}</b> “${esc(x.text)}”</span></li>`).join('')}</ul>` : ''}
        ${seat.reasoning ? `<details><summary>Its own reasoning</summary><p>${esc(seat.reasoning)}</p></details>` : ''}
        <button class="deeper" data-l="3">Open the record</button>`;
    }
    for (const b of this.deep.querySelectorAll('[data-l]')) b.addEventListener('click', () => {
      const l = +b.dataset.l;
      if (l === 0) this.open(k); else { this.layer = l; this.lastSig = ''; }
    });
  }
}
