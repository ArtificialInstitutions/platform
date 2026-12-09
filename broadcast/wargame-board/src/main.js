// The test scene: round 7 and 8 of a match between eight AIs. Hanlong
// blockades the Eastern Strait, Yamatai fires on the fleet, Hanlong answers
// with a missile on Yamatai's naval base. Everything is a function of the
// scene's clock, so any moment can be replayed exactly.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { buildWorld, makeRenderer, SEVERITY } from './world.js';
import { NATIONS, heightAt, nationAt } from './map.js';
import { makeShip, makeLauncher, makeMissile, makeTank, makeCapital, makePort, makeCargo, tickFlags } from './pieces.js';
import { FX, rng } from './fx.js';
import { LeadersTable, stateAt, CRESTS } from './table.js';

const $ = (s) => document.querySelector(s);
let quality = 'high';
try { quality = localStorage.getItem('wg-quality') || (matchMedia('(max-width: 700px)').matches ? 'low' : 'high'); } catch (e) { /* no storage */ }
if (/[?&]q=low/.test(location.search)) quality = 'low';

const canvas = $('#board');
const renderer = makeRenderer(canvas, quality);
const W = buildWorld(renderer, quality);
const { scene, camera } = W;
const fx = new FX(scene);
const N = Object.fromEntries(NATIONS.map((n, i) => [n.key, i]));
const col = (k) => NATIONS[N[k]].col;
const on = (x, z, lift = 0) => new THREE.Vector3(x, Math.max(0, heightAt(x, z)) + lift, z);

// ---------------- pieces ----------------
const rand = rng(3);
for (const n of NATIONS) { const c = makeCapital(n.col); c.position.copy(on(...n.capital)); c.scale.setScalar(0.8); scene.add(c); }
for (const [k, x, z, r] of [['redland', -24, -25, 2.6], ['redland', -20, -19, 2.8], ['wheatland', -31, -21, -0.4], ['wheatland', -30, -14, -0.2], ['starland', -57, -21, 0.3],
  ['jadeland', 56, -3, 0.2], ['jadeland', 67, 12, 0.6], ['lotusland', 38, 9, -0.8], ['dunland', -4, 14, 1.2], ['lionland', -48, -24, 0.5], ['redland', 40, -22, 2.2]]) {
  const t = makeTank(col(k)); t.position.copy(on(x, z)); t.rotation.y = r; t.scale.setScalar(0.6); scene.add(t);
}
const jPort = makePort(rand, col('jadeland')); jPort.position.copy(on(79.4, 5)); jPort.position.y = 0.05; jPort.rotation.y = Math.PI / 2; jPort.scale.setScalar(0.6); scene.add(jPort);
const sPort = makePort(rand, col('sunland')); sPort.position.copy(on(89.4, 10.5)); sPort.position.y = 0.05; sPort.rotation.y = -Math.PI / 2; sPort.scale.setScalar(0.6); scene.add(sPort);

// Hanlong's fleet: docked, then out to a line in front of Yamatai.
const fleet = [];
for (let i = 0; i < 5; i++) {
  const s = makeShip(col('jadeland')); s.scale.setScalar(0.65); scene.add(s);
  const dock = new THREE.Vector3(81.9, 0, -2.4 + i * 3.4), out = new THREE.Vector3(83.6, 0, -7 + i * 5.2);
  const curve = new THREE.CatmullRomCurve3([dock.clone().add(new THREE.Vector3(0, 0, -1.5)), dock, new THREE.Vector3(82.6 + i * 0.2, 0, dock.z + (out.z - dock.z) * 0.5 + 1), out, out.clone().add(new THREE.Vector3(1.2, 0, 0))]);
  fleet.push({ s, curve, start: 7.6 + i * 0.55, hit: null });
}
const sunShips = [[87.6, 12.4], [87.4, 15.6]].map(([x, z]) => { const s = makeShip(col('sunland')); s.position.set(x, 0.05, z); s.rotation.y = Math.PI / 2; s.scale.setScalar(0.65); scene.add(s); return s; });
const starShips = [[-66, 6, 0.3], [-63, 10, 0.2], [-69, 12, 0.4]].map(([x, z, r]) => { const s = makeShip(col('starland')); s.position.set(x, 0.05, z); s.rotation.y = r; s.scale.setScalar(0.65); scene.add(s); return s; });

