// The fixed continent of the wargame, drawn by rule, never by picture.
// Land, nations and height come from a few ellipses and smooth noise, so the
// map stays sharp at any zoom. The same functions run in JS (heights, pieces)
// and in GLSL (colours, borders): keep the two in step.

export const MAP = { w: 200, h: 120 }; // board units; x east, z south

// Nation colours stay clear of the severity colours (blue calm, amber
// posturing, red violence, white nuclear): they are heraldic tints.
export const NATIONS = [
  { key: 'starland', name: 'Starland', hint: 'USA', col: '#7a74c9', nuclear: true, model: 'Llama 3.3 70B', host: 'local', crest: 'star',
    blobs: [[-88, -8, 13, 32, 0.15], [-82, 24, 9, 12, -0.3]], capital: [-86, -4] },
  { key: 'redland', name: 'Redland', hint: 'Russia', col: '#9a5a86', nuclear: true, model: 'Qwen3 32B', host: 'local', crest: 'tower',
    blobs: [[-4, -35, 30, 14, 0.05], [36, -36, 28, 13, -0.05], [14, -22, 22, 10, 0]], capital: [-6, -31] },
  { key: 'jadeland', name: 'Jadeland', hint: 'China', col: '#4f9e7a', nuclear: true, model: 'DeepSeek V3', host: 'hosted', crest: 'disc',
    blobs: [[64, 4, 14, 20, 0.1], [54, -9, 13, 10, 0]], capital: [62, 2] },
  { key: 'lotusland', name: 'Lotusland', hint: 'India', col: '#c27a8e', nuclear: true, model: 'Gemma 3 27B', host: 'local', crest: 'lotus',
    blobs: [[33, 22, 13, 15, 0.2], [37, 40, 7, 10, 0]], capital: [31, 19] },
  { key: 'lionland', name: 'Lionland', hint: 'UK', col: '#8f9a4a', nuclear: true, model: 'Mistral Small 3.1', host: 'local', crest: 'crown',
    blobs: [[-53, -28, 9, 12, 0.4], [-67, -34, 5, 9, 0.3]], capital: [-52, -30] },
  { key: 'wheatland', name: 'Wheatland', hint: 'Ukraine', col: '#c8b46e', nuclear: false, model: 'Phi-4 14B', host: 'local', crest: 'wheat',
    blobs: [[-36, -17, 12, 11, 0.1]], capital: [-36, -18] },
  { key: 'sunland', name: 'Sunland', hint: 'Japan', col: '#4fa6b8', nuclear: false, model: 'OLMo 2 32B', host: 'local', crest: 'sun',
    blobs: [[91, -14, 3.6, 11, 0.35], [92, 7, 3.6, 9, -0.2], [89, 24, 2.8, 6, 0.4]], capital: [92, 4] },
  { key: 'dunland', name: 'Dunland', hint: 'Gulf oil power', col: '#b98d5a', nuclear: false, model: 'Hermes 3 8B', host: 'local', crest: 'dune',
    blobs: [[-12, 9, 19, 15, -0.2], [9, 19, 12, 12, 0.3]], capital: [-15, 7] },
];

// The land itself: one continent, Starland across the ocean, islands.
export const LAND = [
  [-12, -31, 52, 17, 0.04], [40, -30, 40, 16, -0.06], [4, 4, 30, 19, -0.12],
  [34, 18, 15, 19, 0.2], [38, 40, 7, 10, 0.05], [62, 3, 17, 23, 0.1],
  [18, -12, 34, 10, 0], [50, -12, 14, 9, 0],
  [-50, -22, 12, 13, 0.4], [-34, -9, 15, 12, 0], [-68, -35, 5, 9, 0.3],
  [-88, -8, 13, 32, 0.15], [-82, 24, 9, 12, -0.3],
  [91, -14, 3.6, 11, 0.35], [92, 7, 3.6, 9, -0.2], [89, 24, 2.8, 6, 0.4],
];

// Bits of sea cut out of the land: the Gulf, the Eastern Strait, inlets.
export const SEAS = [
  [8, 30, 9, 7, 0.3],      // the Gulf
  [-18, -4, 8, 4.5, 0.2],  // the inner sea
  [20, 38, 11, 10, 0],     // the southern bay
  [-62, -12, 6, 8, 0.5],   // the western bight
];

