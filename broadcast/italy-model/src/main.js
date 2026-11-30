import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { Pass, FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import ITA from './italy.json';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { LAND_V, LAND_F, TOON_V, TOON_F, SHADOW_V, SHADOW_F, HAZE_F, SOFT_F, PASS_V } from './glsl.js';

const $ = id => document.getElementById(id);
const LOW = location.hash === '#low' || Math.min(innerWidth, innerHeight) < 560;
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp;
const sst = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const ease = (cur, target, k, dt) => cur + (target - cur) * (1 - Math.exp(-k * dt));
const pickOf = a => a[Math.floor(Math.random() * a.length)];
let seed = 11; const srand = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const spick = a => a[Math.floor(srand() * a.length)];

const canvas = $('scene');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, LOW ? 1.5 : 2)); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
const scene = new THREE.Scene(); const BG = new THREE.Color('#d9dee3'); scene.background = BG;
const camera = new THREE.PerspectiveCamera(30, 1, 0.02, 40);

const SX = 2.079, SZ = 2.6, EX = 3.5, INK = '#1b181f', SEAL_NO = '0047', YELLOW = '#f5e61b', SPICE = '#e4631b';
// A match is 48 years in four parts of 12; everyone may revise their constitution at the three moments between them.
const MATCH = 48, SPAN = 12, END = ITA.start + MATCH - 1, REVISE = [1, 2, 3].map(k => ITA.start + k * SPAN);
let META, K, hm, HW, HH, landA, italyA, LW, LH, scarC, scarX;
const ll2m = (lat, lon) => [((lon - META.lon0) / (META.lon1 - META.lon0) - 0.5) * SX, ((META.lat1 - lat) / (META.lat1 - META.lat0) - 0.5) * SZ];
function elev(u, vt) { const x = clamp(u, 0, 1) * (HW - 1), y = clamp(vt, 0, 1) * (HH - 1), x0 = Math.floor(x), y0 = Math.floor(y), x1 = Math.min(HW - 1, x0 + 1), y1 = Math.min(HH - 1, y0 + 1), fx = x - x0, fy = y - y0;
  return (hm[y0 * HW + x0] * (1 - fx) + hm[y0 * HW + x1] * fx) * (1 - fy) + (hm[y1 * HW + x0] * (1 - fx) + hm[y1 * HW + x1] * fx) * fy; }
const landAt = (u, vt) => landA[Math.min(LH - 1, Math.floor(clamp(vt, 0, 1) * LH)) * LW + Math.min(LW - 1, Math.floor(clamp(u, 0, 1) * LW))] > 127;
const italyAt = (x, z) => { const u = x / SX + 0.5, vt = z / SZ + 0.5; return u > 0 && u < 1 && vt > 0 && vt < 1 && italyA[Math.floor(vt * LH) * LW + Math.floor(u * LW)] > 127; };
function groundY(x, z) { const u = x / SX + 0.5, vt = z / SZ + 0.5; const y = elev(u, vt) * K; return landAt(u, vt) ? Math.max(y, 0.0006) : Math.min(y, -0.0012); }
const surfY = (x, z) => Math.max(groundY(x, z), 0);   // the sea is drawn flat at zero

async function loadImage(url) { const r = await fetch(url); const b = await r.blob(); const im = new Image(); im.src = URL.createObjectURL(b); await im.decode(); return im; }
function pixels(im, w = im.naturalWidth, h = im.naturalHeight) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, w, h); return x.getImageData(0, 0, w, h).data; }
function field(im) { const t = new THREE.Texture(im); t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }

const U = { uBuild: { value: 0 }, uPaint: { value: 0 }, uTime: { value: 0 }, uSea: { value: 0 }, uScar: { value: null }, uSplit: { value: 0 }, uFrontZ: { value: -0.25 }, uGold: { value: 0 }, uLeft: { value: 0 } };
const sun = V3(-0.55, 0.62, 0.56).normalize(), uSun = { value: sun };
const world = new THREE.Group(); scene.add(world);
const S = { t: 0, T: 0, building: true, user: false, year: ITA.start, dec: null, hover: null, fly: null, cityK: 1 };
const cities = [], hits = [];
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _s = V3(), _p = V3(), _e = new THREE.Euler(), _c = new THREE.Color();
const keepA = m => Object.assign(m, { blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });

/* ---------------- materials for the miniatures ---------------- */
let toonN = 0;
function toon(color = '#ffffff', o = {}) { return new THREE.ShaderMaterial({ vertexShader: TOON_V, fragmentShader: TOON_F, vertexColors: !!o.vc, side: o.side || THREE.FrontSide,
  uniforms: { uColor: { value: new THREE.Color(color) }, uSun, uSeed: { value: (toonN++ * 0.137) % 1 }, uMode: { value: o.mode || 0 }, uWinW: { value: o.winW || 0.00075 }, uWinH: { value: o.winH || 0.00085 }, uArc: { value: o.arc || 8 }, uFlat: { value: o.flat ? 1 : 0 }, uAoH: { value: o.ao || 0 }, uGloss: { value: o.gloss || 0 } } }); }
const shadowMat = (base = 0) => keepA(new THREE.ShaderMaterial({ vertexShader: SHADOW_V, fragmentShader: SHADOW_F, transparent: true, depthWrite: true, uniforms: { uSun, uBase: { value: base }, uA: { value: 0.5 } } }));
const SHADOW_I = shadowMat();
function withShadow(mesh) { const sh = mesh.isInstancedMesh ? new THREE.InstancedMesh(mesh.geometry, SHADOW_I, mesh.count) : null; if (!sh) return null; sh.instanceMatrix = mesh.instanceMatrix; sh.frustumCulled = false; sh.renderOrder = 1; mesh.userData.shadow = sh; world.add(sh); return sh; }
const PART = { body: 0, fixed: 1, roof: 2, glass: 3, wall: 4 };
function G(geo, rgb = '#ffffff', part = PART.fixed, flat = false) { let g = geo.index ? geo.toNonIndexed() : geo; g.deleteAttribute('uv'); if (flat) g.computeVertexNormals(); const n = g.attributes.position.count, c = new Float32Array(n * 3), a = new Float32Array(n); _c.set(rgb);
  for (let i = 0; i < n; i++) { c[i * 3] = _c.r; c[i * 3 + 1] = _c.g; c[i * 3 + 2] = _c.b; a[i] = part; } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('aPart', new THREE.BufferAttribute(a, 1)); return g; }
const bx = (w, h, d, x = 0, y = 0, z = 0, rgb, part) => G(new THREE.BoxGeometry(w, h, d).translate(x, y, z), rgb, part);
const cyl = (rt, rb, h, seg, x = 0, y = 0, z = 0, rgb, part, flat) => G(new THREE.CylinderGeometry(rt, rb, h, seg).translate(x, y, z), rgb, part, flat);
const ROOFP = [-.5, 0, .5, .5, 0, .5, .5, 1, 0, -.5, 0, .5, .5, 1, 0, -.5, 1, 0, .5, 0, -.5, -.5, 0, -.5, -.5, 1, 0, .5, 0, -.5, -.5, 1, 0, .5, 1, 0, -.5, 0, -.5, -.5, 0, .5, -.5, 1, 0, .5, 0, .5, .5, 0, -.5, .5, 1, 0];
function gable(w, h, d, x, y, z, rgb, alongZ) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(ROOFP, 3)); g.computeVertexNormals(); if (alongZ) { g.scale(d, h, w); g.rotateY(Math.PI / 2); } else g.scale(w, h, d); g.translate(x, y, z); return G(g, rgb, PART.roof, true); }
const hip = (r, h, x, y, z, rgb) => G(new THREE.ConeGeometry(r, h, 4).rotateY(Math.PI / 4).translate(x, y + h / 2, z), rgb, PART.roof, true);
const TERRA = ['#c0603f', '#b6553a', '#c96d45', '#a94e36'];

/* ---------------- terrain: one sheet, land and sea drawn by rule ---------------- */
let landM;
function buildTerrain(ht, fld, masks, light) {
  const NX = LOW ? 360 : 640, NZ = LOW ? 340 : 600;
  const g = new THREE.PlaneGeometry(SX, SZ, NX, NZ); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, d = new Float32Array(p.count); const [rx, rz] = ll2m(41.9, 12.5);
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, groundY(x, z)); d[i] = clamp(Math.hypot(x - rx, z - rz) / 2.0 * 0.8 + srand() * 0.12 + 0.04 * Math.sin(x * 9) * Math.cos(z * 7), 0, 1); }
  g.setAttribute('aDelay', new THREE.BufferAttribute(d, 1)); g.deleteAttribute('normal'); g.computeBoundingSphere(); g.boundingSphere.radius += 0.2;
  landM = new THREE.ShaderMaterial({ vertexShader: LAND_V, fragmentShader: LAND_F, uniforms: { uHt: { value: ht }, uFld: { value: fld }, uMasks: { value: masks }, uLight: { value: light }, uScar: U.uScar, uHtSize: { value: new THREE.Vector2(HW, HH) }, uFldSize: { value: new THREE.Vector2(fld.image.naturalWidth, fld.image.naturalHeight) }, uMaskSize: { value: new THREE.Vector2(masks.image.naturalWidth, masks.image.naturalHeight) },
    uK: { value: K }, uSun, uBuild: U.uBuild, uPaint: U.uPaint, uSea: U.uSea, uTime: U.uTime, uSplit: U.uSplit, uFrontZ: U.uFrontZ, uGold: U.uGold, uLeft: U.uLeft } });
  world.add(new THREE.Mesh(g, landM));
  // the cut sides of the slab: earth under the land, water where the sea is
  const BASE = -0.045, earth = [], ecol = [];
  const edge = (x0, z0, x1, z1, n) => { for (let i = 0; i < n; i++) { const a = i / n, b = (i + 1) / n, xa = lerp(x0, x1, a), za = lerp(z0, z1, a), xb = lerp(x0, x1, b), zb = lerp(z0, z1, b), ga = groundY(xa, za), gb = groundY(xb, zb), ya = Math.max(ga, 0), yb = Math.max(gb, 0);
    earth.push(xa, ya, za, xb, yb, zb, xb, BASE, zb, xa, ya, za, xb, BASE, zb, xa, BASE, za); const c = sea => sea ? [0.02, 0.13, 0.22] : [0.16, 0.11, 0.07], cb = sea => sea ? [0.006, 0.04, 0.10] : [0.07, 0.05, 0.035];
    ecol.push(...c(ga < 0), ...c(gb < 0), ...cb(gb < 0), ...c(ga < 0), ...cb(gb < 0), ...cb(ga < 0)); } };
  const hx = SX / 2, hz = SZ / 2; edge(-hx, hz, hx, hz, 400); edge(hx, hz, hx, -hz, 480); edge(hx, -hz, -hx, -hz, 400); edge(-hx, -hz, -hx, hz, 480);
  const eg = new THREE.BufferGeometry(); eg.setAttribute('position', new THREE.Float32BufferAttribute(earth, 3)); eg.setAttribute('color', new THREE.Float32BufferAttribute(ecol, 3));
  const sideM = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexColors: true, uniforms: { uBuild: U.uBuild }, vertexShader: `uniform float uBuild; varying vec3 vC; varying vec3 vP; void main(){ vC=color; vP=position; vec3 t=position; if(t.y>${BASE.toFixed(3)}+0.0001) t.y=mix(${BASE.toFixed(3)},t.y,smoothstep(0.55,1.0,uBuild)); gl_Position=projectionMatrix*modelViewMatrix*vec4(t,1.0); }`,
    fragmentShader: `varying vec3 vC; varying vec3 vP; void main(){ float band=0.5+0.5*sin(vP.y*700.0); gl_FragColor=vec4(vC*(0.9+0.2*band)*1.6,1.0); }` });
  world.add(new THREE.Mesh(eg, sideM));
  const base = new THREE.Mesh(new THREE.BoxGeometry(SX + 0.07, 0.06, SZ + 0.07), toon('#2b2420')); base.position.y = BASE - 0.03; world.add(base);
}

/* ---------------- stage: plinth, case ---------------- */
function buildStage() {
  const plinth = new THREE.Mesh(new THREE.BoxGeometry(SX + 0.34, 1.3, SZ + 0.34), toon('#e9e6de')); plinth.position.y = -0.105 - 0.65; scene.add(plinth);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: BG })); ground.position.y = -1.41; scene.add(ground);
  { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), gr = x.createRadialGradient(128, 128, 20, 128, 128, 128); gr.addColorStop(0, 'rgba(20,24,40,0.55)'); gr.addColorStop(0.55, 'rgba(20,24,40,0.25)'); gr.addColorStop(1, 'rgba(20,24,40,0)'); x.fillStyle = gr; x.fillRect(0, 0, 256, 256);
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 7.2).rotateX(-Math.PI / 2), keepA(new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }))); sh.position.set(0.5, -1.405, -0.4); scene.add(sh); }
  const CH = 0.62, cw = SX + 0.16, cd = SZ + 0.16, cy = -0.105 + CH / 2;
  const glassM = keepA(new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uA: { value: 0 } },
    vertexShader: `varying vec3 vN; varying vec3 vW; void main(){ vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform float uA; varying vec3 vN; varying vec3 vW; void main(){ vec3 V=normalize(cameraPosition-vW); vec3 N=normalize(vN); float f=pow(1.0-abs(dot(N,V)),3.0); vec3 R=reflect(-V,N*sign(dot(N,V)));
      float streak=smoothstep(0.86,1.0,sin(dot(R,vec3(2.6,4.4,1.7))*2.2+0.8))*0.012+smoothstep(0.9,1.0,sin(dot(R,vec3(-3.1,2.2,4.0))*1.7))*0.008; gl_FragColor=vec4(vec3(1.0),(0.003+0.10*f+streak)*uA); }` }));
  const glass = new THREE.Mesh(new THREE.BoxGeometry(cw, CH, cd), glassM); glass.position.y = cy; glass.renderOrder = 5; scene.add(glass); S.glass = glassM;
  const brass = toon('#a8823f', { gloss: 0.55 }); const t = 0.012, frame = new THREE.Group(); S.frame = frame; frame.visible = false;
  const bar = (w, h, d, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), brass); b.position.set(x, y, z); frame.add(b); };
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) bar(t, CH, t, sx * cw / 2, cy, sz * cd / 2);
  for (const sy of [-1, 1]) { for (const sz of [-1, 1]) bar(cw + t, t, t, 0, cy + sy * CH / 2, sz * cd / 2); for (const sx of [-1, 1]) bar(t, t, cd + t, sx * cw / 2, cy + sy * CH / 2, 0); }
  scene.add(frame);
  const c = document.createElement('canvas'); c.width = 1024; c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#0c0b09'; x.fillRect(0, 0, 1024, 256); x.fillStyle = '#f5e61b'; x.font = '800 170px "Saira Condensed", "Arial Narrow", sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; if ('letterSpacing' in x) x.letterSpacing = '28px'; x.fillText('ITALY', 512 + 14, 136);
  const pt = new THREE.CanvasTexture(c); pt.anisotropy = 8; pt.colorSpace = THREE.SRGBColorSpace;
  const plaque = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.11), new THREE.MeshBasicMaterial({ map: pt })); plaque.position.set(0, -0.33, (SZ + 0.34) / 2 + 0.002); scene.add(plaque);
}