const battery = makeLauncher(col('sunland')); battery.position.copy(on(91.2, 6)); battery.rotation.y = Math.PI * 0.92; scene.add(battery);
const launcher = makeLauncher(col('jadeland')); launcher.position.copy(on(71.5, 4)); launcher.rotation.y = -0.15; scene.add(launcher);
launcher.scale.setScalar(0.6); battery.scale.setScalar(0.6);

// The blockade: buoys and a chain of light across the strait.
const blockade = new THREE.Group(); scene.add(blockade);
const chainPts = []; for (let i = 0; i <= 24; i++) { const z = -10 + i * 1.2; chainPts.push(new THREE.Vector3(85.2 + Math.sin(i * 0.7) * 0.25, 0.25, z)); }
const chainCurve = new THREE.CatmullRomCurve3(chainPts);
const chainG = new THREE.TubeGeometry(chainCurve, 200, 0.06, 8, false);
const amber = new THREE.Color(SEVERITY.posture);
const chainM = new THREE.MeshBasicMaterial({ color: amber.clone().multiplyScalar(3), transparent: true });
const chain = new THREE.Mesh(chainG, chainM); blockade.add(chain);
const buoys = [];
for (let i = 0; i <= 8; i++) {
  const p = chainCurve.getPoint(i / 8);
  const b = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 0.6, 16), new THREE.MeshPhysicalMaterial({ color: 0x2b2f33, metalness: 0.6, roughness: 0.4 }));
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 12), new THREE.MeshBasicMaterial({ color: amber.clone().multiplyScalar(4) }));
  cap.position.y = 0.38; b.add(body, cap); b.position.copy(p).setY(0); b.castShadow = true; blockade.add(b); buoys.push(b);
}
const curtainG = new THREE.PlaneGeometry(1, 1, 1, 1);
const curtainM = new THREE.ShaderMaterial({
  uniforms: { uT: { value: 0 }, uA: { value: 0 }, uC: { value: amber } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: `uniform float uT,uA; uniform vec3 uC; varying vec2 vUv;
    void main(){ float s = 0.55+0.45*sin(vUv.x*120.0 - uT*3.0); float f = pow(1.0-vUv.y, 2.2); gl_FragColor = vec4(uC*1.6, f*uA*(0.35+0.4*s)); }`,
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
});
const curtain = new THREE.Mesh(curtainG, curtainM); curtain.scale.set(28.8, 2.4, 1); curtain.rotation.y = Math.PI / 2; curtain.position.set(85.2, 1.2, 4.4); blockade.add(curtain);

// Arcs between capitals: talks (calm blue) and the ceasefire (gold).
function makeArc(a, b, height, color, radius) {
  const A = on(...a, 2.2), B = on(...b, 2.2); const mid = A.clone().lerp(B, 0.5); mid.y += height;
  const g = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(A, mid, B), 120, radius, 8, false);
  const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(2.6), transparent: true, opacity: 0, depthWrite: false });
  const mesh = new THREE.Mesh(g, m); mesh.visible = false; scene.add(mesh); return mesh;
}
const capOf = (k) => NATIONS[N[k]].capital;
const talkArcs = [makeArc(capOf('jadeland'), capOf('lotusland'), 9, SEVERITY.calm, 0.12), makeArc(capOf('sunland'), capOf('lotusland'), 14, SEVERITY.calm, 0.12)];
const treatyArc = makeArc(capOf('jadeland'), capOf('sunland'), 8, '#e9b23b', 0.18);
function showArc(arc, t, t0, t1) {
  const k = Math.min(1, Math.max(0, (t - t0) / 1.6)), out = t1 ? Math.min(1, Math.max(0, (t - t1) / 1.5)) : 0;
  arc.visible = k > 0 && out < 1;
  arc.geometry.setDrawRange(0, Math.floor(arc.geometry.index.count * k / 3) * 3);
  arc.material.opacity = (1 - out) * (0.75 + 0.25 * Math.sin(t * 3));
}
const cargo = makeCargo(col('dunland')); scene.add(cargo);
const cargoPath = new THREE.CatmullRomCurve3([new THREE.Vector3(80, 0, 40), new THREE.Vector3(83.5, 0, 22), new THREE.Vector3(84, 0, 10), new THREE.Vector3(86.6, 0, 11.6)]);

