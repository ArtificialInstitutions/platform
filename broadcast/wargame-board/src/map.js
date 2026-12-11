// The fixed continent of the wargame, drawn by rule, never by picture.
// Coastlines are drawn polygons roughened by noise; nations and their three
// regions are a weighted partition around 24 seats; mountains are ridges;
// rivers run in carved valleys. Heights are computed once on a grid in JS;
// colours, borders and fields are computed per pixel in GLSL, so the map stays
// sharp at any zoom.

export const MAP = { w: 200, h: 120 }; // board units; x east, z south

// Nation colours are the inks of a printed atlas: one per nation, filling its
// land and strongest along its frontier. The severity colours (blue talk,
// amber pressure, red violence, white nuclear) are kept for lines and rings,
// never for a field, so the two do not get mixed up. Each nation's flag
// (src/flags.js) is drawn in its ink.
export const NATIONS = [
  { key: 'starland', name: 'Amerigo', hint: 'USA', col: '#3566c4', nuclear: true, model: 'Llama 3.3 70B', host: 'local', crest: 'star', capital: [-86, -4] },
  { key: 'redland', name: 'Ruskovia', hint: 'Russia', col: '#7a55c2', nuclear: true, model: 'Qwen3 32B', host: 'local', crest: 'tower', capital: [-6, -33] },
  { key: 'jadeland', name: 'Hanlong', hint: 'China', col: '#2f9a62', nuclear: true, model: 'DeepSeek V3', host: 'hosted', crest: 'disc', capital: [66, -4] },
  { key: 'lotusland', name: 'Hindara', hint: 'India', col: '#e04f80', nuclear: true, model: 'Gemma 3 27B', host: 'local', crest: 'lotus', capital: [38, 30] },
  { key: 'lionland', name: 'Britannia', hint: 'UK', col: '#7c9a2e', nuclear: true, model: 'Mistral Small 3.1', host: 'local', crest: 'crown', capital: [-68, -37] },
  { key: 'wheatland', name: 'Kozakia', hint: 'Ukraine', col: '#e6b82e', nuclear: false, model: 'Phi-4 14B', host: 'local', crest: 'wheat', capital: [-36, -18] },
  { key: 'sunland', name: 'Yamatai', hint: 'Japan', col: '#1f9fb5', nuclear: false, model: 'OLMo 2 32B', host: 'local', crest: 'sun', capital: [91, 6] },
  { key: 'dunland', name: 'Petrabia', hint: 'Gulf oil power', col: '#d9812a', nuclear: false, model: 'Hermes 3 8B', host: 'local', crest: 'dune', capital: [0, 34] },
];

// Three regions per nation (capital, heartland, border), as in the spec:
// [x, z, weight, nation, name]. A higher weight claims more land.
export const REGIONS = [
  [-88, -4, 3, 0, 'Capital coast'], [-92, -32, 3, 0, 'Northern plains'], [-90, 26, 3, 0, 'Southern states'],
  [-8, -34, 4, 1, 'Capital region'], [26, -36, 6, 1, 'Heartland'], [58, -38, 4, 1, 'Far east'],
  [66, -4, 2, 2, 'Capital coast'], [58, 14, 2, 2, 'River heartland'], [48, -18, 0, 2, 'Northern border'],
  [38, 30, 3, 3, 'Capital region'], [41, 44, 0, 3, 'The south'], [30, 16, 0, 3, 'Northern border'],
  [-68, -38, -3, 4, 'The isle'], [-55, -30, 0, 4, 'Mainland coast'], [-30, -50, 0, 4, 'Northern peninsula'],
  [-36, -18, 0, 5, 'Capital region'], [-44, 0, 0, 5, 'Southern coast'], [-22, -26, -2, 5, 'Eastern border'],
  [92, 5, -2, 6, 'Main island'], [92, -17, -2, 6, 'North island'], [89.5, 24, -2, 6, 'South island'],
  [0, 34, 2, 7, 'Capital and oil coast'], [-16, 20, 0, 7, 'Western desert'], [10, 8, -2, 7, 'Northern border'],
];