/* ---------------- cities, landmarks, trees ---------------- */
const CITY = [['Rome', 41.9, 12.5, 2750], ['Milan', 45.46, 9.19, 1370], ['Naples', 40.85, 14.27, 910], ['Turin', 45.07, 7.69, 850], ['Palermo', 38.12, 13.36, 630], ['Genoa', 44.41, 8.93, 560], ['Bologna', 44.49, 11.34, 390], ['Florence', 43.77, 11.26, 360],
  ['Bari', 41.12, 16.87, 315], ['Catania', 37.5, 15.09, 300], ['Venice', 45.44, 12.33, 250], ['Verona', 45.44, 10.99, 255], ['Messina', 38.19, 15.55, 220], ['Padua', 45.41, 11.88, 205], ['Trieste', 45.65, 13.78, 200], ['Taranto', 40.47, 17.23, 190],
  ['Brescia', 45.54, 10.22, 195], ['Parma', 44.8, 10.33, 195], ['Modena', 44.65, 10.93, 185], ['Reggio Calabria', 38.11, 15.65, 170], ['Perugia', 43.11, 12.39, 162], ['Livorno', 43.55, 10.31, 153], ['Cagliari', 39.22, 9.12, 148], ['Foggia', 41.46, 15.54, 146],
  ['Rimini', 44.06, 12.57, 150], ['Salerno', 40.68, 14.76, 127], ['Sassari', 40.73, 8.56, 120], ['Pescara', 42.46, 14.21, 118], ['Bolzano', 46.5, 11.35, 107], ['Ancona', 43.62, 13.52, 99], ['Lecce', 40.35, 18.17, 94], ['Pisa', 43.72, 10.4, 89],
  ['Trento', 46.07, 11.12, 118], ['Bergamo', 45.7, 9.67, 120], ['Siena', 43.32, 11.33, 53], ["L'Aquila", 42.35, 13.4, 70], ['Potenza', 40.64, 15.8, 64], ['Catanzaro', 38.91, 16.59, 85], ['Aosta', 45.74, 7.32, 33], ['Udine', 46.06, 13.24, 98]];