const spinners = []; scene.traverse((o) => { if (o.userData.spin) spinners.push(o); });

// ---------------- the camera's script ----------------
const SHOTS = [
  [0, [-4, 205, 168], [2, 0, 0], [0.5, 0.3, 0.2]],
  [6.5, [18, 120, 122], [34, 0, 2], [0.5, 0.26, 0.96]],
  [10, [60, 34, 52], [82, 0, 4], [0.52, 0.16, 1.56]],
  [16, [69, 15, 32], [84, 0.5, 4], [0.5, 0.13, 1.8]],
  [20.5, [102, 13, 26], [86, 0.8, 3], [0.5, 0.14, 1.8]],
  [24.5, [97, 9, 17], [84, 0.5, 4], [0.5, 0.14, 1.8]],
  [28.5, [76, 19, 33], [84, 0, 4], [0.5, 0.15, 1.68]],
  [31.5, [61, 11, 22], [71.5, 2, 4], [0.5, 0.14, 1.8]],
  [35, [52, 42, 64], [78, 9, 4], [0.5, 0.2, 1.2]],
  [38.6, [77, 17, 35], [88.5, 1, 11], [0.5, 0.15, 1.68]],
  [44, [74, 32, 54], [86, 0, 6], [0.5, 0.18, 1.44]],
  [50, [26, 66, 96], [54, 2, 14], [0.5, 0.24, 0.96]],
  [56, [70, 21, 40], [83, 0, 4], [0.5, 0.15, 1.56]],
  [62.5, [64, 38, 64], [79, 1, 3], [0.5, 0.2, 1.32]],
  [68.5, [79, 13, 33], [85, 0.5, 9], [0.5, 0.15, 1.68]],
  [75, [-4, 205, 168], [2, 0, 0], [0.5, 0.3, 0.2]],
];
const END = 78;
// Keep the camera high: every close shot is pulled back along its line of
// sight, so the land always reads as land, never as a model.
for (const s of SHOTS) { const d = Math.hypot(s[1][0] - s[2][0], s[1][1] - s[2][1], s[1][2] - s[2][2]); const pull = Math.max(1, 72 / d); for (let k = 0; k < 3; k++) s[1][k] = s[2][k] + (s[1][k] - s[2][k]) * pull; }
const posCurve = new THREE.CatmullRomCurve3(SHOTS.map((s) => new THREE.Vector3(...s[1])), false, 'centripetal');
const lookCurve = new THREE.CatmullRomCurve3(SHOTS.map((s) => new THREE.Vector3(...s[2])), false, 'centripetal');
function shotAt(t) {
  let i = 0; while (i < SHOTS.length - 2 && t >= SHOTS[i + 1][0]) i++;
  const a = SHOTS[i], b = SHOTS[i + 1];
  let u = Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0])));
  u = u * u * (3 - 2 * u) * 0.6 + u * 0.4;
  const g = (i + u) / (SHOTS.length - 1);
  const f = a[3].map((v, k) => v + (b[3][k] - v) * u);
  return { pos: posCurve.getPoint(g), look: lookCurve.getPoint(g), focus: f };
}

// ---------------- the story's events ----------------
let missiles = [];
const EVENTS = [
  { t: 22.6, run: () => fireAt(battery, fleet[1], 3.1, 4.5) },
  { t: 23.4, run: () => fireAt(battery, fleet[3], 3.0, 4.0) },
  { t: 34.0, run: () => {
    const m = fx.missile(makeMissile(col('jadeland')), launcherTip(launcher), on(89.6, 10.6, 0.3), { apex: 34, dur: 5.5, trail: 9,
      onHit: (p) => { fx.explosion(p, { size: 1.6, burn: 11 }); } });
    m.name = 'ballistic'; missiles.push(m);
  } },
];
function launcherTip(l) {
  const v = new THREE.Vector3(); l.userData.missile.getWorldPosition(v); return v.add(new THREE.Vector3(0, 0.8, 0));
}
function fireAt(from, ship, dur, apex) {
  const m = fx.missile(makeMissile(col('sunland')), launcherTip(from), ship.s.position.clone().add(new THREE.Vector3(0, 0.6, 0)), { apex, dur, trail: 6,
    onHit: (p) => { ship.hit = clock; fx.explosion(p, { size: 0.9, burn: 24 }); } });
  m.name = 'cruise'; missiles.push(m);
}