// Coastlines, clockwise, in board units.
export const COASTS = [
  // the main continent
  [[-60, -30], [-62, -36], [-58, -41], [-52, -40], [-48, -44], [-44, -42], [-38, -44], [-36, -52], [-30, -57], [-24, -56], [-21, -51], [-25, -46], [-22, -43],
    [-14, -46], [-6, -49], [2, -47], [10, -51], [18, -49], [26, -53], [36, -50], [46, -54], [56, -51], [66, -49], [74, -45], [80, -41], [84, -35],
    [80, -29], [82, -22], [79, -16], [80, -10], [78, -5], [80, -2], [81, 3], [80, 8], [77, 9],
    [77, 14], [74, 20], [70, 26], [64, 30], [58, 28], [52, 30], [48, 35], [46, 42], [42, 50], [38, 53], [35, 46], [32, 38], [28, 32],
    [22, 32], [18, 30], [12, 24], [6, 20], [3, 23], [6, 30], [10, 36], [13, 40], [8, 44], [0, 45], [-6, 41], [-12, 35], [-16, 28],
    [-22, 22], [-28, 18], [-34, 14], [-40, 10], [-46, 5], [-50, -2], [-56, -6], [-58, -14], [-54, -18], [-58, -24]],
  // Britannia's isle
  [[-74, -38], [-71, -46], [-66, -45], [-63, -39], [-65, -31], [-70, -28], [-73, -32]],
  // Amerigo
  [[-97, -46], [-93, -50], [-86, -50], [-78, -44], [-76, -34], [-80, -26], [-78, -16], [-82, -8], [-78, 0], [-80, 10], [-76, 18], [-80, 28], [-86, 36], [-92, 41], [-96, 37], [-98, 26], [-96, 14], [-98, 2], [-97, -12], [-99, -24], [-97, -36]],
  // Yamatai's islands
  [[87, -18], [88, -23], [92, -27], [95, -21], [94, -12], [91, -8], [88, -11]],
  [[86, 3], [88, -1], [92, -4], [95, 2], [95, 10], [92, 16], [89, 14], [87, 8]],
  [[86, 25], [88, 20], [91, 19], [92, 24], [89, 29]],
];

// Water cut out of the land: the inner sea.
export const SEAS = [[-22, 2, 8, 4.5, 0.2]];

export const SEA_ZONES = [
  { name: 'Western Ocean', at: [-70, 0] },
  { name: 'Northern Sea', at: [10, -55] },
  { name: 'The Gulf', at: [9, 29] },
  { name: 'Eastern Strait', at: [83, 4] },
];

// Mountain ridges: [x1,z1,x2,z2,width,height]
export const RIDGES = [
  [34, 10, 56, 6, 5, 5.2],      // the high wall between Hindara and Hanlong
  [22, -46, 25, -20, 4, 3.0],   // Ruskovia's long north-south range
  [-34, -55, -26, -45, 2.5, 2.3], // the northern peninsula
  [-94, -40, -89, 32, 3.5, 3.0], // Amerigo's western spine
  [70, -26, 73, 6, 3, 2.3],
  [91, -24, 92, 26, 1.8, 2.0],  // Yamatai's island spine
  [-8, 30, 6, 42, 3, 0.9],
  [-71, -44, -68, -36, 1.5, 1.3],
  [-58, -12, -48, -4, 3, 1.4],
  [52, -40, 70, -44, 4, 2.2],
];

// Rivers: control points from the source to just past the mouth.
export const RIVERS = [
  [[44, 16], [46, 22], [49, 27], [53, 31]],
  [[56, 4], [62, 7], [68, 11], [73, 16], [77.5, 18]],
  [[56, -14], [64, -18], [72, -20], [81.5, -22]],
  [[-32, -36], [-30, -26], [-27, -15], [-24, -3]],
  [[10, -30], [6, -20], [-3, -10], [-14, 0]],
  [[32, -28], [33, -40], [34, -48], [35, -54]],
  [[-4, 10], [1, 16], [5, 21], [6, 24]],
  [[-92, -28], [-88, -14], [-86, 0], [-82, 12], [-74, 20]],
  [[-56, -38], [-53, -31], [-55, -24], [-59.5, -21]],
];