const MAT = {};
const part = (geo, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); return m; };
const LAND = {
  Rome(g) { // the arena with its taller outer wall on one side, and the great dome with its colonnade
    const a = new THREE.Group(); const ring = (r, h, len, mat) => part(new THREE.CylinderGeometry(r, r, h, 48, 1, true, 0, len), mat, 0, h / 2, 0);
    a.add(ring(1, 0.5, Math.PI * 2, MAT.arcade), ring(0.78, 0.36, Math.PI * 2, MAT.arcadeIn), ring(1.06, 0.86, Math.PI * 1.25, MAT.arcade));
    a.add(part(new THREE.CylinderGeometry(0.76, 0.76, 0.03, 40), MAT.sand, 0, 0.02, 0), part(new THREE.TorusGeometry(1.03, 0.03, 4, 48, Math.PI * 1.25).rotateX(Math.PI / 2).rotateY(Math.PI * 0.75), MAT.marble, 0, 0.87, 0)); a.scale.set(1, 1, 0.8); a.position.set(0.9, 0, 0.3); g.add(a);
    const b = new THREE.Group(); b.add(part(new THREE.BoxGeometry(1.5, 0.5, 1.0), MAT.facade, 0, 0.25, 0), part(new THREE.BoxGeometry(1.6, 0.06, 1.1), MAT.marble, 0, 0.53, 0), part(new THREE.CylinderGeometry(0.42, 0.42, 0.34, 20), MAT.drum, 0, 0.73, 0));
    const dome = part(new THREE.SphereGeometry(0.42, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), MAT.lead, 0, 0.9, 0); dome.scale.y = 1.15; b.add(dome, part(new THREE.CylinderGeometry(0.07, 0.07, 0.18, 8), MAT.marble, 0, 1.44, 0), part(new THREE.ConeGeometry(0.08, 0.12, 8), MAT.lead, 0, 1.59, 0));
    for (const sx of [-1, 1]) { const arm = part(new THREE.TorusGeometry(0.62, 0.05, 5, 16, Math.PI * 0.8).rotateX(Math.PI / 2), MAT.marble, sx * 0.55, 0.12, 1.05); arm.rotation.y = sx > 0 ? -Math.PI * 0.4 : Math.PI * 0.6 + Math.PI; b.add(arm); }
    b.position.set(-1.3, 0, -0.5); g.add(b); },
  Florence(g) { g.add(part(new THREE.BoxGeometry(1.5, 0.5, 0.6), MAT.striped, -0.7, 0.25, 0), part(gable(1.5, 0.22, 0.62, 0, 0, 0, '#b6553a'), MAT.vc, -0.7, 0.5, 0), part(new THREE.CylinderGeometry(0.5, 0.5, 0.5, 8), MAT.striped, 0.3, 0.35, 0));
    const d = part(new THREE.SphereGeometry(0.5, 8, 10, 0, Math.PI * 2, 0, Math.PI / 2), MAT.dome, 0.3, 0.6, 0); d.scale.y = 1.35; g.add(d, part(new THREE.CylinderGeometry(0.07, 0.07, 0.22, 8), MAT.marble, 0.3, 1.36, 0), part(new THREE.ConeGeometry(0.08, 0.14, 8), MAT.marble, 0.3, 1.54, 0), part(new THREE.BoxGeometry(0.26, 1.5, 0.26), MAT.striped, -1.55, 0.75, 0.45), part(new THREE.BoxGeometry(0.3, 0.05, 0.3), MAT.marble, -1.55, 1.52, 0.45)); },
  Pisa(g) { const t = new THREE.Group(); for (let i = 0; i < 7; i++) { t.add(part(new THREE.CylinderGeometry(i === 6 ? 0.2 : 0.26, 0.26, 0.2, 18), i === 6 ? MAT.marble : MAT.arcadeS, 0, 0.1 + i * 0.22, 0)); if (i < 6) t.add(part(new THREE.CylinderGeometry(0.3, 0.3, 0.025, 18), MAT.stoneD, 0, 0.21 + i * 0.22, 0)); } t.rotation.z = -0.1; g.add(t, part(new THREE.BoxGeometry(1.1, 0.4, 0.5), MAT.facade, -1.1, 0.2, 0.2), part(gable(1.1, 0.2, 0.52, 0, 0, 0, '#8d8f93'), MAT.vc, -1.1, 0.4, 0.2));
    const dm = part(new THREE.SphereGeometry(0.2, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), MAT.dome, -0.9, 0.5, 0.2); g.add(dm); },
  Venice(g) { g.add(part(new THREE.BoxGeometry(0.3, 1.5, 0.3), MAT.brick, 0, 0.75, 0), part(new THREE.BoxGeometry(0.34, 0.2, 0.34), MAT.arcadeS, 0, 1.6, 0), part(new THREE.ConeGeometry(0.24, 0.5, 4).rotateY(Math.PI / 4), MAT.copper, 0, 1.95, 0), part(new THREE.BoxGeometry(0.9, 0.4, 0.7), MAT.facade, 0.8, 0.2, -0.3), part(new THREE.BoxGeometry(1.2, 0.34, 0.4), MAT.pink, 0.9, 0.17, 0.5));
    for (const [x, z] of [[0.6, -0.45], [1.0, -0.45], [0.8, -0.15], [0.6, -0.15], [1.0, -0.15]]) g.add(part(new THREE.SphereGeometry(0.17, 10, 8, 0, Math.PI * 2, 0, Math.PI / 2), MAT.lead, x, 0.4, z)); },
  Milan(g) { g.add(part(new THREE.BoxGeometry(1.6, 0.6, 0.8), MAT.gothic, 0, 0.3, 0), part(gable(1.6, 0.34, 0.82, 0, 0, 0, '#e9e6df'), MAT.vc, 0, 0.6, 0));
    for (let i = 0; i < 9; i++) for (const z of [-0.4, 0.4]) g.add(part(new THREE.ConeGeometry(0.04, 0.5 + (i % 2) * 0.12, 5), MAT.marble, -0.76 + i * 0.19, 0.85, z)); for (const z of [-0.3, -0.1, 0.1, 0.3]) g.add(part(new THREE.ConeGeometry(0.035, 0.4, 5), MAT.marble, 0.8, 0.8, z));
    g.add(part(new THREE.ConeGeometry(0.06, 1.1, 6), MAT.marble, 0.2, 1.4, 0), part(new THREE.BoxGeometry(0.16, 0.3, 0.16), MAT.marble, 0.2, 0.85, 0)); },
  Turin(g) { g.add(part(new THREE.BoxGeometry(0.7, 0.6, 0.7), MAT.facade, 0, 0.3, 0)); const d = part(new THREE.ConeGeometry(0.5, 0.75, 4).rotateY(Math.PI / 4), MAT.lead, 0, 0.97, 0); g.add(d, part(new THREE.BoxGeometry(0.16, 0.3, 0.16), MAT.arcadeS, 0, 1.45, 0), part(new THREE.ConeGeometry(0.05, 0.95, 6), MAT.lead, 0, 2.05, 0)); },
  Naples(g) { g.add(part(new THREE.BoxGeometry(1.0, 0.5, 0.7), MAT.stoneD, 0, 0.25, 0)); for (const [x, z] of [[-0.55, -0.4], [0.55, -0.4], [-0.55, 0.4], [0.55, 0.4], [0, 0.42]]) { g.add(part(new THREE.CylinderGeometry(0.2, 0.22, 0.75, 14), MAT.stoneD, x, 0.375, z), part(new THREE.CylinderGeometry(0.24, 0.2, 0.08, 14), MAT.stone, x, 0.79, z)); } },
  Bologna(g) { const a = part(new THREE.BoxGeometry(0.22, 2.3, 0.22), MAT.brick, 0, 1.15, 0), b = part(new THREE.BoxGeometry(0.26, 1.2, 0.26), MAT.brick, 0.45, 0.6, 0.1); b.rotation.z = -0.07; a.rotation.z = 0.02; g.add(a, b, part(new THREE.BoxGeometry(0.28, 0.06, 0.28), MAT.stone, 0.02, 2.3, 0)); },
  Genoa(g) { g.add(part(new THREE.BoxGeometry(0.34, 0.9, 0.34), MAT.stone, 0, 0.45, 0), part(new THREE.BoxGeometry(0.44, 0.06, 0.44), MAT.marble, 0, 0.93, 0), part(new THREE.BoxGeometry(0.24, 0.8, 0.24), MAT.stone, 0, 1.36, 0), part(new THREE.BoxGeometry(0.32, 0.05, 0.32), MAT.marble, 0, 1.78, 0), part(new THREE.CylinderGeometry(0.09, 0.09, 0.16, 8), MAT.gold, 0, 1.88, 0), part(new THREE.ConeGeometry(0.11, 0.14, 8), MAT.lead, 0, 2.03, 0)); },
};
const HOUSE = []; let trees = [], treeD = [];
function buildCities() {
  Object.assign(MAT, { stone: toon('#e4d9c2'), stoneD: toon('#d2c3a4'), marble: toon('#f3f0e8'), brick: toon('#b3684a', { mode: 3, arc: 5, winH: 0.4 }), dome: toon('#b9573c'), copper: toon('#7fa596', { gloss: 0.2 }), lead: toon('#8d909a', { gloss: 0.15 }), gold: toon('#e7c14a', { gloss: 0.4 }), sand: toon('#d8c391'), pink: toon('#e8b8a6', { mode: 3, arc: 9, winH: 0.17 }),
    arcade: toon('#e4d9c2', { mode: 2, arc: 12 / Math.PI, winH: 0.17, side: THREE.DoubleSide }), arcadeS: toon('#f3f0e8', { mode: 2, arc: 8 / Math.PI, winH: 0.2 }), arcadeIn: toon('#d2c3a4', { side: THREE.DoubleSide }), facade: toon('#eee6d6', { mode: 3, arc: 6, winH: 0.25 }), drum: toon('#eee6d6', { mode: 2, arc: 8 / Math.PI, winH: 0.34 }), striped: toon('#f1ede2', { mode: 3, arc: 7, winH: 0.25 }), gothic: toon('#efece6', { mode: 3, arc: 9, winH: 0.3 }), vc: toon('#ffffff', { vc: true }) });
  const W = '#ffffff';
  const variants = [
    mergeGeometries([bx(1, 1, 1, 0, 0.5, 0, W, PART.wall), gable(1.14, 0.5, 1.14, 0, 1, 0, TERRA[0]), bx(0.13, 0.42, 0.13, 0.26, 1.3, 0.22, '#9a5a42'), bx(0.2, 0.42, 0.03, 0, 0.21, 0.51, '#5b4636')]),
    mergeGeometries([bx(1, 1, 1, 0, 0.5, 0, W, PART.wall), bx(1.08, 0.06, 1.08, 0, 1.0, 0, '#efe6d4'), hip(0.76, 0.34, 0, 1.03, 0, TERRA[1]), bx(0.24, 0.5, 0.03, 0, 0.25, 0.51, '#4f3e33')]),
    mergeGeometries([bx(1, 1, 1, 0, 0.5, 0, W, PART.wall), bx(1.06, 0.05, 1.06, 0, 1.0, 0, '#d9d2c4'), bx(0.3, 0.16, 0.3, 0.2, 1.1, -0.15, '#cfc6b6'), bx(0.06, 0.2, 0.06, -0.3, 1.12, 0.25, '#8b8b8b')]),
    mergeGeometries([bx(1, 1, 0.55, 0, 0.5, -0.22, W, PART.wall), gable(1.12, 0.42, 0.66, 0, 1, -0.22, TERRA[2]), bx(0.5, 0.85, 0.6, -0.25, 0.425, 0.3, W, PART.wall), gable(0.58, 0.36, 0.7, -0.25, 0.85, 0.3, TERRA[0], true), bx(0.12, 0.36, 0.12, 0.3, 1.25, -0.2, '#9a5a42')]),
    mergeGeometries([bx(0.62, 1, 1.3, 0, 0.5, 0, W, PART.body), gable(0.7, 0.45, 1.36, 0, 1, 0, TERRA[3], true), bx(0.34, 2.1, 0.34, 0.5, 1.05, -0.45, W, PART.body), hip(0.3, 0.5, 0.5, 2.1, -0.45, TERRA[1]), bx(0.18, 0.45, 0.03, 0, 0.225, 0.66, '#4f3e33'), G(new THREE.CylinderGeometry(0.11, 0.11, 0.03, 10).rotateX(Math.PI / 2).translate(0, 0.78, 0.655), '#3a4a5c')]),
    mergeGeometries([bx(1, 1, 1, 0, 0.5, 0, '#a9cfe2', PART.glass), bx(1.04, 0.04, 1.04, 0, 1.0, 0, '#eef1f2'), bx(0.4, 0.12, 0.4, 0, 1.08, 0, '#d5dbde'), bx(0.02, 0.3, 0.02, 0.1, 1.28, 0.1, '#8b8b8b')]),
  ];
  const all = [], WALL = ['#f0e2c8', '#e8cda2', '#edc9ae', '#f6efe2', '#e3bb92', '#eedcb6', '#f3d7b9'];
  CITY.forEach(([name, lat, lon, pop], rank) => {
    const [x, z] = ll2m(lat, lon); const y = groundY(x, z); const R = 0.008 + Math.sqrt(pop) * 0.0007, N = Math.round((20 + pop * 0.14) * (LOW ? 0.6 : 1)), grid = srand() * Math.PI; const c = { name, x, y, z, R, rank, b: [], k: 0, pop, lm: null };
    const U0 = 0.0026;
    if (LAND[name]) { const g = new THREE.Group(); LAND[name](g); const sm = shadowMat(y); g.traverse(o => { if (o.isMesh && o.material !== sm) { const s = new THREE.Mesh(o.geometry, sm); s.renderOrder = 1; o.userData.sh = s; } }); g.traverse(o => { if (o.userData.sh) { o.add(o.userData.sh); } });
      g.scale.setScalar(U0 * 4); g.position.set(x, y, z); g.rotation.y = 0.5; world.add(g); c.lm = g; c.lmS = U0 * 4; }
    let tries = 0, churches = LAND[name] ? 0 : 1 + (pop > 300 ? 1 : 0); while (c.b.length < N && tries++ < N * 12) { const rr = R * Math.pow(srand(), 0.75), an = srand() * 6.283, bx_ = x + Math.cos(an) * rr, bz = z + Math.sin(an) * rr; if (c.lm && rr < Math.max(R * 0.3, 0.014)) continue;
      const u = bx_ / SX + 0.5, vt = bz / SZ + 0.5; if (!landAt(u, vt)) continue; const by = groundY(bx_, bz); if (by < 0.0004 || Math.abs(by - y) > 0.006) continue;
      const cen = 1 - rr / R, big = Math.min(1.6, pop / 900); let v = cen > 0.55 ? (srand() < 0.35 + 0.25 * big ? 2 : 1) : cen > 0.25 ? (srand() < 0.5 ? 1 : 0) : (srand() < 0.3 ? 3 : 0);
      let w = (0.0017 + srand() * 0.0016) * (LOW ? 1.3 : 1), d = w * (0.7 + srand() * 0.5), h = 0.0012 + srand() * 0.0012 + cen * cen * 0.0028 * big;
      if (churches > 0 && cen > 0.3 && cen < 0.8) { churches--; v = 4; w = 0.0034; d = 0.0034; h = 0.0026; } if (v === 3) { w *= 1.25; d = w; }
      c.b.push({ x: bx_, y: by, z: bz, w, d, h, v, yaw: grid + (srand() < 0.5 ? 0 : Math.PI / 2) + (srand() - 0.5) * 0.3, wc: spick(WALL), order: rr / R + srand() * 0.3 }); all.push(c.b[c.b.length - 1]); }
    c.b.sort((a, b) => a.order - b.order); cities.push(c);
    const hit = new THREE.Mesh(new THREE.SphereGeometry(R + 0.012, 10, 8), new THREE.MeshBasicMaterial({ visible: false })); hit.position.set(x, y + 0.006, z); hit.userData.c = c; world.add(hit); hits.push(hit);
  });
  // new blocks that rise in good times, kept in the same set so they are drawn and shadowed the same way
  cities.filter(c => c.pop >= 250 && c.z < 0.3).forEach(c => { const n = Math.round(10 + c.pop * 0.03); c.mod = []; for (let i = 0; i < n; i++) { const an = srand() * 6.283, rr = c.R * (0.7 + srand() * 0.6), x = c.x + Math.cos(an) * rr, z = c.z + Math.sin(an) * rr; if (!italyAt(x, z)) continue; const y = groundY(x, z); if (y < 0.0004) continue;
    const b = { x, y, z, w: 0.0017 + srand() * 0.0012, h: 0.0034 + srand() * srand() * 0.007, v: 5, yaw: srand() * 3.14, wc: '#ffffff', d0: (rr / c.R - 0.7) / 0.6 * 0.6 + srand() * 0.4, k: 0, mod: true }; b.d = b.w; c.mod.push(b); all.push(b); } });
  variants.forEach((geo, v) => { const list = all.filter(b => b.v === v); const mesh = new THREE.InstancedMesh(geo, toon('#ffffff', { vc: true, mode: 1, ao: 0.0011 }), Math.max(1, list.length)); mesh.frustumCulled = false; list.forEach((b, i) => { b.i = i; mesh.setColorAt(i, _c.set(b.wc)); mesh.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); }); world.add(mesh); withShadow(mesh); HOUSE.push(mesh); });
  placeCities(true);
  // trees: cypress, umbrella pine, round crowns
  const tg = [mergeGeometries([G(new THREE.ConeGeometry(0.2, 1.0, 7).translate(0, 0.58, 0), '#ffffff', PART.body), cyl(0.04, 0.05, 0.12, 5, 0, 0.06, 0, '#6b4a34')]),
    mergeGeometries([G(new THREE.IcosahedronGeometry(0.42, 1).scale(1, 0.42, 1).translate(0, 0.84, 0), '#ffffff', PART.body), cyl(0.045, 0.07, 0.72, 5, 0, 0.36, 0, '#6b4a34')]),
    mergeGeometries([G(new THREE.IcosahedronGeometry(0.4, 1).scale(1, 1.05, 1).translate(0, 0.72, 0), '#ffffff', PART.body), cyl(0.05, 0.07, 0.4, 5, 0, 0.2, 0, '#6b4a34')])];
  const TC = [['#24492f', '#1f4230', '#2b5236'], ['#32603a', '#2b5736', '#3b6b40'], ['#467a3e', '#3c6f3a', '#538545', '#648c42']];
  const tl = [[], [], []]; const addTree = (x, z, south) => { if (!italyAt(x, z)) return; const y = groundY(x, z); if (y < 0.0005 || y > 0.0062) return; const ty = south ? (srand() < 0.5 ? 0 : srand() < 0.6 ? 1 : 2) : (srand() < 0.18 ? 0 : srand() < 0.2 ? 1 : 2); tl[ty].push({ x, y, z, s: (0.0034 + srand() * 0.0026) * (ty === 0 ? 1.15 : 1), yaw: srand() * 6.28, c: spick(TC[ty]), d: srand() }); };
  for (const c of cities) { const n = Math.round(16 + c.pop * 0.03); for (let i = 0; i < n; i++) { const an = srand() * 6.283, rr = c.R * (0.75 + srand() * 1.9); addTree(c.x + Math.cos(an) * rr, c.z + Math.sin(an) * rr, c.z > -0.45); } }
  for (let i = 0; i < (LOW ? 2600 : 5200); i++) { const x = (srand() - 0.5) * SX, z = (srand() - 0.5) * SZ; addTree(x, z, z > -0.45); }
  tg.forEach((geo, ty) => { const mesh = new THREE.InstancedMesh(geo, toon('#ffffff', { vc: true, ao: 0.003 }), Math.max(1, tl[ty].length)); mesh.frustumCulled = false; tl[ty].forEach((t, i) => { mesh.setColorAt(i, _c.set(t.c)); mesh.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); }); world.add(mesh); withShadow(mesh); trees.push(mesh); treeD.push(tl[ty]); });
}
function placeCities(force) {
  const dirty = new Set(); for (const c of cities) { const shown = Math.round(c.b.length * clamp(S.cityK * (c.kLocal ?? 1), 0.2, 1));
    c.b.forEach((b, j) => { const target = (j < shown ? 1 : 0) * c.k * (b.ruin ? 0.3 : 1); if (!force && b.s === target) return; b.s = target; const e = target <= 0 ? 0.0001 : target; const mesh = HOUSE[b.v]; dirty.add(mesh);
      _q.setFromEuler(_e.set(0, b.yaw, 0)); mesh.setMatrixAt(b.i, target <= 0 ? _m.makeScale(0.00001, 0.00001, 0.00001).setPosition(b.x, b.y, b.z) : _m.compose(_p.set(b.x, b.y - 0.0003, b.z), _q, _s.set(b.w, b.h * e, b.d))); });
    if (c.lm) c.lm.scale.setScalar(Math.max(0.00001, c.lmS * c.k)); }
  dirty.forEach(m => { m.instanceMatrix.needsUpdate = true; });
}
function placeTrees(k) { treeD.forEach((list, ty) => { list.forEach((t, i) => { const a = clamp(k * 1.6 - t.d * 0.6, 0, 1), e = a >= 1 ? 1 : 1 - Math.pow(1 - a, 3); _q.setFromEuler(_e.set(0, t.yaw, 0)); trees[ty].setMatrixAt(i, _m.compose(_p.set(t.x, t.y - 0.0002, t.z), _q, _s.setScalar(Math.max(0.00001, t.s * e)))); }); trees[ty].instanceMatrix.needsUpdate = true; }); }

/* ---------------- a little life: trains and ships ---------------- */
const movers = [];
function hull(len, wid, h, rgb, pt) { const s = new THREE.Shape(), a = len / 2, b = wid / 2; s.moveTo(-a, -b * 0.8); s.lineTo(a * 0.4, -b); s.quadraticCurveTo(a * 0.85, -b * 0.8, a, 0); s.quadraticCurveTo(a * 0.85, b * 0.8, a * 0.4, b); s.lineTo(-a, b * 0.8); s.lineTo(-a, -b * 0.8);
  return G(new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false, curveSegments: 5 }).rotateX(-Math.PI / 2), rgb, pt, true); }