// ---------------- state of the world at time t ----------------
let clock = 0, playing = true, userCam = false, lastStep = 0;
function poseWorld(t) {
  fleet.forEach((f, i) => { f.idx = i; });
  for (const f of fleet) {
    let u = Math.min(1, Math.max(0, (t - f.start) / 8.5)); u = u * u * (3 - 2 * u);
    let back = Math.min(1, Math.max(0, (t - 57 - f.idx * 0.5) / 7.5)); back = back * back * (3 - 2 * back);
    if (f.hit !== null) back = 0;
    const g0 = 0.14 + u * 0.72 - back * 0.72, dir = back > 0 ? -1 : 1;
    const p = f.curve.getPoint(Math.max(0, g0)), q = f.curve.getPoint(Math.min(1, Math.max(0, g0 + 0.01 * dir)));
    f.s.position.set(p.x, 0.05, p.z);
    f.s.rotation.set(0, Math.atan2(-(q.z - p.z), q.x - p.x), 0);
    f.s.position.y += Math.sin(t * 1.3 + f.start) * 0.025;
    if (f.hit !== null && t >= f.hit) {
      const k = Math.min(1, (t - f.hit) / 14);
      f.s.position.y -= k * 1.3; f.s.rotation.x = k * 0.32; f.s.rotation.z = -k * 0.12;
    }
    f.moving = (u > 0.02 && u < 0.98) || (back > 0.02 && back < 0.98);
  }
  // erectors rise before launch
  const er = (t0, t1, l) => { const k = Math.min(1, Math.max(0, (t - t0) / (t1 - t0))); l.userData.erector.rotation.z = (k * k * (3 - 2 * k)) * 1.05; l.userData.missile.visible = t < t1 + 0.9; };
  er(20.4, 22.4, battery);
  er(31.4, 33.8, launcher);
  // the blockade appears
  const bk = Math.min(1, Math.max(0, (t - 15.2) / 2.5)) * (1 - Math.min(1, Math.max(0, (t - 56.4) / 2.2)));
  blockade.visible = bk > 0;
  chainG.setDrawRange(0, Math.floor(chainG.index.count * bk / 3) * 3);
  buoys.forEach((b, i) => { const k = Math.min(1, Math.max(0, bk * 9 - i)); b.position.y = -0.6 + k * 0.6 + Math.sin(t * 2 + i) * 0.04; });
  const lift = t > 31 ? Math.max(0.25, 1 - (t - 31) / 4) : 1; // still there, but in the shadow of the strikes
  curtainM.uniforms.uA.value = bk * lift; curtainM.uniforms.uT.value = t;
  chainM.color.copy(amber).multiplyScalar(2 + Math.sin(t * 3) * 0.8);
  // the board reacts
  const U = W.tUniforms;
  const calm = Math.min(1, Math.max(0, (t - 52) / 14));
  U.uTime.value = t;
  U.uTense.value.set(N.redland, N.wheatland, 0.45 * (1 - calm * 0.5), 0);
  const heat = new Array(8).fill(0);
  heat[N.sunland] = Math.min(1, Math.max(0, (t - 39.5) / 3)) * 0.8 + (t > 25.6 ? 0.1 : 0);
  heat[N.jadeland] = t > 25.6 ? 0.2 : 0;
  U.uHeat.value = heat;
  const crisis = (Math.min(1, Math.max(0, (t - 25) / 3)) * 0.35 + Math.min(1, Math.max(0, (t - 39.5) / 2)) * 0.5) * (1 - calm);
  heat[N.sunland] *= 1 - calm * 0.8; heat[N.jadeland] *= 1 - calm;
  showArc(talkArcs[0], t, 50.6, 62); showArc(talkArcs[1], t, 51.3, 62); showArc(treatyArc, t, 63.6, 0);
  let cu = Math.min(1, Math.max(0, (t - 64.5) / 9)); cu = cu * cu * (3 - 2 * cu);
  cargo.visible = t > 64;
  const cp = cargoPath.getPoint(cu), cq = cargoPath.getPoint(Math.min(1, cu + 0.01));
  cargo.position.set(cp.x, 0.05 + Math.sin(t * 1.2) * 0.02, cp.z); if (cu < 0.99) cargo.rotation.y = Math.atan2(-(cq.z - cp.z), cq.x - cp.x);
  cargo.userData.moving = cu > 0.01 && cu < 0.98;
  W.grade.uniforms.uCrisis.value = crisis;
  W.key.color.setRGB(1, 0.94 - crisis * 0.12, 0.86 - crisis * 0.2);
  W.tUniforms.uCityGlow.value = 0.1 + crisis * 0.9;
  W.tUniforms.uCloudT.value = t * 0.5;
  for (const s of sunShips) s.position.y = 0.05 + Math.sin(t * 1.1 + s.position.z) * 0.02;
  for (const s of starShips) s.position.y = 0.05 + Math.sin(t * 1.2 + s.position.x) * 0.02;
}