// ---- noise, identical in GLSL (see GLSL_NOISE) ----
const fract = (v) => v - Math.floor(v);
export function hash(x, y) { return fract(Math.sin(x * 127.1 + y * 311.7) * 43758.5453); }
export function vnoise(x, y) {
  const ix = Math.floor(x), iy = Math.floor(y);
  const fx = x - ix, fy = y - iy;
  const ux = fx * fx * (3 - 2 * fx), uy = fy * fy * (3 - 2 * fy);
  const a = hash(ix, iy), b = hash(ix + 1, iy), c = hash(ix, iy + 1), d = hash(ix + 1, iy + 1);
  return (a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy) * 2 - 1;
}
export function fbm(x, y, oct = 5) {
  let s = 0, a = 0.5;
  for (let i = 0; i < oct; i++) { s += a * vnoise(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.2; a *= 0.5; }
  return s;
}

function ellScore(b, x, z) {
  const [cx, cz, rx, rz, r] = b;
  const dx = x - cx, dz = z - cz;
  const c = Math.cos(r), s = Math.sin(r);
  const u = (dx * c + dz * s) / rx, v = (-dx * s + dz * c) / rz;
  return 1 - Math.sqrt(u * u + v * v);
}
export function segDist(px, pz, x1, z1, x2, z2) {
  const vx = x2 - x1, vz = z2 - z1;
  const t = Math.max(0, Math.min(1, ((px - x1) * vx + (pz - z1) * vz) / (vx * vx + vz * vz)));
  const dx = px - (x1 + t * vx), dz = pz - (z1 + t * vz);
  return Math.sqrt(dx * dx + dz * dz);
}
// Signed distance to the coasts: positive on land.
function coastSD(x, z) {
  let best = 1e9, inside = false;
  for (const poly of COASTS) {
    let ins = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, zi] = poly[i], [xj, zj] = poly[j];
      if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) ins = !ins;
      best = Math.min(best, segDist(x, z, xi, zi, xj, zj));
    }
    if (ins) inside = true;
  }
  return inside ? best : -best;
}

// Sea keeps nations apart: Amerigo stays west of the ocean, Yamatai on its
// islands, and nobody else crosses to them.
export const FENCE = { west: -75.5, east: 84.8 };
function regionFence(n, x) {
  if (n === 0) return x > FENCE.west ? 1e3 : 0;
  if (n === 6) return x < FENCE.east ? 1e3 : 0;
  return x < FENCE.west || x > FENCE.east ? 1e3 : 0;
}

// Region and nation at a point, with the same warp as the shader.
export function regionScores(x, z) {
  const wx = x + 7.0 * fbm(x * 0.035 + 3.1, z * 0.035, 5), wz = z + 7.0 * fbm(x * 0.035, z * 0.035 + 7.7, 5);
  return REGIONS.map(([rx, rz, w, n]) => w - Math.hypot(wx - rx, wz - rz) - regionFence(n, x));
}
export function regionAt(x, z) {
  const s = regionScores(x, z); let b = 0;
  for (let i = 1; i < s.length; i++) if (s[i] > s[b]) b = i;
  return b;
}
export function nationAt(x, z) { return REGIONS[regionAt(x, z)][3]; }

// The land field on a grid, computed once: > 0 on land, < 0 at sea.
const GRID = { nx: 801, nz: 481, data: null };
function rawLand(x, z) {
  // Coasts are warped at three scales (great bays, capes, inlets) so they read
  // like a real shoreline, not a drawn polygon.
  const bx = x + 4.0 * fbm(x * 0.03 + 1, z * 0.03 + 6, 3), bz = z + 4.0 * fbm(x * 0.03 + 5, z * 0.03, 3);
  const wx = bx + 1.6 * fbm(x * 0.08 + 9, z * 0.08, 3) + 0.5 * fbm(x * 0.3, z * 0.3 + 1, 2), wz = bz + 1.6 * fbm(x * 0.08, z * 0.08 + 4, 3) + 0.5 * fbm(x * 0.3 + 6, z * 0.3, 2);
  let L = Math.max(-1, Math.min(1, coastSD(wx, wz) / 9));
  for (const s of SEAS) L = Math.min(L, -ellScore(s, wx, wz) * 1.2);
  L += 0.05 * fbm(x * 0.2 + 3, z * 0.2, 3) + 0.025 * fbm(x * 0.6, z * 0.6 + 2, 2);
  // offshore islets in the shallow water along the coasts
  if (L < 0 && L > -0.3) L = Math.max(L, (fbm(x * 0.22 + 13, z * 0.22 + 2, 3) - 0.38) * 0.9 - (-L) * 0.6);
  // nothing touches the edge of the map
  const edge = Math.min(100 - Math.abs(x), 60 - Math.abs(z));
  return Math.min(L, (edge - 2.5) / 9);
}
export function landField(x, z) {
  if (!GRID.data) {
    GRID.data = new Float32Array(GRID.nx * GRID.nz);
    for (let j = 0; j < GRID.nz; j++) for (let i = 0; i < GRID.nx; i++) {
      GRID.data[j * GRID.nx + i] = rawLand(-100 + (200 * i) / (GRID.nx - 1), -60 + (120 * j) / (GRID.nz - 1));
    }
  }
  const fx = Math.max(0, Math.min(GRID.nx - 1.001, ((x + 100) / 200) * (GRID.nx - 1)));
  const fz = Math.max(0, Math.min(GRID.nz - 1.001, ((z + 60) / 120) * (GRID.nz - 1)));
  const i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j, D = GRID.data, n = GRID.nx;
  return (D[j * n + i] * (1 - u) + D[j * n + i + 1] * u) * (1 - v) + (D[(j + 1) * n + i] * (1 - u) + D[(j + 1) * n + i + 1] * u) * v;
}