const BAND = '#27303c';
let cargoG, ferryG, boatG, carG;
function buildLife() {
  const boxes = []; ['#c8452f', '#2f6aa0', '#e3b21c', '#3f8f5a', '#e9e4d8', '#d9772f'].forEach((c, i) => { const x = -0.22 + (i % 5) * 0.115; for (const z of [-0.055, 0.055]) for (let l = 0; l < 1 + ((i + (z > 0 ? 1 : 0)) % 2); l++) boxes.push(bx(0.105, 0.05, 0.1, x, 0.166 + l * 0.052, z, ['#c8452f', '#2f6aa0', '#e3b21c', '#3f8f5a', '#e9e4d8', '#d9772f'][(i + l * 2 + (z > 0 ? 3 : 0)) % 6])); });
  cargoG = mergeGeometries([hull(1, 0.26, 0.13, '#ffffff', PART.body), bx(0.9, 0.012, 0.21, -0.04, 0.136, 0, '#cdb892'), ...boxes, bx(0.13, 0.2, 0.2, -0.4, 0.24, 0, '#f3f1ea'), bx(0.135, 0.035, 0.205, -0.4, 0.3, 0, BAND), cyl(0.03, 0.035, 0.1, 8, -0.43, 0.39, 0, '#c8322b', PART.fixed, true), bx(0.008, 0.16, 0.008, 0.36, 0.22, 0, '#555')]);
  ferryG = mergeGeometries([hull(1, 0.3, 0.12, '#ffffff', PART.body), bx(0.7, 0.09, 0.25, -0.05, 0.165, 0, '#f6f4ee'), bx(0.705, 0.03, 0.255, -0.05, 0.175, 0, BAND), bx(0.5, 0.07, 0.21, -0.1, 0.245, 0, '#f6f4ee'), bx(0.505, 0.025, 0.215, -0.1, 0.25, 0, BAND), cyl(0.05, 0.055, 0.12, 8, -0.22, 0.34, 0, '#1f5fbf', PART.fixed, true), bx(1.0, 0.02, 0.31, 0, 0.1, 0, '#1f5fbf')]);
  boatG = mergeGeometries([hull(1, 0.36, 0.16, '#ffffff', PART.body), bx(0.3, 0.18, 0.24, -0.18, 0.25, 0, '#f3f1ea'), bx(0.305, 0.05, 0.245, -0.18, 0.28, 0, BAND), bx(0.012, 0.3, 0.012, 0.12, 0.3, 0, '#5a4a3a')]);
  carG = mergeGeometries([bx(0.98, 0.3, 0.3, 0, 0.2, 0, '#ffffff', PART.body), bx(0.86, 0.09, 0.31, 0, 0.27, 0, BAND), bx(0.96, 0.04, 0.26, 0, 0.37, 0, '#c9c9c9'), bx(0.2, 0.06, 0.24, -0.3, 0.03, 0, '#333'), bx(0.2, 0.06, 0.24, 0.3, 0.03, 0, '#333')]);
  const by = n => cities.find(c => c.name === n);
  const railM = new THREE.LineBasicMaterial({ color: '#2a2622', transparent: true, opacity: 0 }); S.railM = railM;
  const rail = (names, n = 260) => { const pts = names.map(nm => { const c = by(nm); return V3(c.x, 0, c.z); }); const cv = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.3); const lp = cv.getSpacedPoints(n).map(p => V3(p.x, surfY(p.x, p.z) + 0.0007, p.z));
    world.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(lp), railM)); return new THREE.CatmullRomCurve3(lp, false, 'catmullrom', 0.1); };
  const lines = [rail(['Turin', 'Milan', 'Brescia', 'Verona', 'Padua', 'Venice', 'Trieste']), rail(['Milan', 'Parma', 'Modena', 'Bologna', 'Florence', 'Rome', 'Naples', 'Salerno']), rail(['Bologna', 'Rimini', 'Ancona', 'Pescara', 'Foggia', 'Bari', 'Lecce'])];
  const trainM = [toon('#d23a2e', { vc: true }), toon('#f3f0e8', { vc: true })];
  lines.forEach((cv, li) => { const g = new THREE.Group(); const cars = []; for (let i = 0; i < 5; i++) { const car = new THREE.Mesh(carG, trainM[i === 0 || i === 4 ? 0 : 1]); car.scale.setScalar(0.0058); g.add(car); cars.push(car); } g.visible = false; world.add(g);
    movers.push({ g, t: srand(), sp: 1 / (70 + li * 14), upd(m, dt) { m.t = (m.t + dt * m.sp) % 2; const tt = m.t < 1 ? m.t : 2 - m.t; cars.forEach((car, i) => { const u = clamp(tt + (i - 2) * 0.0026 * (m.t < 1 ? -1 : 1), 0, 1); const p = cv.getPointAt(u), tg = cv.getTangentAt(u); car.position.copy(p).y += 0.0002; car.rotation.y = Math.atan2(-tg.z, tg.x); }); } }); });
  const SEA = [[[44.3, 8.95], [43.5, 9.45], [42.6, 9.85], [41.6, 10.5], [40.5, 11.8], [39.0, 12.8], [38.25, 13.35]], [[40.75, 14.2], [40.1, 12.0], [39.6, 10.6], [39.0, 9.9], [39.12, 9.25]],
    [[45.3, 12.55], [44.3, 13.3], [42.9, 15.0], [41.7, 17.0], [40.0, 18.9], [38.5, 19.3]], [[37.4, 15.3], [36.5, 15.5], [36.35, 12.6], [36.45, 11.6], [37.35, 11.3], [37.7, 9.9], [37.9, 6.0]]];
  SEA.forEach((r, si) => { const cv = new THREE.CatmullRomCurve3(r.map(([la, lo]) => { const [x, z] = ll2m(la, lo); return V3(x, 0.0003, z); }), false, 'catmullrom', 0.4);
    const g = new THREE.Mesh(si % 2 ? ferryG : cargoG, toon(si % 2 ? '#f6f4ee' : ['#1f3550', '#8c2f25'][si / 2 | 0], { vc: true })); g.scale.setScalar(0.013); g.visible = false; world.add(g);
    movers.push({ g, t: srand(), sp: 1 / (150 + si * 25), acc: 0, upd(m, dt) { m.t = (m.t + dt * m.sp) % 2; const fw = m.t < 1, tt = fw ? m.t : 2 - m.t; const p = cv.getPointAt(tt), tg = cv.getTangentAt(tt); g.position.copy(p); g.rotation.y = Math.atan2(-tg.z, tg.x) + (fw ? 0 : Math.PI);
      m.acc += dt; if (m.acc > 0.35) { m.acc = 0; puff(4, p.x - tg.x * 0.007 * (fw ? 1 : -1), 0.0006, p.z - tg.z * 0.007 * (fw ? 1 : -1), 0, 0, 0, 2.4, 0.0016, 0.0042, 1, 1, 1, 0.9); } } }); });
}

/* ---------------- the governing AI and its decisions: a mark over the capital, signs over the places affected ---------------- */
const ICON = { family: '<path d="M4 11.5 12 4l8 7.5V20H4z"/><path d="M10 20v-5h4v5"/>', education: '<path d="M2.5 9 12 5l9.5 4L12 13z"/><path d="M6.5 11v4.5c3 2.6 8 2.6 11 0V11"/>', tax: '<circle cx="12" cy="12" r="8.2"/><path d="M8.5 15.5l7-7"/><circle cx="9" cy="9" r="1.1"/><circle cx="15" cy="15" r="1.1"/>',
  pension: '<path d="M7 3.5h10M7 20.5h10"/><path d="M8 3.5c0 6 8 5.5 8 8.5s-8 2.5-8 8.5"/><path d="M16 3.5c0 6-8 5.5-8 8.5s8 2.5 8 8.5"/>', migration: '<path d="M12 3v3m0 3v3m0 3v3m0 3"/><path d="M3 12h15"/><path d="M14.5 8.5 18 12l-3.5 3.5"/>', other: '<circle cx="12" cy="12" r="3.5"/>' };