function step(dt) {
  const prev = clock; clock += dt;
  for (const e of EVENTS) if (prev < e.t && clock >= e.t) e.run();
  poseWorld(clock);
  for (const f of fleet) if (f.moving && fx.r() < dt * 14) {
    const dir = new THREE.Vector3(Math.cos(f.s.rotation.y), 0, -Math.sin(f.s.rotation.y));
    fx.wake(f.s.position.clone().addScaledVector(dir, -1.4), dir, 1);
  }
  if (cargo.userData.moving && fx.r() < dt * 14) {
    const dir = new THREE.Vector3(Math.cos(cargo.rotation.y), 0, -Math.sin(cargo.rotation.y));
    fx.wake(cargo.position.clone().addScaledVector(dir, -1.8), dir, 1);
  }
  fx.update(dt);
}

function seek(t) {
  fx.reset(); missiles = [];
  for (const f of fleet) f.hit = null;
  clock = 0; poseWorld(0);
  const dt = 1 / 30; while (clock + dt <= t) step(dt);
  if (t - clock > 0) step(t - clock);
  lastSig = -1;
}

// ---------------- interface ----------------
const table = new LeadersTable($('#table'), {
  onHover: (i) => { hi = i; },
  onSelect: (i) => { hi = i; },
});
let hi = -1, hiAmt = 0, lastSig = -1;
const cap = $('#caption');
function updateUi(st) {
  const c = st.caption;
  const sig = c ? c.t : -1;
  if (sig !== lastSig) {
    lastSig = sig;
    if (c) {
      const n = c.who ? NATIONS[N[c.who]] : null;
      cap.innerHTML = `<div class="seal">${n ? `<svg viewBox="-14 -14 28 28"><path d="${CRESTS[n.crest]}" fill="${n.col}" transform="scale(.9)"/></svg>` : `<b>${c.round}</b>`}</div>
        <div><div class="cap-k"><i style="background:${SEVERITY[c.sev]}"></i>Round ${c.round}${n ? ` · ${n.name}` : ''}</div><p>${c.text}</p></div>`;
      cap.classList.remove('in'); void cap.offsetWidth; cap.classList.add('in');
    } else cap.classList.remove('in');
  }
  $('#prog i').style.width = `${(clock / END) * 100}%`;
  for (const b of document.querySelectorAll('.chap')) b.classList.toggle('on', clock >= +b.dataset.t && clock < +(b.dataset.e));
}
const chaps = [[0, 'Tension', 7], [7, 'Blockade', 20], [20, 'Strike', 31], [31, 'Answer', 45], [45, 'Round end', 50], [50, 'Talks', 56], [56, 'Lifted', 63], [63, 'Ceasefire', 99]];
$('#chapters').innerHTML = chaps.map(([t, l, e]) => `<button class="chap" data-t="${t}" data-e="${e}">${l}</button>`).join('');
for (const b of document.querySelectorAll('.chap')) b.addEventListener('click', () => { seek(+b.dataset.t); userCam = false; setPlaying(true); });
$('#prog').addEventListener('click', (e) => { const r = e.currentTarget.getBoundingClientRect(); seek(((e.clientX - r.left) / r.width) * END); userCam = false; });
const playBtn = $('#play');
function setPlaying(p) { playing = p; playBtn.textContent = p ? 'Pause' : (clock >= END ? 'Watch again' : 'Play'); playBtn.setAttribute('aria-pressed', String(p)); }
playBtn.addEventListener('click', () => { if (clock >= END) { seek(0); userCam = false; } setPlaying(!playing); if (playing) userCam = false; });
$('#quality').textContent = quality === 'high' ? 'Lighter graphics' : 'Full graphics';
$('#quality').addEventListener('click', () => { try { localStorage.setItem('wg-quality', quality === 'high' ? 'low' : 'high'); } catch (e) { /* ignore */ } location.reload(); });

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.maxPolarAngle = 1.35; controls.minDistance = 8; controls.maxDistance = 320;
controls.addEventListener('start', () => { userCam = true; $('#freecam').hidden = false; });
$('#freecam').addEventListener('click', () => { userCam = false; $('#freecam').hidden = true; });