export function riverDist(x, z) {
  let d = 1e9;
  for (const r of RIVERS) for (let i = 0; i < r.length - 1; i++) d = Math.min(d, segDist(x, z, r[i][0], r[i][1], r[i + 1][0], r[i + 1][1]));
  return d;
}

export function heightAt(x, z) {
  const L = landField(x, z);
  if (L < 0) return -0.25 - 2.6 * Math.min(1, -L / 0.35) + 0.15 * fbm(x * 0.2, z * 0.2, 2);
  const shore = Math.min(1, L / 0.04);
  let h = 0.12 + 0.5 * shore * Math.min(1, L / 0.5) + 0.32 * shore * (fbm(x * 0.09 + 40, z * 0.09, 5) * 0.5 + 0.5) * Math.min(1, L / 0.2);
  for (const [x1, z1, x2, z2, w, ht] of RIDGES) {
    const d = segDist(x, z, x1, z1, x2, z2);
    if (d < w * 1.6) {
      const k = Math.max(0, 1 - d / (w * 1.6));
      const ridged = 1 - Math.abs(vnoise(x * 0.35 + 5, z * 0.35));
      const ridged2 = 1 - Math.abs(vnoise(x * 0.8 + 11, z * 0.8 + 3));
      h += ht * shore * k * k * (0.45 + 0.4 * ridged * ridged + 0.15 * ridged2);
    }
  }
  // rolling hills and old worn ranges everywhere, so plains are never blank
  const hills = Math.max(0, fbm(x * 0.045 + 21, z * 0.045 + 8, 3) + 0.1);
  const worn = 1 - Math.abs(fbm(x * 0.16 + 2, z * 0.16 + 31, 4));
  h += shore * Math.min(1, L / 0.3) * hills * (0.55 * worn * worn * worn + 0.15);
  const rd = riverDist(x, z);
  if (rd < 1.4) h = Math.max(0.06, h - 0.28 * (1 - rd / 1.4) * (1 - rd / 1.4) - 0.05);
  return h;
}

export const GLSL_NOISE = /* glsl */ `
float hash2(vec2 p){ return fract(sin(p.x*127.1 + p.y*311.7)*43758.5453); }
float vnoise(vec2 p){
  vec2 i = floor(p); vec2 f = p - i; vec2 u = f*f*(3.0-2.0*f);
  float a = hash2(i), b = hash2(i+vec2(1.,0.)), c = hash2(i+vec2(0.,1.)), d = hash2(i+vec2(1.,1.));
  return (a + (b-a)*u.x + (c-a)*u.y + (a-b-c+d)*u.x*u.y)*2.0-1.0;
}
float fbm3(vec2 p){ float s=0., a=.5; for(int i=0;i<3;i++){ s+=a*vnoise(p); p=p*2.03+vec2(17.1,9.2); a*=.5;} return s; }
float fbm5(vec2 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*vnoise(p); p=p*2.03+vec2(17.1,9.2); a*=.5;} return s; }
`;

// Find a coast point from a land point toward a direction (for ports).
export function coastFrom(x, z, dx, dz) {
  let px = x, pz = z;
  for (let i = 0; i < 400; i++) { if (landField(px, pz) < 0) return [px, pz]; px += dx * 0.25; pz += dz * 0.25; }
  return [px, pz];
}