const WHERE = { family: ['Rome', 'Milan', 'Naples', 'Palermo', 'Turin'], education: ['Bologna', 'Padua', 'Pisa', 'Rome', 'Naples'], tax: ['Milan', 'Turin', 'Genoa', 'Verona'], pension: ['Florence', 'Bari', 'Cagliari', 'Trieste'], migration: ['Catania', 'Trieste', 'Bari', 'Genoa'], other: ['Rome'] };
const kindOf = n => { n = n.toLowerCase(); return /famil|child/.test(n) ? 'family' : /educat|school/.test(n) ? 'education' : /tax/.test(n) ? 'tax' : /pension/.test(n) ? 'pension' : /migra|border/.test(n) ? 'migration' : 'other'; };
const signs = []; let aiEl, iconsEl;
function buildSigns() { iconsEl = $('icons'); aiEl = $('aimark'); S.rome = cities.find(c => c.name === 'Rome'); aiEl.querySelector('b').textContent = `N° ${SEAL_NO}`; aiEl.addEventListener('click', () => decide()); }
function clearSigns() { signs.forEach(g => g.el.remove()); signs.length = 0; }
function decide(which) { if (S.T < TL.ai + 0.5 || S.film) return; const past = ITA.events.filter(e => e.y <= S.year); if (which === 'auto') which = past[past.length - 1];
  let ev = which || ITA.events.find(e => !e.shown); if (ev && ev.y > S.year) { S.year = ev.y; $('slider').value = ev.y; panel(); } if (!ev) ev = past[past.length - 1]; if (!ev) return;
  ev.shown = true; signs.filter(g => g.ev === ev).forEach(g => { g.until = 0; }); aiEl.classList.remove('pulse'); void aiEl.offsetWidth; aiEl.classList.add('pulse'); chime();
  const per = {}; let n = 0; ev.what.replace(/\.$/, '').split(',').map(x => x.trim()).filter(Boolean).forEach(name => { const kind = kindOf(name); WHERE[kind].forEach(cn => { const c = cities.find(x => x.name === cn); if (!c) return; const k = per[cn] = (per[cn] || 0) + 1;
    const el = document.createElement('button'); el.className = 'sign'; el.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[kind]}</svg><span>${name[0].toUpperCase() + name.slice(1)} · ${ev.y}</span>`; el.setAttribute('aria-label', `${name}, decided in ${ev.y}, shown over ${cn}`); el.style.transitionDelay = `${0.25 + n * 0.09}s`;
    el.addEventListener('click', () => { S.stamp = ev; S.city = null; card(); }); iconsEl.appendChild(el); signs.push({ el, ev, c, k, born: S.t + 0.05, until: S.t + 16 + n * 0.2 }); n++; }); });
  if (which !== 'auto' && arguments[0] !== 'auto') { S.stamp = ev; S.city = null; card(); } }
const _v = V3();
function updateSigns() {
  const w = innerWidth, h = innerHeight, on = S.T > TL.ai && !S.film; const off = camera.view && camera.view.enabled ? [camera.view.offsetX, camera.view.offsetY] : [0, 0];
  const put = (el, x, y, z, dx, dy) => { _v.set(x, y, z).project(camera); const vis = _v.z < 1 && Math.abs(_v.x) < 1.2 && Math.abs(_v.y) < 1.2; el.style.transform = `translate(${Math.round((_v.x * 0.5 + 0.5) * w + dx)}px, ${Math.round((-_v.y * 0.5 + 0.5) * h + dy)}px)`; return vis; };
  aiEl.classList.toggle('on', on && put(aiEl, S.rome.x, S.rome.y + 0.012, S.rome.z, 0, 0));
  for (let i = signs.length - 1; i >= 0; i--) { const g = signs[i]; if (S.t > g.until + 0.8) { g.el.remove(); signs.splice(i, 1); continue; } const vis = put(g.el, g.c.x, g.c.y + 0.006, g.c.z, (g.k - 1) * 40 + (g.c === S.rome ? 44 : 0), 0); g.el.classList.toggle('on', on && vis && S.t > g.born && S.t < g.until && g.ev.y <= S.year); }
}
function resetSeal(all) { if (all) { clearSigns(); ITA.events.forEach(e => { e.shown = false; }); } }

/* ---------------- smoke, fire and dust: soft sprites that catch the light ---------------- */
const FMAX = 4500, fPos = new Float32Array(FMAX * 3), fCol = new Float32Array(FMAX * 4), fSize = new Float32Array(FMAX * 2); let parts = [], sites = [], shells = [];
const fGeo = new THREE.BufferGeometry(); fGeo.setAttribute('position', new THREE.BufferAttribute(fPos, 3)); fGeo.setAttribute('aColor', new THREE.BufferAttribute(fCol, 4)); fGeo.setAttribute('aSize', new THREE.BufferAttribute(fSize, 2));
const fMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uScale: { value: 600 } },
  vertexShader: `attribute vec4 aColor; attribute vec2 aSize; uniform float uScale; varying vec4 vC; varying float vK; void main(){ vC=aColor; vK=aSize.y; vec4 mv=modelViewMatrix*vec4(position,1.0); gl_PointSize=aSize.x*uScale/-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `varying vec4 vC; varying float vK; void main(){ vec2 q=gl_PointCoord-0.5; float r=length(q)*2.0; if(r>1.0) discard; float smoke=step(vK,0.5); vec3 col=vC.rgb;
    col*=mix(1.0,0.72+0.5*clamp(0.5-q.y-q.x*0.6,0.0,1.0),smoke); float a=mix(smoothstep(1.0,0.25,r),smoothstep(1.0,0.55,r),smoke); gl_FragColor=vec4(col,vC.a*a); }` });
const fMesh = new THREE.Points(fGeo, fMat); fMesh.frustumCulled = false; fMesh.renderOrder = 6; world.add(fMesh);
// kinds: 0 smoke, 1 fire, 2 flash, 3 debris, 4 foam, 5 sparks
function puff(kind, x, y, z, vx, vy, vz, life, s0, s1, r, g, b, a) { if (parts.length < FMAX) parts.push({ kind, x, y, z, vx, vy, vz, age: 0, life, s0, s1, r, g, b, a }); }
const WIND = [0.006, 0.0025];
function smokeAt(x, y, z, k = 1) { const sh = rnd(0.03, 0.14); puff(0, x + rnd(-0.002, 0.002) * k, y + 0.001, z + rnd(-0.002, 0.002) * k, WIND[0] * rnd(0.6, 1.3), rnd(0.008, 0.016) * k, WIND[1] * rnd(0.6, 1.3), rnd(2.2, 4), 0.004 * k, 0.019 * k, sh * 1.04, sh, sh * 1.02, 0.55); }
function fireAt(x, y, z, k = 1) { const h = Math.random(); puff(1, x + rnd(-0.0015, 0.0015) * k, y + 0.0006, z + rnd(-0.0015, 0.0015) * k, rnd(-0.001, 0.001), rnd(0.004, 0.01) * k, rnd(-0.001, 0.001), rnd(0.25, 0.6), 0.0045 * k, 0.0012 * k, 5.0, 1.3 + h * 1.6, 0.12 + h * 0.3, 0.95); }
function scarAt(x, z, rpx, a, v = 255) { const cx = (x / SX + 0.5) * 1024, cy = (z / SZ + 0.5) * 1024, r = rpx * 2, g = scarX.createRadialGradient(cx, cy, 0, cx, cy, r); g.addColorStop(0, `rgba(${v},${v},${v},${a})`); g.addColorStop(1, `rgba(${v},${v},${v},0)`); scarX.fillStyle = g; scarX.beginPath(); scarX.arc(cx, cy, r, 0, 6.283); scarX.fill(); S.scarDirty = true; }
function ruinAt(x, z, r, frac) { const dirty = new Set(); for (const c of cities) { if (Math.hypot(c.x - x, c.z - z) > c.R + r) continue; for (const b of c.b) if (!b.ruin && Math.hypot(b.x - x, b.z - z) < r && Math.random() < frac) { b.ruin = 1; b.s = undefined; HOUSE[b.v].setColorAt(b.i, _c.set('#4a3f37')); dirty.add(HOUSE[b.v]); } }
  if (dirty.size) { dirty.forEach(m => { m.instanceColor.needsUpdate = true; }); placeCities(false); } }
function explode(x, z, k = 1) { const y = Math.max(groundY(x, z), 0.0006); puff(2, x, y + 0.002, z, 0, 0.004, 0, 0.3, 0.012 * k, 0.03 * k, 9, 6, 2.6, 1);
  for (let i = 0; i < 12; i++) { const an = rnd(6.283), sp = rnd(0.01, 0.03) * k; puff(3, x, y + 0.001, z, Math.cos(an) * sp, rnd(0.02, 0.05) * k, Math.sin(an) * sp, rnd(0.5, 0.9), 0.0016, 0.001, 0.03, 0.025, 0.02, 1); }
  for (let i = 0; i < 6; i++) { fireAt(x, y, z, 1.6 * k); smokeAt(x, y, z, 1.3 * k); }
  sites.push({ x, y, z, until: S.film ? S.film.t + rnd(5, 9) : 0, k: rnd(0.8, 1.3) * k }); if (sites.length > 46) sites.shift(); scarAt(x, z, rnd(2.6, 4.2) * k, 0.7); ruinAt(x, z, 0.011 * k, 0.75); S.shake = Math.min(1, (S.shake || 0) + 0.5 * k); boom(); }
function shell(x0, z0, x1, z1, dur = 0.9) { shells.push({ x0, z0, x1, z1, y0: groundY(x0, z0) + 0.002, y1: Math.max(groundY(x1, z1), 0), t: 0, dur, h: 0.012 + Math.hypot(x1 - x0, z1 - z0) * 0.3 }); puff(2, x0, groundY(x0, z0) + 0.003, z0, 0, 0, 0, 0.12, 0.006, 0.002, 8, 5, 2, 1); }
function stepParticles(dt) {
  for (let i = shells.length - 1; i >= 0; i--) { const s = shells[i]; s.t += dt; const u = Math.min(1, s.t / s.dur), x = lerp(s.x0, s.x1, u), z = lerp(s.z0, s.z1, u), y = lerp(s.y0, s.y1, u) + s.h * Math.sin(Math.PI * u);
    puff(1, x, y, z, 0, 0, 0, 0.22, 0.0022, 0.0006, 6, 3, 1, 0.9); if (u >= 1) { shells.splice(i, 1); explode(s.x1, s.z1); } }
  if (S.film && S.film.kind !== 'good') for (const st of sites) { if (S.film.t > st.until) { if (Math.random() < 0.15) smokeAt(st.x, st.y, st.z, st.k * 0.8); continue; } if (Math.random() < 0.7) smokeAt(st.x, st.y, st.z, st.k); if (Math.random() < 0.8) fireAt(st.x, st.y, st.z, st.k); }
  let n = 0; for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.age += dt; if (p.age >= p.life) { parts[i] = parts[parts.length - 1]; parts.pop(); continue; }
    if (p.kind === 3 || p.kind === 5) p.vy -= 0.12 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.kind === 0) { p.vy *= 1 - 0.25 * dt; } }
  for (const p of parts) { const u = p.age / p.life; fPos[n * 3] = p.x; fPos[n * 3 + 1] = p.y; fPos[n * 3 + 2] = p.z; const fade = p.kind === 0 || p.kind === 4 ? Math.min(1, u / 0.12) * (1 - u) : p.kind === 2 ? 1 - u : Math.min(1, (1 - u) * 2.2);
    fCol[n * 4] = p.r; fCol[n * 4 + 1] = p.g; fCol[n * 4 + 2] = p.b; fCol[n * 4 + 3] = p.a * fade; fSize[n * 2] = lerp(p.s0, p.s1, u); fSize[n * 2 + 1] = p.kind; n++; }
  fGeo.setDrawRange(0, n); fGeo.attributes.position.needsUpdate = true; fGeo.attributes.aColor.needsUpdate = true; fGeo.attributes.aSize.needsUpdate = true;
  fMat.uniforms.uScale.value = renderer.domElement.height / (2 * Math.tan(camera.fov * Math.PI / 360));
  if (S.scarDirty) { U.uScar.value.needsUpdate = true; S.scarDirty = false; }
}
function boom(vol = 0.5) { if (!AC || master.gain.value < 0.01) return; const n = AC.createBufferSource(), b = AC.createBuffer(1, AC.sampleRate * 0.9, AC.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 2.5);
  n.buffer = b; const f = AC.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 160; const g = AC.createGain(); g.gain.value = vol; n.connect(f).connect(g).connect(master); n.start(); }

/* ---------------- film test: war ---------------- */
const show = (m, on) => { m.visible = on; if (m.userData.shadow) m.userData.shadow.visible = on; };
const TN = 64, PN = 380, BN = 16; let tanks, tankD = [], people, peopleD = [], boats, boatD = [], pathN, tagEl;
const frontZ = x => U.uFrontZ.value - 0.08 * x;
function buildWar() {
  const W = '#ffffff', tk = '#2c2a2e', pts = [bx(0.98, 0.2, 0.16, 0, 0.1, 0.26, tk), bx(0.98, 0.2, 0.16, 0, 0.1, -0.26, tk)];
  for (const sd of [-1, 1]) for (let i = 0; i < 5; i++) pts.push(G(new THREE.CylinderGeometry(0.075, 0.075, 0.02, 10).rotateX(Math.PI / 2).translate(-0.36 + i * 0.18, 0.09, sd * 0.345), '#6a6870'));
  pts.push(bx(0.9, 0.14, 0.4, 0, 0.25, 0, W, PART.body), bx(0.6, 0.1, 0.38, -0.1, 0.37, 0, W, PART.body), G(new THREE.BoxGeometry(0.3, 0.1, 0.38).rotateZ(-0.35).translate(0.32, 0.34, 0), W, PART.body), cyl(0.19, 0.23, 0.14, 8, -0.04, 0.49, 0, W, PART.body, true), bx(0.18, 0.1, 0.26, -0.27, 0.48, 0, W, PART.body),
    G(new THREE.CylinderGeometry(0.028, 0.028, 0.62, 8).rotateZ(Math.PI / 2).translate(0.44, 0.5, 0), '#3a3a40'), G(new THREE.CylinderGeometry(0.042, 0.042, 0.08, 8).rotateZ(Math.PI / 2).translate(0.76, 0.5, 0), '#3a3a40'), cyl(0.06, 0.06, 0.03, 8, -0.06, 0.575, 0.07, '#444444'));
  tanks = new THREE.InstancedMesh(mergeGeometries(pts), toon(W, { vc: true }), TN); tanks.frustumCulled = false; world.add(tanks); withShadow(tanks); show(tanks, false);
  const by = n => cities.find(c => c.name === n), stage = { n: ['Florence', 'Bologna', 'Ancona', 'Pisa'], s: ['Rome', 'Pescara', 'Naples', 'Perugia'] };
  for (let i = 0; i < TN; i++) { const north = i % 2 === 0; let tx = 0, tries = 0; do { tx = rnd(-0.34, 0.16); } while (!italyAt(tx, frontZ(tx)) && tries++ < 60); const c = by(pickOf(north ? stage.n : stage.s));
    tankD.push({ north, x: c.x + rnd(-0.02, 0.02), z: c.z + rnd(-0.02, 0.02), tx, off: rnd(0.012, 0.05) * (north ? -1 : 1), yaw: 0, sp: rnd(0.035, 0.06), fire: rnd(0.5, 3), alive: true }); tanks.setColorAt(i, _c.set(north ? pickOf(['#6a7d8e', '#5c6f80', '#788a99']) : pickOf(['#9a8452', '#a8905a', '#8a774a']))); tanks.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); }
  people = new THREE.InstancedMesh(mergeGeometries([cyl(0.2, 0.3, 0.7, 6, 0, 0.35, 0, W, PART.body, true), G(new THREE.IcosahedronGeometry(0.2, 0).translate(0, 0.9, 0), '#e8c9a8')]), toon(W, { vc: true, smooth: true }), PN); people.frustumCulled = false; world.add(people); withShadow(people); show(people, false);
  const pc = ['#e6dccb', '#7c8794', '#b8695c', '#5c7a62', '#d6bd8e', '#46505c', '#c98f52', '#a34a3f', '#3f6d9a'];
  pathN = new THREE.CatmullRomCurve3(['Florence', 'Bologna', 'Modena', 'Parma'].map(n => { const c = by(n); return V3(c.x, 0, c.z); }), false, 'catmullrom', 0.3);
  for (let i = 0; i < PN; i++) { peopleD.push({ u0: i / PN * 1.15 + rnd(0.01), sp: rnd(0.028, 0.036), lat: rnd(-0.0035, 0.0035) }); people.setColorAt(i, _c.set(pickOf(pc))); people.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); }
  boats = new THREE.InstancedMesh(boatG, toon(W, { vc: true }), BN); boats.frustumCulled = false; world.add(boats); show(boats, false);
  const lv = by('Livorno'); for (let i = 0; i < BN; i++) { boatD.push({ x0: lv.x - 0.012 + rnd(-0.004, 0.004), z0: lv.z + rnd(-0.03, 0.03), ang: Math.PI + rnd(-0.5, 0.35), d0: i * 0.35 + rnd(0.2), sp: rnd(0.012, 0.018) }); boats.setColorAt(i, _c.set(pickOf(['#e9e4d8', '#3c6a94', '#b0442f', '#e3cf9a']))); boats.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); }
  tagEl = $('tag');
}
const SHOTS = [
  { t0: 0, t1: 6, a: [0.4, 1.45, 1.2, -0.05, 0, -0.3], b: [0.22, 1.05, 0.72, -0.07, 0, -0.33] },
  { t0: 6, t1: 10.5, a: [0.2, 0.075, -0.15, -0.03, 0.006, -0.3], b: [0.1, 0.06, -0.24, -0.11, 0.006, -0.37] },
  { t0: 10.5, t1: 14.5, a: [-0.105, 0.06, -0.355, -0.189, 0.009, -0.427], b: [-0.13, 0.045, -0.385, -0.189, 0.008, -0.43] },
  { t0: 14.5, t1: 17.2, a: [-0.1, 0.05, -0.5, -0.185, 0.012, -0.5], b: [-0.115, 0.055, -0.54, -0.18, 0.012, -0.5] },
  { t0: 17.2, t1: 19.2, a: [-0.3, 0.05, -0.36, -0.36, 0.0, -0.415], b: [-0.31, 0.045, -0.375, -0.375, 0.0, -0.42] },
  { t0: 19.2, t1: 21, a: [0.3, 0.9, 0.5, -0.1, 0, -0.36], b: [0.27, 0.82, 0.42, -0.1, 0, -0.36] },
  { t0: 21, t1: 26.5, a: [0.06, 0.2, -0.12, -0.1, 0, -0.36], b: [-0.03, 0.14, -0.21, -0.15, 0, -0.41] },
];
const ACCT = [[0.5, 'What happened', 'The country splits along a line across its centre, and fighting begins.'], [6.5, 'Why', () => { const s = ITA.series, i = clamp(S.year - ITA.start, 0, s.le.length - 1); return `In a match this row holds the engine's reasons. Italy's figures this year: income per person $${fmt(s.gdp[i])}, democracy ${fmt(s.poly[i], 2)}.`; }], [19.6, 'What followed', 'Four years on, the front has passed through Perugia, Siena and Florence. The burnt land and ruined blocks stay on the model.']];
const tint = (r, g, b) => { if (HAZE) HAZE.material.uniforms.uTint.value.set(r, g, b); };
function clearWar() { S.film = null; controls.enabled = true; parts = []; sites = []; shells = []; scarX.fillStyle = '#000'; scarX.fillRect(0, 0, 1024, 1024); S.scarDirty = true; U.uSplit.value = 0; U.uFrontZ.value = -0.25; show(tanks, false); show(people, false); show(boats, false);
  const dirty = new Set(); for (const c of cities) for (const b of c.b) if (b.ruin) { b.ruin = 0; b.s = undefined; HOUSE[b.v].setColorAt(b.i, _c.set(b.wc)); dirty.add(HOUSE[b.v]); } if (dirty.size) { dirty.forEach(m => { m.instanceColor.needsUpdate = true; }); placeCities(false); }
  tint(1, 1, 1); $('film').hidden = true; $('fyear').hidden = true; tagEl.classList.remove('on'); document.body.classList.remove('film'); }
function playWar() { if (S.T < TL.end) S.T = TL.end + 1; clearWar(); clearGood(); $('film-title').textContent = 'War'; $('film-note').textContent = 'Film test: the civil-war variant. Not from the engine run, where Italy stays at peace.'; resetSeal(); S.fired = true; S.city = S.stamp = null; card(); S.film = { t: 0, towns: {}, fl: 0, acc: 0, sacc: 0 }; S.user = true; controls.enabled = false; controls.autoRotate = false;
  tankD.forEach(t => { const nm = pickOf(t.north ? ['Florence', 'Bologna', 'Ancona', 'Pisa'] : ['Rome', 'Pescara', 'Naples', 'Perugia']), c = cities.find(c => c.name === nm); t.x = c.x + rnd(-0.02, 0.02); t.z = c.z + rnd(-0.02, 0.02); t.alive = true; });
  $('film').hidden = false; $('film-rows').innerHTML = ACCT.map(([, h, tx]) => `<div class="row"><b>${h}</b><p>${typeof tx === 'function' ? tx() : tx}</p></div>`).join(''); $('fyear').hidden = false; $('fyear').textContent = S.year; document.body.classList.add('film');
  { const sr = ITA.series, i = clamp(S.year - ITA.start, 0, sr.le.length - 1); tagEl.innerHTML = `<span>Income per person</span><b>$${fmt(sr.gdp[i])}</b><span>Democracy, 0 to 1</span><b>${fmt(sr.poly[i], 2)}</b>`; } }
