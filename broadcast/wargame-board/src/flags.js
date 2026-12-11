// Each nation's flag, drawn by rule on a canvas and used everywhere a nation is
// named: its seat at the table, the caption, the capital on the map.
// The flags are made up, like the nations. Each has its own layout, so they can
// be told apart by shape as well as by colour: the nation's ink (NATIONS[].col),
// ivory, and its crest.
import { NATIONS } from './map.js';
import { CRESTS } from './crests.js';

const IVORY = '#efe6cf', GOLD = '#e2b955';
const byKey = Object.fromEntries(NATIONS.map((n) => [n.key, n]));
// toward black (k < 0) or white (k > 0)
const shade = (hex, k) => {
  const n = parseInt(hex.slice(1), 16); const c = [n >> 16, (n >> 8) & 255, n & 255];
  const t = k < 0 ? 0 : 255, a = Math.abs(k);
  return `rgb(${c.map((x) => Math.round(x + (t - x) * a)).join(',')})`;
};

// The cloth, 36 by 24, in a box of 56 by 56 units centred on the origin; the pole stands at x = -16.5.
export const FLAG_PATH = 'M-15-19H21V5H-15Z';
const POLE_X = -16.5;

function crest(g, n, x, y, s, fill) {
  g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = fill; g.fill(new Path2D(CRESTS[n.crest])); g.restore();
}
const band = (g, fill, x, y, w, h) => { g.fillStyle = fill; g.fillRect(x, y, w, h); };

const LAYOUT = {
  starland(g, n) { // stripes, and the star in a dark canton
    band(g, IVORY, -15, -19, 36, 24);
    for (let i = 0; i < 3; i++) band(g, n.col, -15, -19 + i * 9.6, 36, 4.8);
    band(g, shade(n.col, -0.45), -15, -19, 16, 14.4);
    crest(g, n, -7, -11.6, 0.5, IVORY);
  },
  redland(g, n) { // an ivory hoist with the tower, the fly in two tones
    band(g, n.col, -15, -19, 36, 24);
    band(g, shade(n.col, -0.4), -15, -3, 36, 8);
    band(g, IVORY, -15, -19, 13, 24);
    crest(g, n, -8.5, -7, 0.5, shade(n.col, -0.25));
  },
  jadeland(g, n) { // the disc on a plain field
    band(g, n.col, -15, -19, 36, 24);
    crest(g, n, 3, -7, 0.78, GOLD);
  },
  lotusland(g, n) { // three bands, the lotus on the middle one
    band(g, n.col, -15, -19, 36, 7);
    band(g, IVORY, -15, -12, 36, 10);
    band(g, '#2f7d5c', -15, -2, 36, 7);
    crest(g, n, 3, -7.2, 0.44, shade(n.col, -0.2));
  },
  lionland(g, n) { // an off-centre cross
    band(g, shade(n.col, -0.3), -15, -19, 36, 24);
    band(g, IVORY, -5.5, -19, 6, 24); band(g, IVORY, -15, -10, 36, 6);
    band(g, GOLD, -4, -19, 3, 24); band(g, GOLD, -15, -8.5, 36, 3);
  },
  wheatland(g, n) { // the ear of wheat over a blue foot
    band(g, n.col, -15, -19, 36, 24);
    band(g, '#3f6f9e', -15, -1, 36, 6);
    crest(g, n, 3, -10, 0.72, '#5a3a1c');
  },
  sunland(g, n) { // the sun on ivory
    band(g, IVORY, -15, -19, 36, 24);
    g.fillStyle = n.col; g.beginPath(); g.arc(3, -7, 6.6, 0, 7); g.fill();
    band(g, n.col, -15, 2, 36, 3);
  },
  dunland(g, n) { // a dark hoist, the fly in sand with one stripe
    band(g, n.col, -15, -19, 36, 24);
    band(g, IVORY, -15, -9, 36, 4);
    band(g, '#2a211b', -15, -19, 11, 24);
    crest(g, n, -9.5, -7, 0.44, IVORY);
  },
};

function draw(g, n, poleTo) {
  let gr = g.createLinearGradient(POLE_X - 1.1, 0, POLE_X + 1.1, 0); gr.addColorStop(0, '#f3e7c4'); gr.addColorStop(1, '#7a6238');
  g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 6; g.shadowOffsetY = 2;
  g.fillStyle = gr; g.fillRect(POLE_X - 1.1, -21.5, 2.2, poleTo + 21.5);
  g.beginPath(); g.arc(POLE_X, -22, 1.9, 0, 7); g.fill();
  if (poleTo < 30) g.fillRect(POLE_X - 5, poleTo - 1.6, 10, 2.4); // a desk flag has a foot
  const p = new Path2D(FLAG_PATH); g.fillStyle = '#000'; g.fill(p); g.restore();
  g.save(); g.clip(p); LAYOUT[n.key](g, n);
  // cloth: soft folds
  gr = g.createLinearGradient(-15, 0, 21, 0);
  gr.addColorStop(0, 'rgba(0,0,0,.18)'); gr.addColorStop(0.18, 'rgba(255,255,255,.10)'); gr.addColorStop(0.45, 'rgba(0,0,0,.10)'); gr.addColorStop(0.7, 'rgba(255,255,255,.12)'); gr.addColorStop(1, 'rgba(0,0,0,.22)');
  g.fillStyle = gr; g.fillRect(-15, -19, 36, 24); g.restore();
  g.lineWidth = 0.6; g.strokeStyle = 'rgba(0,0,0,.7)'; g.stroke(p);
}

// A desk flag in a box of 56 by 56 units. Planted (for the map): the box is 56
// by 72 and the pole runs to its foot; `anchorX` says where along the width.
const cache = {};
export function flagCanvas(key, planted = false) {
  const id = key + (planted ? '+' : '');
  if (cache[id]) return cache[id];
  const U = 5, c = document.createElement('canvas'); c.width = 56 * U; c.height = (planted ? 72 : 56) * U;
  const g = c.getContext('2d'); g.scale(U, U); g.translate(28, 28);
  draw(g, byKey[key], planted ? 44 : 18);
  c.anchorX = (28 + POLE_X) / 56;
  return (cache[id] = c);
}
const urls = {};
export const flagUrl = (key) => urls[key] || (urls[key] = flagCanvas(key).toDataURL());