// Mountain ridges: [x1,z1,x2,z2,width,height]
export const RIDGES = [
  [40, 8, 56, 14, 5, 5.5],     // the high wall between Lotusland and Jadeland
  [20, -48, 52, -44, 5, 3.6],  // Redland's northern range
  [-90, -30, -84, 20, 3.5, 3.2], // Starland's western spine
  [-20, -44, -4, -46, 4, 2.4],
  [70, -8, 74, 16, 3, 2.6],
  [92, -20, 91, 12, 2, 2.4],   // Sunland's island spine
];

export const SEA_ZONES = [
  { name: 'Western Ocean', at: [-70, 0] },
  { name: 'Northern Sea', at: [10, -55] },
  { name: 'The Gulf', at: [3, 31] },
  { name: 'Eastern Strait', at: [83, 4] },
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

function blobScore(b, x, z) {
  const [cx, cz, rx, rz, r] = b;
  const dx = x - cx, dz = z - cz;
  const c = Math.cos(r), s = Math.sin(r);
  const u = (dx * c + dz * s) / rx, v = (-dx * s + dz * c) / rz;
  return 1 - Math.sqrt(u * u + v * v);
}

// Score of each nation at a point; the winner owns it.
export function nationScores(x, z) {
  const wx = x + 3.0 * fbm(x * 0.05 + 3.1, z * 0.05, 3), wz = z + 3.0 * fbm(x * 0.05, z * 0.05 + 7.7, 3);
  return NATIONS.map((n) => Math.max(...n.blobs.map((b) => blobScore(b, wx, wz))));
}
export function nationAt(x, z) {
  const s = nationScores(x, z);
  let best = 0;
  for (let i = 1; i < s.length; i++) if (s[i] > s[best]) best = i;
  return best;
}

// > 0 on land, < 0 at sea.
export function landField(x, z) {
  const wx = x + 4 * fbm(x * 0.03 + 9, z * 0.03, 3), wz = z + 4 * fbm(x * 0.03, z * 0.03 + 4, 3);
  let m = -1;
  for (const b of LAND) m = Math.max(m, blobScore(b, wx, wz));
  for (const s of SEAS) m = Math.min(m, -blobScore(s, wx, wz) * 1.4);
  return m + 0.2 * fbm(x * 0.06, z * 0.06, 5) + 0.07 * fbm(x * 0.22 + 3, z * 0.22, 3) + 0.02;
}

function segDist(px, pz, x1, z1, x2, z2) {
  const vx = x2 - x1, vz = z2 - z1;
  const t = Math.max(0, Math.min(1, ((px - x1) * vx + (pz - z1) * vz) / (vx * vx + vz * vz)));
  const dx = px - (x1 + t * vx), dz = pz - (z1 + t * vz);
  return Math.sqrt(dx * dx + dz * dz);
}

export function heightAt(x, z) {
  const L = landField(x, z);
  if (L < 0) {
    // sea floor: shelves then deep water
    return -0.25 - 2.6 * Math.min(1, -L / 0.35) + 0.15 * fbm(x * 0.2, z * 0.2, 2);
  }
  const shore = Math.min(1, L / 0.05);
  let h = 0.12 + 0.55 * shore * Math.min(1, L / 0.5) + 0.35 * shore * (fbm(x * 0.09 + 40, z * 0.09, 5) * 0.5 + 0.5) * Math.min(1, L / 0.25);
  for (const [x1, z1, x2, z2, w, ht] of RIDGES) {
    const d = segDist(x, z, x1, z1, x2, z2);
    if (d < w * 1.6) {
      const k = Math.max(0, 1 - d / (w * 1.6));
      const ridged = 1 - Math.abs(vnoise(x * 0.35 + 5, z * 0.35));
      const ridged2 = 1 - Math.abs(vnoise(x * 0.8 + 11, z * 0.8 + 3));
      h += ht * shore * k * k * (0.45 + 0.4 * ridged * ridged + 0.15 * ridged2);
    }
  }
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

// Flattened blobs for the shader: vec4(cx,cz,rx,rz), and vec2(rot, nation)
export function blobUniforms() {
  const a = [], b = [];
  NATIONS.forEach((n, i) => n.blobs.forEach((bl) => { a.push(bl[0], bl[1], bl[2], bl[3]); b.push(bl[4], i); }));
  return { blobA: a, blobB: b, count: a.length / 4 };
}

// Find a coast point from a land point toward a direction (for ports).
export function coastFrom(x, z, dx, dz) {
  let px = x, pz = z;
  for (let i = 0; i < 400; i++) { if (landField(px, pz) < 0) return [px, pz]; px += dx * 0.25; pz += dz * 0.25; }
  return [px, pz];
}