function filmStep(dt) {
  const f = S.film; f.t += dt; const t = f.t;
  const sh = SHOTS.find(s => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1], u = sst(0, 1, (t - sh.t0) / (sh.t1 - sh.t0)), k = (S.shake || 0) * 0.0025;
  camera.position.set(lerp(sh.a[0], sh.b[0], u) + rnd(-k, k), lerp(sh.a[1], sh.b[1], u) + rnd(-k, k), lerp(sh.a[2], sh.b[2], u)); controls.target.set(lerp(sh.a[3], sh.b[3], u), lerp(sh.a[4], sh.b[4], u), lerp(sh.a[5], sh.b[5], u)); camera.lookAt(controls.target);
  [...$('film-rows').children].forEach((el, i) => el.classList.toggle('on', t > ACCT[i][0]));
  { const on = t > 1.6 && t < 5.8; tagEl.classList.toggle('on', on); if (on) { const v = _p.set(-0.08, 0.03, U.uFrontZ.value).project(camera); tagEl.style.transform = `translate(${Math.round((v.x * 0.5 + 0.5) * innerWidth + 16)}px, ${Math.round((-v.y * 0.5 + 0.5) * innerHeight - 20)}px)`; } }
  // act one: the split appears, armour gathers
  U.uSplit.value = sst(0.6, 3.5, t) * (1 - 0.55 * sst(19.2, 21, t)); U.uFrontZ.value = lerp(-0.25, -0.41, sst(6, 14.5, t));
  const armour = t > 1.2 && t < 19.2; show(tanks, armour);
  if (armour) { tankD.forEach((d, i) => { const tz = frontZ(d.tx) + d.off, dx = d.tx - d.x, dz = tz - d.z, L = Math.hypot(dx, dz); if (L > 0.004) { const st = Math.min(L, d.sp * dt * (t < 6 ? 2.2 : 1)); d.x += dx / L * st; d.z += dz / L * st; d.yaw = Math.atan2(-dz, dx); if (Math.random() < 0.06) puff(0, d.x - Math.cos(d.yaw) * 0.003, groundY(d.x, d.z) + 0.0006, d.z + Math.sin(d.yaw) * 0.003, 0, 0.002, 0, 0.9, 0.0012, 0.004, 0.42, 0.36, 0.27, 0.35); } else d.yaw = d.north ? -Math.PI / 2 : Math.PI / 2;
      const y = groundY(d.x, d.z); _q.setFromEuler(_e.set(0, d.yaw, 0)); tanks.setMatrixAt(i, _m.compose(_p.set(d.x, Math.max(y, 0.0004), d.z), _q, _s.setScalar(italyAt(d.x, d.z) || y > 0 ? 0.0062 : 0.00001)));
      if (t > 5.2 && t < 18.5 && L < 0.03) { d.fire -= dt; if (d.fire <= 0) { d.fire = rnd(1.4, 3.6); let ex = d.tx + rnd(-0.03, 0.03), ez = frontZ(d.tx) - d.off * rnd(0.6, 1.8); if (italyAt(ex, ez)) shell(d.x, d.z, ex, ez, 0.8); } } });
    tanks.instanceMatrix.needsUpdate = true; }
  // the burning front, and each town it reaches
  if (t > 6 && t < 18.5) { f.acc += dt; while (f.acc > 0.045) { f.acc -= 0.045; const x = rnd(-0.34, 0.16), z = frontZ(x) + rnd(-0.006, 0.006); if (!italyAt(x, z)) continue; const y = groundY(x, z); fireAt(x, y, z, 1.2); if (Math.random() < 0.3) smokeAt(x, y, z, 1); if (Math.random() < 0.3) scarAt(x, z, rnd(4, 8), 0.2, 150); }
    for (const c of cities) if (!f.towns[c.name] && italyAt(c.x, c.z) && c.z > frontZ(c.x) - 0.012 && c.z < -0.24) { f.towns[c.name] = 1; for (let i = 0; i < 4; i++) setTimeout(() => S.film && explode(c.x + rnd(-c.R, c.R) * 0.6, c.z + rnd(-c.R, c.R) * 0.6, 1.1), i * 350); } }
  // cities under fire: Florence
  if (t > 10.2 && t < 14.6) { f.sacc += dt; if (f.sacc > 0.42) { f.sacc = 0; const c = cities.find(c => c.name === 'Florence'), an = rnd(6.283), rr = rnd(0.008, c.R * 0.9); shell(c.x + rnd(0.05, 0.09), c.z + rnd(0.07, 0.12), c.x + Math.cos(an) * rr, c.z + Math.sin(an) * rr, 1.0); } }
  // people leaving by road, boats leaving by sea
  const leaving = t > 12.5 && t < 19.2; show(people, leaving); show(boats, t > 15.5 && t < 19.2);
  if (leaving) { peopleD.forEach((d, i) => { const u = clamp((t - 12.5) * d.sp * 2.2 - d.u0 + 0.55, -1, 1); if (u <= 0 || u >= 1) { people.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); return; } const p = pathN.getPointAt(u), tg = pathN.getTangentAt(u), x = p.x - tg.z * d.lat, z = p.z + tg.x * d.lat; people.setMatrixAt(i, _m.compose(_p.set(x, groundY(x, z) + 0.0003 * Math.abs(Math.sin(t * 9 + i)), z), _q.identity(), _s.setScalar(0.0019))); }); people.instanceMatrix.needsUpdate = true; }
  if (boats.visible) { boatD.forEach((d, i) => { const dd = Math.max(0, (t - 15.5) - d.d0 * 0.4) * d.sp * 2.4; const x = d.x0 + Math.cos(d.ang) * dd, z = d.z0 - Math.sin(d.ang) * dd * 0.6; _q.setFromEuler(_e.set(0, d.ang, 0)); boats.setMatrixAt(i, _m.compose(_p.set(x, 0.0002, z), _q, _s.setScalar(dd > 0 && groundY(x, z) < 0 ? 0.0058 : 0.00001))); if (dd > 0 && Math.random() < 0.08) puff(4, x + 0.003, 0.0006, z, 0, 0, 0, 1.2, 0.0014, 0.003, 1, 1, 1, 0.9); }); boats.instanceMatrix.needsUpdate = true; }
  // the time jump: four years pass, the light cools
  const j = sst(19.2, 21, t); $('fyear').textContent = Math.round(S.year + 4 * j); tint(lerp(1, 0.90, j), lerp(1, 0.93, j), lerp(1, 1.0, j));
  if (t > 19.2) sites.length = 0;
  if (t >= SHOTS[SHOTS.length - 1].t1) { S.film = null; controls.enabled = true; document.body.classList.remove('film'); }
}
$('b-war').addEventListener('click', playWar);

/* ---------------- film test: good times ---------------- */
let modernD = [], cranes = [], labs = [], arcs = [], lorries, cargo, lorryPath, ferry, leavePath, hb; const LN2 = 54, CN = 7;
function buildGood() {
  const by = n => cities.find(c => c.name === n), W = '#ffffff';
  modernD = cities.flatMap(c => (c.mod || []).map(b => { b.c = c; return b; }));
  const yel = '#e9b91f', mastG = mergeGeometries([bx(0.035, 1, 0.035, 0, 0.5, 0, yel), ...[0.2, 0.4, 0.6, 0.8].map(y => bx(0.05, 0.02, 0.05, 0, y, 0, '#2a2a2e')), bx(0.14, 0.03, 0.14, 0, 0.015, 0, '#8b8b8b')]),
    armG = mergeGeometries([bx(0.9, 0.03, 0.03, 0.25, 0, 0, yel), bx(0.12, 0.08, 0.08, -0.17, -0.03, 0, '#5a5a5e'), bx(0.07, 0.08, 0.07, 0.03, -0.07, 0.045, '#f0f0f0'), bx(0.006, 0.36, 0.006, 0.55, -0.2, 0, '#222222'), bx(0.04, 0.03, 0.04, 0.55, -0.39, 0, '#c8322b'), bx(0.006, 0.12, 0.006, 0, 0.06, 0, yel), G(new THREE.BoxGeometry(0.5, 0.006, 0.006).rotateZ(-0.22).translate(0.24, 0.06, 0), '#222222')]);
  const vcM = toon(W, { vc: true });
  for (const nm of ['Milan', 'Milan', 'Milan', 'Turin', 'Rome', 'Rome', 'Naples', 'Bologna']) { const pool = modernD.filter(b => b.c.name === nm); if (!pool.length) continue; const b = pool[Math.floor(srand() * pool.length)], g = new THREE.Group(), arm = new THREE.Mesh(armG, vcM);
    g.add(new THREE.Mesh(mastG, vcM)); arm.position.y = 0.98; g.add(arm); g.scale.setScalar(0.012); g.position.set(b.x + 0.003, b.y, b.z + 0.002); g.visible = false; world.add(g); cranes.push({ g, arm, sp: 0.4 + srand() * 0.5, ph: srand() * 6 }); }
  const labG = mergeGeometries([cyl(0.0042, 0.0042, 0.0035, 16, 0, 0.00175, 0, '#f4f5f6'), G(new THREE.SphereGeometry(0.0042, 16, 8, 0, 6.2832, 0, 1.5708).translate(0, 0.0035, 0), '#2f6fd0'), bx(0.012, 0.0024, 0.004, 0, 0.0012, 0.005, '#f4f5f6'), bx(0.0122, 0.0007, 0.0041, 0, 0.0016, 0.005, BAND), bx(0.0003, 0.005, 0.0003, 0.003, 0.0062, 0, '#444444'), G(new THREE.SphereGeometry(0.0007, 8, 6).translate(0.003, 0.0088, 0), '#ff2b4e')]);
  for (const nm of ['Bologna', 'Padua', 'Pisa', 'Rome', 'Naples', 'Milan', 'Turin', 'Bari', 'Florence']) { const c = by(nm); let x = c.x + c.R * 0.55, z = c.z - c.R * 0.35; for (let k = 1; k < 12 && (groundY(x, z) < 0.0006 || !italyAt(x, z)); k++) { const an = -0.57 + k * 0.5236; x = c.x + Math.cos(an) * c.R * 0.65; z = c.z + Math.sin(an) * c.R * 0.65; }
    const g = new THREE.Mesh(labG, toon(W, { vc: true })); g.position.set(x, groundY(x, z), z); g.scale.setScalar(0.0001); world.add(g); labs.push({ g, c, x, z, k: 0 }); }
  const PAIRS = [[0, 1], [0, 5], [0, 2], [2, 3], [3, 4], [5, 6], [1, 5], [3, 0], [4, 7], [3, 8], [7, 3]], AC_ = [YELLOW, '#29f08a', SPICE, '#ff2b4e', '#19c3f2'];
  PAIRS.forEach(([a, b], i) => { const A = labs[a], B = labs[b], pa = V3(A.x, A.g.position.y + 0.008, A.z), pb = V3(B.x, B.g.position.y + 0.008, B.z), mid = pa.clone().lerp(pb, 0.5); mid.y += 0.03 + pa.distanceTo(pb) * 0.22; const cv = new THREE.QuadraticBezierCurve3(pa, mid, pb);
    const m = new THREE.Mesh(new THREE.TubeGeometry(cv, 56, 0.0016, 6), toon(AC_[i % 5], { flat: true })); m.geometry.setDrawRange(0, 0); m.visible = false; world.add(m); arcs.push({ m, cv, n: m.geometry.index.count, t0: 15.2 + i * 0.24 }); });
  const ge = by('Genoa'), mi = by('Milan'); lorryPath = new THREE.CatmullRomCurve3([V3(ge.x, 0, ge.z - 0.004), V3(ge.x + 0.012, 0, ge.z - 0.06), V3(mi.x - 0.02, 0, mi.z + 0.09), V3(mi.x, 0, mi.z + 0.02)], false, 'catmullrom', 0.4);
  const lorryG = mergeGeometries([bx(0.62, 0.42, 0.4, -0.16, 0.33, 0, W, PART.body), bx(0.24, 0.32, 0.38, 0.33, 0.28, 0, '#eeeeee'), bx(0.06, 0.12, 0.34, 0.43, 0.34, 0, BAND), bx(0.9, 0.08, 0.36, 0, 0.1, 0, '#333333'), ...[-0.3, 0.05, 0.33].flatMap(x => [-1, 1].map(sd => G(new THREE.CylinderGeometry(0.07, 0.07, 0.05, 8).rotateX(Math.PI / 2).translate(x, 0.07, sd * 0.19), '#222222')))]);
  lorries = new THREE.InstancedMesh(lorryG, toon(W, { vc: true }), LN2); for (let i = 0; i < LN2; i++) { lorries.setColorAt(i, _c.set(['#f1efe9', '#d2452f', '#2f6aa0', '#e3b21c', '#3f8f5a'][i % 5])); lorries.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); } lorries.frustumCulled = false; world.add(lorries); withShadow(lorries); show(lorries, false);
  { const pa = by('Palermo'); hb = [pa.x, pa.z - 0.02, 0, -1]; out: for (let r = 0.003; r < 0.07; r += 0.002) for (let k = 0; k < 16; k++) { const an = -1.5708 + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 0.3927, x = pa.x + Math.cos(an) * r, z = pa.z + Math.sin(an) * r; if (groundY(x, z) < -0.0004) { hb = [x, z, Math.cos(an), Math.sin(an)]; break out; } }
    leavePath = new THREE.CatmullRomCurve3([V3(pa.x - hb[2] * 0.012, 0, pa.z - hb[3] * 0.012), V3(pa.x, 0, pa.z), V3(lerp(pa.x, hb[0], 0.6) + hb[3] * 0.003, 0, lerp(pa.z, hb[1], 0.6) - hb[2] * 0.003), V3(hb[0], 0, hb[1])]);
    ferry = new THREE.Mesh(ferryG, toon('#f6f4ee', { vc: true })); ferry.visible = false; ferry.scale.setScalar(0.0135); world.add(ferry); }
  cargo = new THREE.InstancedMesh(cargoG, toon(W, { vc: true }), CN); for (let i = 0; i < CN; i++) { cargo.setColorAt(i, _c.set(['#b5462f', '#2f5f87', '#3c3f48', '#3c7a5a', '#8a8f96', '#c0562f', '#375a7f'][i])); cargo.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); } cargo.frustumCulled = false; cargo.visible = false; world.add(cargo);
}
const GSHOTS = [
  { t0: 0, t1: 6.5, a: [-0.4, 0.075, -0.655, -0.494, 0.008, -0.76], b: [-0.43, 0.055, -0.69, -0.494, 0.008, -0.76] },
  { t0: 6.5, t1: 12.5, a: [-0.495, 0.055, -0.46, -0.535, 0.0, -0.55], b: [-0.51, 0.042, -0.485, -0.53, 0.004, -0.565] },
  { t0: 12.5, t1: 15.3, a: [-0.112, 0.046, -0.522, -0.167, 0.006, -0.577], b: [-0.124, 0.036, -0.536, -0.167, 0.007, -0.577] },
  { t0: 15.3, t1: 18.5, a: [0.4, 1.35, 1.05, -0.06, 0, -0.25], b: [0.22, 1.0, 0.7, -0.07, 0, -0.3] },
  { t0: 18.5, t1: 20, a: [0.3, 0.9, 0.5, -0.1, 0, -0.36], b: [0.27, 0.82, 0.42, -0.1, 0, -0.36] },
  { t0: 20, t1: 23.2, a: [-0.3, 0.085, -0.66, -0.56, 0.02, -0.74], b: [-0.33, 0.07, -0.675, -0.58, 0.02, -0.74] },
  { t0: 23.2, t1: 28.5, a: [0, 0, 0, 0, 0, 0], b: [0, 0, 0, 0, 0, 0] },
];
const GAT = [0.5, 7, 20.2];
function aimLeave() { const pa = cities.find(c => c.name === 'Palermo'), sh = GSHOTS[GSHOTS.length - 1], px = -hb[3], pz = hb[2]; sh.a = [hb[0] + hb[2] * 0.036 + px * 0.026, 0.036, hb[1] + hb[3] * 0.036 + pz * 0.026, lerp(pa.x, hb[0], 0.5), 0.003, lerp(pa.z, hb[1], 0.5)]; sh.b = [hb[0] + hb[2] * 0.026 + px * 0.036, 0.027, hb[1] + hb[3] * 0.026 + pz * 0.036, lerp(pa.x, hb[0], 0.65), 0.003, lerp(pa.z, hb[1], 0.65)]; }
function setModern(force) { let dirty = false; modernD.forEach(b => { if (!force && b.k === b.kd) return; b.kd = b.k; dirty = true; _q.setFromEuler(_e.set(0, b.yaw, 0)); HOUSE[5].setMatrixAt(b.i, _m.compose(_p.set(b.x, b.y - 0.0003, b.z), _q, _s.set(b.w, Math.max(0.00001, b.h * b.k), b.k > 0 ? b.w : 0.00001))); }); if (dirty) HOUSE[5].instanceMatrix.needsUpdate = true; }
function clearGood() { if (S.film && S.film.kind === 'good') { S.film = null; controls.enabled = true; } modernD.forEach(b => { b.k = 0; }); setModern(true); cranes.forEach(c => { c.g.visible = false; }); labs.forEach(l => { l.k = 0; l.g.scale.setScalar(0.0001); }); arcs.forEach(a => { a.m.visible = false; a.m.geometry.setDrawRange(0, 0); });
  show(lorries, false); cargo.visible = false; ferry.visible = false; show(people, false); U.uGold.value = 0; U.uLeft.value = 0; let ch = false; cities.forEach(c => { if (c.kLocal != null && c.kLocal !== 1) { c.kLocal = 1; ch = true; } }); if (ch) { cities.forEach(c => c.b.forEach(b => { b.s = undefined; })); placeCities(false); }
  tint(1, 1, 1); $('film').hidden = true; $('fyear').hidden = true; document.body.classList.remove('film'); }