// Hover a nation: its name, and its seat lights up. Names only on hover.
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2();
const tip = $('#tip');
let hoverN = -1;
canvas.addEventListener('pointermove', (e) => {
  const r = canvas.getBoundingClientRect();
  mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(mouse, camera);
  const hit = ray.intersectObject(W.terrain)[0];
  if (hit && hit.point.y > 0.05) {
    hoverN = nationAt(hit.point.x, hit.point.z);
    const n = NATIONS[hoverN];
    tip.textContent = n.name; tip.style.transform = `translate(${e.clientX - r.left + 14}px, ${e.clientY - r.top + 10}px)`; tip.hidden = false;
  } else { hoverN = -1; tip.hidden = true; }
});
canvas.addEventListener('pointerleave', () => { hoverN = -1; tip.hidden = true; });
canvas.addEventListener('click', () => { if (hoverN >= 0) table.open(NATIONS[hoverN].key); });

function resize() {
  const r = canvas.parentElement.getBoundingClientRect();
  W.resize(Math.max(1, r.width), Math.max(1, r.height));
}
new ResizeObserver(resize).observe(canvas.parentElement);
resize();

// ---------------- loop ----------------
let last = performance.now();
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  if (playing) { step(dt); if (clock >= END) { clock = END; setPlaying(false); } } else { fx.update(0); poseWorld(clock); }
  render(dt);
  requestAnimationFrame(frame);
}
function render(dt = 0) {
  const sh = shotAt(clock);
  if (!userCam) {
    let look = sh.look.clone();
    const live = missiles.find((m) => !m.done);
    if (live) look.lerp(live.pos, live.name === 'ballistic' ? 0.45 : 0.3);
    camera.position.copy(sh.pos); camera.lookAt(look); controls.target.copy(look);
    W.setFocus(...sh.focus);
  } else { controls.update(); W.setFocus(0.5, 0.2, 1.4); }
  const want = hoverN >= 0 ? hoverN : hi;
  if (want >= 0) W.tUniforms.uHi.value = want;
  hiAmt += ((want >= 0 ? 1 : 0) - hiAmt) * Math.min(1, dt * 8);
  W.tUniforms.uHiAmt.value = hiAmt;
  W.tUniforms.uLabelAmt.value = Math.min(1, Math.max(0.15, (camera.position.y - 20) / 60));
  W.tUniforms.uCloudAmt.value = Math.min(1, Math.max(0, (camera.position.y - 22) / 70));
  tickFlags(scene, clock);
  for (const s of spinners) s.rotation.y = clock * 2.5;
  const st = table.update(clock);
  updateUi(st);
  W.composer.render(dt);
}

window.__wg = { seek: (t) => { seek(t); setPlaying(false); render(); }, render, play: () => setPlaying(true), quality };
seek(0);
if (/[?&]t=/.test(location.search)) { window.__wg.seek(+location.search.match(/t=([\d.]+)/)[1]); }
requestAnimationFrame(frame);
$('#loading').remove();