function playGood() { if (S.T < TL.end) S.T = TL.end + 1; clearWar(); clearGood(); resetSeal(); S.fired = true; S.city = S.stamp = null; card(); const s = ITA.series, y0 = Math.min(S.year, END - 20), y1 = y0 + 20, i0 = y0 - ITA.start, i1 = y1 - ITA.start, g = (i) => s.le[i] * s.sat[i] / 10, dir = (a, b) => b > a ? 'rose' : b < a ? 'fell' : 'stayed';
  aimLeave(); S.film = { kind: 'good', t: 0, y0, y1, acc: 0, rows: 0 }; S.user = true; controls.enabled = false; controls.autoRotate = false;
  $('film-title').textContent = 'Good times'; $('film-note').textContent = "Film test. The figures are Italy's own from the engine run; the scenes are not yet driven by them.";
  const rows = [['What happened', `Income per person ${dir(s.gdp[i0], s.gdp[i1])} from $${fmt(s.gdp[i0])} to $${fmt(s.gdp[i1])} between ${y0} and ${y1}. Good life-years ${dir(g(i0), g(i1))} from ${fmt(g(i0), 1)} to ${fmt(g(i1), 1)}.`], ['Why', `The government in this run is "${ITA.gov.label}". ${ITA.gov.does} The engine does not yet link a change to the decision behind it.`], ['The other side', `Public debt ${dir(s.debt[i0], s.debt[i1])} from ${fmt(s.debt[i0])}% to ${fmt(s.debt[i1])}% of a year's income. The population ${dir(s.pop[i0], s.pop[i1])} from ${fmt(s.pop[i0] / 1e6, 1)} to ${fmt(s.pop[i1] / 1e6, 1)} million.`]];
  $('film').hidden = false; $('film-rows').innerHTML = rows.map(([h, tx]) => `<div class="row"><b>${h}</b><p>${tx}</p></div>`).join(''); $('fyear').hidden = false; $('fyear').textContent = y0; document.body.classList.add('film'); tagEl.classList.remove('on'); }
function goodStep(dt) {
  const f = S.film; f.t += dt; const t = f.t, sh = GSHOTS.find(s => t >= s.t0 && t < s.t1) || GSHOTS[GSHOTS.length - 1], u = sst(0, 1, (t - sh.t0) / (sh.t1 - sh.t0));
  camera.position.set(lerp(sh.a[0], sh.b[0], u), lerp(sh.a[1], sh.b[1], u), lerp(sh.a[2], sh.b[2], u)); controls.target.set(lerp(sh.a[3], sh.b[3], u), lerp(sh.a[4], sh.b[4], u), lerp(sh.a[5], sh.b[5], u)); camera.lookAt(controls.target);
  { let n = 0; [...$('film-rows').children].forEach((el, i) => { const on = t > GAT[i]; el.classList.toggle('on', on); if (on) n++; }); if (n !== f.rows) { f.rows = n; $('panel').scrollTo({ top: 1e4, behavior: 'smooth' }); } }
  // cities grow: new blocks rise from the centre outward, cranes turn over them
  modernD.forEach(b => { const a = clamp((t - 0.8 - b.d0 * 4.2) / 1.1, 0, 1); b.k = a >= 1 ? 1 : a <= 0 ? 0 : 1 - Math.pow(1 - a, 3) + 0.12 * Math.sin(a * Math.PI); }); setModern(false);
  cranes.forEach(c => { c.g.visible = t > 0.4 && t < 12.5; c.arm.rotation.y = c.ph + t * c.sp; });
  U.uGold.value = sst(5, 12, t);
  // trade arrives: ships into Genoa, lorries inland
  const tr = t > 6 && t < 19.5; cargo.visible = tr; show(lorries, tr);
  if (tr) { for (let i = 0; i < CN; i++) { const pgs = clamp((t - 6) * 0.085 - i * 0.12 + 0.62, 0, 1), e = 1 - Math.pow(1 - pgs, 2), x = lerp(-0.6 - i * 0.012, -0.538 + (i % 3) * 0.009, e), z = lerp(-0.37 + i * 0.01, -0.538 + Math.floor(i / 3) * 0.008, e); _q.setFromEuler(_e.set(0, Math.atan2(0.168, 0.062), 0)); cargo.setMatrixAt(i, _m.compose(_p.set(x, 0.0002, z), _q, _s.setScalar(groundY(x, z) < 0 ? 0.0115 : 0.00001))); if (pgs < 0.97 && Math.random() < 0.12) puff(4, x - 0.004, 0.0006, z + 0.005, 0, 0, 0, 1.3, 0.0016, 0.0034, 1, 1, 1, 0.9); } cargo.instanceMatrix.needsUpdate = true;
    for (let i = 0; i < LN2; i++) { const uu = ((((t - 6.5) * 0.06 + i / LN2) % 1) + 1) % 1, p = lorryPath.getPointAt(uu), tg = lorryPath.getTangentAt(uu); _q.setFromEuler(_e.set(0, Math.atan2(-tg.z, tg.x), 0)); lorries.setMatrixAt(i, _m.compose(_p.set(p.x, groundY(p.x, p.z), p.z), _q, _s.setScalar(uu > (t - 7.2) * 0.2 ? 0.00001 : 0.003))); } lorries.instanceMatrix.needsUpdate = true; }
  // laboratories and schools open; lines of knowledge join the cities
  labs.forEach((l, i) => { const a = clamp((t - 12.9 - i * 0.1) / 0.9, 0, 1), k = a >= 1 ? 1 : 1 - Math.pow(1 - a, 3) + 0.25 * Math.sin(a * Math.PI) * (1 - a); if (k !== l.k) { l.k = k; l.g.scale.setScalar(Math.max(0.0001, k)); } if (k > 0.5 && t < 19 && Math.random() < 0.2) puff(5, l.x, l.g.position.y + 0.008, l.z, rnd(-0.004, 0.004), rnd(0.012, 0.022), rnd(-0.004, 0.004), 0.8, 0.0024, 0.0008, 3.5, 3.0, 0.4, 1); });
  arcs.forEach(a => { const k = sst(a.t0, a.t0 + 1.3, t), r0 = sst(19.4, 20.3, t); a.m.visible = k > 0 && r0 < 1; const i0 = Math.floor(a.n * r0 / 3) * 3, i1 = Math.floor(a.n * k / 3) * 3; a.m.geometry.setDrawRange(i0, Math.max(0, i1 - i0)); });
  // the time jump, then the other side: haze over the busy north, the far south left behind
  const j = sst(18.5, 20, t); $('fyear').textContent = Math.round(lerp(f.y0, f.y1, j)); tint(lerp(1, 1.03, j), lerp(1, 0.99, j), lerp(1, 0.93, j));
  if (t > 18.9 && t < 23.4) { f.acc += dt; while (f.acc > 0.009) { f.acc -= 0.009; const b = modernD[Math.floor(Math.random() * modernD.length)]; if (b.z > -0.5) continue; const g0 = rnd(0.30, 0.42); puff(0, b.x + rnd(-0.01, 0.01), b.y + b.h + rnd(0.004), b.z + rnd(-0.01, 0.01), WIND[0] * rnd(0.5, 1.2), rnd(0.003, 0.007), WIND[1] * rnd(0.5, 1.2), rnd(3.5, 6), 0.009, 0.046, g0 * 1.06, g0, g0 * 0.9, 0.34); } }
  const left = sst(23.4, 26.5, t); U.uLeft.value = left; let ch = false; cities.forEach(c => { if (c.z > 0.3) { const k = lerp(1, 0.4, left); if (Math.abs((c.kLocal ?? 1) - k) > 0.02) { c.kLocal = k; ch = true; } } }); if (ch) placeCities(false);
  // people walk down to the harbour, the ferry takes them north
  const lv = t > 23.3; show(people, lv); ferry.visible = lv;
  if (lv) { peopleD.forEach((d, i) => { const u = (t - 23.3) * 0.3 - d.u0 * 0.95 + 0.3; if (u <= 0 || u >= 1) { people.setMatrixAt(i, _m.makeScale(0.00001, 0.00001, 0.00001)); return; } const p = leavePath.getPointAt(u), tg = leavePath.getTangentAt(u), x = p.x - tg.z * d.lat * 0.5, z = p.z + tg.x * d.lat * 0.5; people.setMatrixAt(i, _m.compose(_p.set(x, Math.max(groundY(x, z), 0) + 0.0003 * Math.abs(Math.sin(t * 9 + i)), z), _q.identity(), _s.setScalar(0.0019))); }); people.instanceMatrix.needsUpdate = true;
    const go = Math.max(0, t - 26.2), dd = go * go * 0.006 + 0.006; ferry.position.set(hb[0] + hb[2] * dd, 0.0002, hb[1] + hb[3] * dd); ferry.rotation.y = Math.atan2(-hb[3], hb[2]); if (go > 0 && Math.random() < 0.3) puff(4, ferry.position.x - hb[2] * 0.006, 0.0006, ferry.position.z - hb[3] * 0.006, 0, 0, 0, 1.3, 0.0018, 0.0036, 1, 1, 1, 0.9); }
  if (t >= GSHOTS[GSHOTS.length - 1].t1) { S.film = null; controls.enabled = true; show(people, false); document.body.classList.remove('film'); }
}
$('b-good').addEventListener('click', playGood);

/* ---------------- sound ---------------- */
let AC = null, master = null;
function soundOn() {
  if (AC) { master.gain.setTargetAtTime(master.gain.value > 0.01 ? 0 : 0.5, AC.currentTime, 0.3); return master.gain.value <= 0.01; }
  try { AC = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return false; }
  master = AC.createGain(); master.gain.value = 0; master.connect(AC.destination); master.gain.setTargetAtTime(0.5, AC.currentTime, 0.8);
  [[55, 0.09], [82.5, 0.05], [110.4, 0.03]].forEach(([f, g]) => { const o = AC.createOscillator(), gg = AC.createGain(); o.type = 'sine'; o.frequency.value = f; gg.gain.value = g; o.connect(gg).connect(master); o.start(); });
  const nb = AC.createBuffer(1, AC.sampleRate * 4, AC.sampleRate), d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  const ns = AC.createBufferSource(); ns.buffer = nb; ns.loop = true; const lp = AC.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 520; const ng = AC.createGain(); ng.gain.value = 0.035; const lfo = AC.createOscillator(), lg = AC.createGain(); lfo.frequency.value = 0.11; lg.gain.value = 0.02; lfo.connect(lg).connect(ng.gain); lfo.start(); ns.connect(lp).connect(ng).connect(master); ns.start();
  [[1320, 0.008, 0.31], [1980, 0.006, 0.23], [2637, 0.004, 0.17]].forEach(([f, g, r]) => { const o = AC.createOscillator(), gg = AC.createGain(), l = AC.createOscillator(), lgn = AC.createGain(); o.frequency.value = f; gg.gain.value = g; l.frequency.value = r; lgn.gain.value = g * 0.9; l.connect(lgn).connect(gg.gain); l.start(); o.connect(gg).connect(master); o.start(); });
  return true;
}
function chime() { if (!AC || master.gain.value < 0.01) return; [392, 494, 587, 740, 880, 1175].forEach((f, i) => { const o = AC.createOscillator(), g = AC.createGain(); o.type = 'triangle'; o.frequency.value = f; const t0 = AC.currentTime + i * 0.16; g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(0.06, t0 + 0.05); g.gain.exponentialRampToValueAtTime(0.0005, t0 + 2.4); o.connect(g).connect(master); o.start(t0); o.stop(t0 + 2.5); }); }

/* ---------------- panel ---------------- */
const fmt = (v, d = 0) => v.toLocaleString('en', { maximumFractionDigits: d, minimumFractionDigits: d });
function panel() {
  const s = ITA.series, i = clamp(S.year - ITA.start, 0, s.le.length - 1), row = (k, v) => `<div><dt>${k}</dt><dd>${v}</dd></div>`;
  $('year').textContent = S.year; { const part = Math.min(4, Math.floor((S.year - ITA.start) / SPAN) + 1), nx = REVISE.find(y => y > S.year); $('part').textContent = `PART ${part} OF 4 · ` + (nx ? `CONSTITUTIONS MAY BE REVISED IN ${nx}` : `THE MATCH ENDS IN ${END}`); }
  $('stats').innerHTML = row('Good life-years', fmt(s.le[i] * s.sat[i] / 10, 1)) + row('Life expectancy', fmt(s.le[i], 1)) + row('Life satisfaction, 0 to 10', fmt(s.sat[i], 2)) + row('Population, millions', fmt(s.pop[i] / 1e6, 1)) + row('Income per person, $', fmt(s.gdp[i])) + row('Public debt, % of income', fmt(s.debt[i])) + row('Democracy, 0 to 1', fmt(s.poly[i], 2));
  $('log').innerHTML = ITA.events.filter(e => e.y <= END).map(e => `<li class="${e.y <= S.year ? '' : 'later'}"><b>${e.y}</b><span>${e.what}</span></li>`).join('');
  S.cityK = s.pop[i] / s.pop[0];
}
$('gov').innerHTML = `<b>${ITA.gov.label}</b>${ITA.gov.does}`; $('prov').textContent = `ENGINE ${ITA.engine} · SEED ${ITA.seed} · SCRIPTED GOVERNMENTS, NO AI YET · N° ${SEAL_NO} IS A PLACEHOLDER`;
$('slider').addEventListener('input', e => { const y0 = S.year; S.year = +e.target.value; panel(); card(); if (S.fired) { const ev = ITA.events.find(v => v.y > y0 && v.y <= S.year); if (ev) decide(ev); } });
$('goto').addEventListener('change', e => { const c = cities.find(x => x.name === e.target.value); if (c) goCity(c); e.target.value = ''; });
$('b-build').addEventListener('click', () => { clearWar(); clearGood(); resetSeal(true); S.T = 0; S.building = true; S.user = false; S.fired = false; S.stamp = null; card(); });
$('b-decide').addEventListener('click', () => decide());
$('b-sound').addEventListener('click', e => { const on = soundOn(); e.currentTarget.setAttribute('aria-pressed', on); e.currentTarget.textContent = on ? 'Sound on' : 'Sound off'; });
$('b-view').addEventListener('click', () => { S.city = S.stamp = null; card(); S.fly = { t: 0, from: camera.position.clone(), to: HOMEP.clone(), tf: controls.target.clone(), tt: HOMET.clone() }; });

/* ---------------- camera, input ---------------- */
const controls = new OrbitControls(camera, canvas); controls.enableDamping = true; controls.dampingFactor = 0.07; controls.minDistance = 0.05; controls.maxDistance = 7; controls.maxPolarAngle = 1.5; controls.zoomSpeed = 0.9; controls.rotateSpeed = 0.6;
const HOMET = V3(0.02, 0.05, 0.05), HOMEP = V3(1.45, 2.25, 3.1), STARTP = V3(0.3, 4.6, 5.2);
controls.target.copy(HOMET); camera.position.copy(STARTP); controls.addEventListener('start', () => { S.user = true; S.fly = null; });
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(); let downAt = null;
function pick(e) { const r = canvas.getBoundingClientRect(); mouse.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(mouse, camera); const h = ray.intersectObjects(hits)[0]; return h ? { c: h.object.userData.c } : null; }
canvas.addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; const p = S.T > TL.cities + 1 && !S.film ? pick(e) : null; S.hover = p; canvas.style.cursor = p ? 'pointer' : ''; const tip = $('tip'); if (p) { tip.textContent = p.c.name; tip.style.transform = `translate(${e.clientX + 14}px, ${e.clientY - 30}px)`; } tip.classList.toggle('on', !!p); });
canvas.addEventListener('pointerdown', e => { downAt = [e.clientX, e.clientY]; });
canvas.addEventListener('pointerup', e => { if (!downAt || Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 6 || S.film) return; const p = pick(e); if (!p) return; const dir = camera.position.clone().sub(controls.target).normalize(); dir.y = Math.max(dir.y, 0.45); dir.normalize(); goCity(p.c, dir); });
function goCity(c, dir) { dir = dir || V3(0.35, 0.55, 0.75).normalize(); const tt = V3(c.x, c.y + 0.004, c.z); S.fly = { t: 0, from: camera.position.clone(), to: tt.clone().addScaledVector(dir, 0.22 + c.R * 3), tf: controls.target.clone(), tt }; S.user = true; S.city = c; S.stamp = null; $('tip').classList.remove('on'); card(); }
function card() { const el = $('card'), c = S.city, ev = S.stamp; if (!c && !ev) { el.hidden = true; return; } const s = ITA.series, i = clamp(S.year - ITA.start, 0, s.le.length - 1), last = ITA.events.filter(e => e.y <= S.year).pop();
  el.innerHTML = (ev ? `<b>Decision, ${ev.y}</b><span>${ev.what}</span><span>${ev.why}</span><span class="dim">Governing AI N° ${SEAL_NO}</span>` : `<b>${c.name}</b><span>Italy in ${S.year}: ${fmt(s.le[i] * s.sat[i] / 10, 1)} good life-years</span>${last ? `<span>Last decision, ${last.y}: ${last.what}</span>` : ''}`) + '<button id="card-x" aria-label="Close">Close</button>'; el.hidden = false; $('card-x').addEventListener('click', () => { S.city = S.stamp = null; card(); }); }

/* ---------------- air, glow and a soft edge of focus ---------------- */
let composer, HAZE = null, hts, vts, bloom;
class HazePass extends Pass { constructor() { super(); this.material = new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, tDepth: { value: null }, uNear: { value: camera.near }, uFar: { value: camera.far }, uFocus: { value: 3 }, uTint: { value: V3(1, 1, 1) } }, vertexShader: PASS_V, fragmentShader: HAZE_F }); this.fsQuad = new FullScreenQuad(this.material); }
  render(r, writeBuffer, readBuffer) { const u = this.material.uniforms; u.tDiffuse.value = readBuffer.texture; u.tDepth.value = readBuffer.depthTexture; r.setRenderTarget(this.renderToScreen ? null : writeBuffer); this.fsQuad.render(r); } }
function setupPost() {
  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: LOW ? 0 : 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.FloatType) }); composer = new EffectComposer(renderer, rt); composer.addPass(new RenderPass(scene, camera));
  HAZE = new HazePass(); composer.addPass(HAZE);
  bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.12, 0.6, 1.25); composer.addPass(bloom);
  const ts = axis => ({ uniforms: { tDiffuse: { value: null }, h: { value: 1 / 512 }, v: { value: 1 / 512 }, r: { value: 0.5 } }, vertexShader: PASS_V, fragmentShader: SOFT_F(axis) });
  hts = new ShaderPass(ts('h')); vts = new ShaderPass(ts('v')); composer.addPass(hts); composer.addPass(vts); composer.addPass(new OutputPass());
}
function resize() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); composer.setSize(w, h); camera.aspect = w / h; camera.fov = w / h < 0.9 ? 44 : 30; camera.updateProjectionMatrix();
  const side = w > 720 ? Math.min(330, w * 0.84) / 2 + 10 : 0; if (side) camera.setViewOffset(w, h, side, 0, w, h); else { camera.clearViewOffset(); if (w <= 720) camera.setViewOffset(w, h, 0, h * 0.17, w, h); }
  const k = 1.4; hts.uniforms.h.value = k / w; vts.uniforms.v.value = k / h; }

/* ---------------- timeline of the build ---------------- */
const TL = { rise: [0.6, 4.0], paint: [1.6, 5.0], sea: [3.6, 5.8], cities: 4.8, life: 7.6, glass: [7.4, 8.8], ai: 8.4, first: 10.4, end: 11 };
let lastT = 0;
function frame() {
  const now = performance.now() / 1000, dt = Math.min(now - (lastT || now), 0.05); lastT = now; S.t += dt; S.T += dt * (reduced ? 4 : 1); const T = S.T; U.uTime.value = S.t;
  U.uBuild.value = sst(TL.rise[0], TL.rise[1], T); U.uPaint.value = sst(TL.paint[0], TL.paint[1], T); U.uSea.value = sst(TL.sea[0], TL.sea[1], T);
  let moving = false; for (const c of cities) { const a = clamp((T - TL.cities - c.rank * 0.06) / 0.7, 0, 1); const k = a >= 1 ? 1 : a <= 0 ? 0 : 1 - Math.pow(1 - a, 3) + 0.22 * Math.sin(a * Math.PI) * (1 - a); if (k !== c.k) { c.k = k; moving = true; } }
  if (moving || S.cityK !== S.cityK0) { S.cityK0 = S.cityK; placeCities(false); }
  { const tk = sst(TL.cities + 0.4, TL.cities + 3.0, T); if (tk !== S.treeK) { S.treeK = tk; placeTrees(tk); } }
  const life = T > TL.life; S.railM.opacity = ease(S.railM.opacity, life ? 0.6 : 0, 3, dt); for (const m of movers) { m.g.visible = life; if (life) m.upd(m, dt); }
  const ga = sst(TL.glass[0], TL.glass[1], T); S.glass.uniforms.uA.value = ga; S.frame.visible = ga > 0.02;
  
  if (T > TL.first && !S.fired) { S.fired = true; decide('auto'); }
  if (S.building && T > TL.end) S.building = false;
  { const n = S.speed || 1; for (let i = 0; i < n; i++) { if (S.film) (S.film.kind === 'good' ? goodStep : filmStep)(dt); stepParticles(dt); } }
  S.shake = ease(S.shake || 0, 0, 6, dt); world.position.y = S.film ? 0 : -S.shake * 0.006 * Math.abs(Math.sin(S.t * 46));
  if (S.film) { /* the film directs the camera */ } else if (S.fly) { const f = S.fly; f.t = Math.min(1, f.t + dt / 1.6); const e = f.t * f.t * (3 - 2 * f.t); camera.position.lerpVectors(f.from, f.to, e); controls.target.lerpVectors(f.tf, f.tt, e); if (f.t >= 1) S.fly = null; }
  else if (!S.user) { if (S.building) { const e = sst(0, TL.end, T); camera.position.lerpVectors(STARTP, HOMEP, e); controls.target.copy(HOMET); } controls.autoRotate = !S.building && !reduced; controls.autoRotateSpeed = 0.35; } else controls.autoRotate = false;
  controls.update(); HAZE.material.uniforms.uFocus.value = Math.max(0.05, camera.position.distanceTo(controls.target)); updateSigns(); composer.render(); requestAnimationFrame(frame);
}

async function start() {
  META = await (await fetch('data/meta.json')).json(); K = SZ / ((META.lat1 - META.lat0) * 111000) * EX;
  const [hi, mi, fi, li] = await Promise.all(['data/height.png', 'data/masks.png', 'data/fields.png', 'data/light.png'].map(loadImage));
  HW = hi.naturalWidth; HH = hi.naturalHeight; const hp = pixels(hi); hm = new Float32Array(HW * HH); for (let i = 0; i < HW * HH; i++) hm[i] = (hp[i * 4] * 256 + hp[i * 4 + 1]) / 65535 * 12000 - 6000;
  LW = 847; LH = 792; const mp = pixels(mi, LW, LH); landA = new Uint8Array(LW * LH); italyA = new Uint8Array(LW * LH); for (let i = 0; i < LW * LH; i++) { landA[i] = mp[i * 4]; italyA[i] = mp[i * 4 + 1]; }
  scarC = document.createElement('canvas'); scarC.width = scarC.height = 1024; scarX = scarC.getContext('2d'); scarX.fillStyle = '#000'; scarX.fillRect(0, 0, 1024, 1024); U.uScar.value = new THREE.CanvasTexture(scarC); U.uScar.value.generateMipmaps = false; U.uScar.value.minFilter = THREE.LinearFilter;
  buildStage(); buildCities(); buildSigns(); buildTerrain(field(hi), field(fi), field(mi), field(li)); buildLife(); buildWar(); buildGood(); setupPost(); resize(); addEventListener('resize', resize); panel();
  $('goto').insertAdjacentHTML('beforeend', cities.slice().sort((a, b) => a.name.localeCompare(b.name)).map(c => `<option>${c.name}</option>`).join('')); $('load').hidden = true;
  document.body.classList.add('ready'); frame();
}
const fonts = document.fonts && document.fonts.load ? Promise.all(['800 170px "Saira Condensed"', '400 30px "Saira Stencil One"', '600 14px "IBM Plex Mono"'].map(f => document.fonts.load(f).catch(() => {}))) : Promise.resolve();
Promise.race([fonts, new Promise(r => setTimeout(r, 2500))]).then(start).catch(e => { $('err').textContent = 'The model could not load: ' + e.message; $('err').hidden = false; });
window.__it = { S, TL, decide, cities, camera, controls, U, playWar: () => playWar(), playGood: () => playGood() };
