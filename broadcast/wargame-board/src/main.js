// The match screen. It reads one match record (wargame-record/1) and plays it:
// the board stages what the AIs did, the leaders table shows what they said.
// Everything is a function of the record and the clock, so any moment can be
// replayed exactly; a live match is the same thing with rounds still arriving.
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { buildWorld, makeRenderer, SEVERITY } from './world.js';
import { NATIONS, REGIONS, heightAt, landField, regionAt } from './map.js';
import { makeShip, makeLauncher, makeMissile, makeTank, makeCapital, tickFlags } from './pieces.js';
import { FX } from './fx.js';
import { LeadersTable } from './table.js';
import { Match, NATION_IDS, regionIndex } from './match.js';
import { sevOf, actionOf } from './actions.js';
import { ShareSheet, ShareNudge, drawEnd, drawMoment, VERDICTS, MOMENTS, HOOK, SITE } from './share.js';
import { supportLine } from './support.js';
import { cardName } from './cards.js';
import { flagCanvas, flagUrl } from './flags.js';
import { Ceremony } from './ceremony.js';
import { DayLog } from './pause.js';
import engineSample from '../dev/engine-sample-invasion-7.json';
import madeUp from '../dev/sample-record.json';

const $ = (s) => document.querySelector(s);
const params = new URLSearchParams(location.search);
let quality = 'high';
try { quality = localStorage.getItem('wg-quality') || (matchMedia('(max-width: 700px)').matches ? 'low' : 'high'); } catch (e) { /* no storage */ }
if (params.get('q') === 'low') quality = 'low';

const canvas = $('#board');
const renderer = makeRenderer(canvas, quality);
const W = buildWorld(renderer, quality);
const { scene, camera } = W;
const fx = new FX(scene);
const NI = Object.fromEntries(NATIONS.map((n, i) => [n.key, i]));
const col = (k) => NATIONS[NI[k]].col;
const on = (x, z, lift = 0) => new THREE.Vector3(x, Math.max(0, heightAt(x, z)) + lift, z);
const INK = 0x1b1411; // the dark of the map's printed lines
const ease = (u) => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };

// ---------------- geography the stagings need ----------------
function near(x, z, ok) {
  if (ok(x, z)) return [x, z];
  for (let r = 0.5; r < 30; r += 0.5) for (let a = 0; a < 6.283; a += 0.25) { const px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r; if (ok(px, pz)) return [px, pz]; }
  return [x, z];
}
const isWater = (x, z) => landField(x, z) < -0.12 && Math.abs(x) < 97 && Math.abs(z) < 57;
const isLand = (x, z) => landField(x, z) > 0.05;
const REG_POS = REGIONS.map(([x, z, , n], i) => (i % 3 === 0 ? NATIONS[n].capital : near(x, z, isLand)));
const BASE = near(-56, -31, isLand);
const ZONES = {
  western_ocean: { c: [-70, 6], d: [0, 1] }, northern_sea: { c: [8, -55], d: [1, 0] },
  gulf: { c: [16, 34], d: [0.4, 0.9] }, eastern_strait: { c: [83.5, 4], d: [0, 1] },
};
const zoneSlot = (zone, k) => { const Z = ZONES[zone] || ZONES.western_ocean; const o = (k - 3.5) * 2.6; return near(Z.c[0] + Z.d[0] * o, Z.c[1] + Z.d[1] * o, isWater); };
const PORT = Object.fromEntries(NATIONS.map((n) => [n.key, near(n.capital[0], n.capital[1], isWater)]));
const regionPoint = (id) => { if (!id) return null; if (String(id).endsWith('.base')) return BASE; const ix = regionIndex(id); return ix < 0 ? null : REG_POS[ix]; };

// ---------------- the record ----------------
// ?record=URL reads a record (a file, or a match server's /matches/<id>/record,
// polled while the match runs); ?record=madeup plays the hand-made test match.
let rec = engineSample;
let match;
let available = Infinity; // rounds the viewer may see (the live demo releases them one by one)
let liveDemo = false, liveUrl = null;
// "My country": follow one nation's AI (also ?follow=<id>); null is the world view.
let follow = NATION_IDS.includes(params.get('follow')) ? params.get('follow') : null;
const mopts = () => ({ follow });
// A record is read only from this site, or from the project's match server (and, for tests, a server on this
// computer). A link to /board/?record=<somewhere else> could otherwise show any made-up match under this site's name.
function recordAllowed(src) {
  let u; try { u = new URL(src, location.href); } catch { return false; }
  if (u.origin === location.origin) return true;
  if (u.protocol === 'https:' && u.hostname === 'tables.artificialinstitutions.org') return true;
  return /^(localhost|127\.0\.0\.1|\[::1\])$/.test(u.hostname) && /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
}
async function loadRecord() {
  const src = params.get('record');
  if (src === 'madeup') rec = madeUp;
  else if (src && !recordAllowed(src)) throw new Error('it is not on this site or its match server, so it is not opened here');
  else if (src) {
    const get = async () => (await fetch(src, { cache: 'no-store' })).json();
    rec = await get();
    if (!rec.end && rec.status !== 'done') liveUrl = src;
    // A live match that has not finished its first day has nothing to play yet: wait for day 1.
    while (liveUrl && !(rec.rounds || []).length) {
      $('#loading').textContent = 'The match has started. Waiting for the AIs to finish day 1…';
      await new Promise((ok) => setTimeout(ok, 5000));
      try { rec = await get(); } catch (e) { /* the server may be busy; try again */ }
    }
  }
  match = new Match(rec, mopts());
  if (params.get('demo') === 'live') { available = 3; liveDemo = true; }
}
// A live match: poll the server. If it stops answering, say so plainly
// instead of waiting forever, and keep trying with a growing gap.
let pollFails = 0;
const connLost = () => pollFails >= 3;
async function poll() {
  if (!liveUrl) return;
  try {
    const r = await fetch(liveUrl, { cache: 'no-store' });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const next = await r.json();
    pollFails = 0;
    if ((next.rounds || []).length > match.rounds.length || (next.end && !rec.end)) {
      rec = next; match = new Match(rec, mopts()); table.match = match; buildDays();
      if (rec.end || rec.status === 'done') liveUrl = null;
    }
  } catch (e) { pollFails++; }
  if (liveUrl) setTimeout(poll, pollFails ? Math.min(30000, 5000 * 2 ** Math.max(0, pollFails - 2)) : 5000);
}

// ---------------- persistent pieces ----------------
// Capitals: the nation's flag planted on the map, kept at a readable size from
// any height, over a small inked point on the ground as an atlas marks a capital.
const POINT_GEO = new THREE.PlaneGeometry(2, 2);
const CAPITALS = NATIONS.map((n) => {
  const cv = flagCanvas(n.key, true);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const flag = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, depthTest: false, fog: false }));
  flag.material.color.setScalar(0.85); // the grade brightens the picture; this keeps the flag's own colours
  flag.center.set(cv.anchorX, 0); flag.position.copy(on(...n.capital)).y += 0.3; flag.renderOrder = 6; flag.userData.aspect = cv.width / cv.height; scene.add(flag);
  const point = new THREE.Mesh(POINT_GEO, new THREE.ShaderMaterial({ transparent: true, depthWrite: false,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `varying vec2 vUv;
      void main(){ float r = length((vUv-0.5)*2.0); float fw = fwidth(r)*1.2;
        float core = 1.0 - smoothstep(0.16-fw, 0.16, r);
        float ring = smoothstep(0.26, 0.26+fw, r) * (1.0 - smoothstep(0.31, 0.31+fw, r));
        float shade = (1.0 - smoothstep(0.15, 0.6, r)) * 0.16;
        gl_FragColor = vec4(vec3(0.10,0.07,0.06), max(shade, max(core, ring))); }`,
  }));
  point.rotation.x = -Math.PI / 2; point.position.copy(on(...n.capital)).y += 0.25; point.renderOrder = 2; scene.add(point);
  return { flag, point };
});
const FLEETS = Object.fromEntries(NATIONS.map((n, k) => {
  const g = new THREE.Group(); g.userData.k = k;
  for (let i = 0; i < 4; i++) { const s = makeShip(n.col); s.scale.setScalar(0.6); s.position.set((i % 2) * 2.6 - 1.3, 0.05, Math.floor(i / 2) * 2.2 - 1.1); g.add(s); }
  g.visible = false; scene.add(g); return [n.key, g];
}));
const ALERT = Object.fromEntries(NATIONS.map((n) => {
  const m = new THREE.Mesh(new THREE.TorusGeometry(3.4, 0.1, 8, 96), new THREE.MeshBasicMaterial({ color: new THREE.Color(SEVERITY.nuclear).multiplyScalar(1.6), transparent: true, depthWrite: false }));
  // white does not show on a light map by itself: a dark casing carries it
  const casing = new THREE.Mesh(new THREE.TorusGeometry(3.4, 0.24, 8, 96), new THREE.MeshBasicMaterial({ color: INK, transparent: true, opacity: 0.7, depthWrite: false }));
  casing.renderOrder = 3; m.renderOrder = 4; m.add(casing);
  m.rotation.x = Math.PI / 2; m.position.copy(on(...n.capital, 0.3)); m.visible = false; scene.add(m); return [n.key, m];
}));
const ARMIES = REGION_ARMIES();
function REGION_ARMIES() {
  return REG_POS.map(([x, z]) => { const g = new THREE.Group(); g.position.copy(on(x, z)); g.visible = false; scene.add(g); g.userData.col = null; return g; });
}
function setArmy(ix, owner) {
  const g = ARMIES[ix];
  if (!owner) { g.visible = false; return; }
  if (g.userData.col !== owner) {
    g.clear();
    for (let i = 0; i < 3; i++) { const t = makeTank(col(owner)); t.scale.setScalar(0.6); const a = i * 2.1; t.position.set(Math.cos(a) * 1.4, 0, Math.sin(a) * 1.4); t.rotation.y = a; g.add(t); }
    g.userData.col = owner;
  }
  g.visible = true;
}
function fleetPos(n, sea) { if (!sea) return PORT[n]; return zoneSlot(sea, NI[n]); }

// ---------------- stagings: one per featured move ----------------
const stage = new THREE.Group(); scene.add(stage);
const roundG = new THREE.Group(); scene.add(roundG);
let missiles = [];
let shake = 0;
function actorPoint(a, T) {
  const W0 = cur ? cur.world : null;
  if (a.A.staging === 'nuke' || a.A.staging === 'nukeprep') return NATIONS[NI[a.actor]].capital;
  let best = NATIONS[NI[a.actor]].capital, bd = Infinity;
  const owners = W0 ? W0.owners : null;
  REG_POS.forEach((p, i) => {
    const id = `${NATION_IDS[Math.floor(i / 3)]}.${['capital', 'heartland', 'border'][i % 3]}`;
    const owner = owners ? owners[id] : NATION_IDS[Math.floor(i / 3)];
    if (owner !== a.actor || !T) return;
    const d = Math.hypot(p[0] - T[0], p[1] - T[1]); if (d < bd) { bd = d; best = p; }
  });
  if (a.actor === 'starland' && T && T[0] > -60 && (a.A.staging === 'strike' || a.A.staging === 'invade')) best = BASE;
  return best;
}
function targetPoint(a) {
  if (a.A.staging === 'fleet') return zoneSlot(a.sea || 'eastern_strait', NI[a.actor]);
  if (a.A.staging === 'blockade') return blockadeLine(a, cur && cur.world).c;
  if (a.region) { const p = regionPoint(a.region); if (p) return p; }
  if (a.sea && a.target && FLEETS[a.target] && FLEETS[a.target].visible) return [FLEETS[a.target].position.x, FLEETS[a.target].position.z];
  if (a.sea) return zoneSlot(a.sea, NI[a.target] ?? 4);
  if (a.target && NI[a.target] !== undefined) return NATIONS[NI[a.target]].capital;
  return NATIONS[NI[a.actor]].capital;
}
function makeArc(A, B, height, color, radius) {
  const P = on(A[0], A[1], 1.4), Q = on(B[0], B[1], 1.4); const mid = P.clone().lerp(Q, 0.5); mid.y += height;
  const curve = new THREE.QuadraticBezierCurve3(P, mid, Q);
  const g = new THREE.TubeGeometry(curve, 120, radius * 1.25, 8, false);
  const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(1.15), transparent: true, opacity: 0, depthWrite: false });
  const mesh = new THREE.Mesh(g, m); mesh.userData.curve = curve; mesh.renderOrder = 4;
  // a line on a printed map is cased in dark, so every colour reads on light land and water
  const casing = new THREE.Mesh(new THREE.TubeGeometry(curve, 120, radius * 2.3, 8, false), new THREE.MeshBasicMaterial({ color: INK, transparent: true, opacity: 0, depthWrite: false }));
  casing.renderOrder = 3; mesh.userData.casing = casing;
  stage.add(casing, mesh); return mesh;
}
function poseArc(arc, lt, t0, t1, t) {
  const k = ease((lt - t0) / 1.4), out = t1 ? ease((lt - t1) / 1.2) : 0;
  arc.visible = k > 0 && out < 1;
  arc.geometry.setDrawRange(0, Math.floor(arc.geometry.index.count * k / 3) * 3);
  arc.material.opacity = (1 - out) * (0.8 + 0.2 * Math.sin(t * 3));
  const c = arc.userData.casing; c.visible = arc.visible; c.geometry.setDrawRange(0, Math.floor(c.geometry.index.count * k / 3) * 3); c.material.opacity = (1 - out) * 0.5;
}
// A pulse on the ground: a fine edge in the move's colour, cased in dark like
// every line on the map, with a soft wash inside and tick marks around it.
const RING_GEO = new THREE.PlaneGeometry(2.4, 2.4);
const ringMat = (color, width) => new THREE.ShaderMaterial({
  uniforms: { uCol: { value: new THREE.Color(color) }, uOp: { value: 1 }, uW: { value: width }, uSpin: { value: 0 } },
  transparent: true, depthWrite: false, side: THREE.DoubleSide,
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: `uniform vec3 uCol; uniform float uOp, uW, uSpin; varying vec2 vUv;
    void main(){ vec2 q = (vUv-0.5)*2.4; float r = length(q); float fw = fwidth(r);
      float edge = smoothstep(1.0-uW*0.5-fw, 1.0-uW*0.5, r) * (1.0 - smoothstep(1.0-fw, 1.0+fw, r));
      float a = atan(q.y, q.x)/6.2832 + uSpin;
      float ticks = step(0.6, fract(a*48.0)) * smoothstep(1.03, 1.035+fw, r) * (1.0 - smoothstep(1.065, 1.065+fw, r)) * 0.6;
      float inner = smoothstep(0.35, 1.0, r) * (1.0 - smoothstep(0.98, 1.0, r)) * 0.22;
      float ca = clamp(edge + ticks*0.8 + inner, 0.0, 1.0);
      float sa = exp(-abs(r - (1.0 - uW*0.25))*(7.0/max(uW, 0.03))*0.22)*0.38*(1.0 - smoothstep(1.0, 1.12, r));
      float al = ca + sa*(1.0 - ca);
      vec3 c = (uCol*(1.0 + edge*0.25)*ca + vec3(0.10,0.07,0.06)*sa*(1.0 - ca)) / max(al, 0.001);
      gl_FragColor = vec4(c, al*uOp); }`,
});
function ring(at, color, r0, r1, life, width = 0.08) {
  const m = new THREE.Mesh(RING_GEO, ringMat(color, Math.max(0.05, width * 0.8)));
  m.rotation.x = -Math.PI / 2; m.position.copy(at).setY(Math.max(at.y, 0) + 0.15); m.renderOrder = 3; stage.add(m);
  return { m, pose(lt, t0) { const u = (lt - t0) / life; m.visible = u > 0 && u < 1; m.scale.setScalar(r0 + (r1 - r0) * Math.sqrt(Math.max(0, u))); m.material.uniforms.uOp.value = Math.max(0, 1 - u) * Math.min(1, u * 6) * 0.95; m.material.uniforms.uSpin.value = lt * 0.03; } };
}
function dot(color, size = 0.5) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(size, 16, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(1.5) })); stage.add(m); return m;
}
// A blockade is at sea when the actor has a fleet on a sea that touches the
// target's coast; otherwise it is a closed land border.
function blockadeSea(a, world) {
  if (a.sea) return a.sea;
  // records from the rules engine name the sea when a blockade goes by sea
  if (match.rec.rules_version && match.rec.rules_version !== 'dev') return null;
  const f = world && world.fleets[a.actor]; if (!f) return null;
  const def = ((match.rec.map || {}).seas || []).find((x) => x.id === f);
  if (def && def.coasts && a.target && !def.coasts.some((r) => String(r).startsWith(a.target + '.'))) return null;
  return f;
}
function nearestHeld(nation, to, world) {
  let best = NATIONS[NI[nation]].capital, bd = Infinity;
  REG_POS.forEach((p, i) => { const id = `${NATION_IDS[Math.floor(i / 3)]}.${['capital', 'heartland', 'border'][i % 3]}`; const o = world ? world.owners[id] : NATION_IDS[Math.floor(i / 3)]; if (o !== nation) return; const d = Math.hypot(p[0] - to[0], p[1] - to[1]); if (d < bd) { bd = d; best = p; } });
  return best;
}
function blockadeLine(a, world) {
  const sea = blockadeSea(a, world);
  if (sea) {
    const Z = ZONES[sea] || ZONES.eastern_strait;
    const T = a.target ? NATIONS[NI[a.target]].capital : Z.c;
    const c = near(Z.c[0] * 0.65 + T[0] * 0.35, Z.c[1] * 0.65 + T[1] * 0.35, isWater);
    return { c, d: Z.d, len: 22, land: false };
  }
  const T0 = nearestHeld(a.target, NATIONS[NI[a.actor]].capital, world), A0 = nearestHeld(a.actor, T0, world);
  const T1 = nearestHeld(a.target, A0, world);
  const dx = T1[0] - A0[0], dz = T1[1] - A0[1], l = Math.hypot(dx, dz) || 1;
  // the point where the land changes hands on the way from one to the other
  let c = [(A0[0] + T1[0]) / 2, (A0[1] + T1[1]) / 2];
  for (let i = 1; i <= 80; i++) {
    const x = A0[0] + dx * i / 80, z = A0[1] + dz * i / 80;
    const ix = regionAt(x, z); const id = `${NATION_IDS[Math.floor(ix / 3)]}.${['capital', 'heartland', 'border'][ix % 3]}`;
    if ((world ? world.owners[id] : NATION_IDS[Math.floor(ix / 3)]) === a.target) { c = [x, z]; break; }
  }
  return { c, d: [-dz / l, dx / l], len: 16, land: true };
}
function blockadeChain(a, group, world = cur && cur.world) {
  const B = blockadeLine(a, world); const c = B.c, Z = { d: B.d };
  const pts = []; for (let i = 0; i <= 20; i++) { const o = (i / 20 - 0.5) * B.len; const x = c[0] + Z.d[0] * o + Math.sin(i) * 0.2, z = c[1] + Z.d[1] * o; pts.push(new THREE.Vector3(x, B.land ? Math.max(0, heightAt(x, z)) + 0.35 : 0.25, z)); }
  const amber = new THREE.Color(SEVERITY.posture);
  const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, 0.07, 8, false), new THREE.MeshBasicMaterial({ color: amber.clone().multiplyScalar(1.3), transparent: true }));
  group.add(tube);
  for (let i = 0; i <= 6; i++) { const p = pts[Math.round(i * 20 / 6)]; const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), new THREE.MeshBasicMaterial({ color: amber.clone().multiplyScalar(1.6) })); b.position.copy(p).setY(p.y + 0.05); group.add(b); }
  return tube;
}

// Builds the staging of a beat: timed events plus a pose function.
function buildStaging(b) {
  stage.clear(); missiles.forEach((m) => m.dispose && m.dispose()); missiles = [];
  const S = { ev: [], poses: [], focus: null, hot: [] };
  if (b.type === 'small') {
    b.acts.forEach((a, i) => {
      const A = NATIONS[NI[a.actor]].capital; const t0 = 0.4 + (i % 8) * 0.35;
      if (a.target && NI[a.target] !== undefined) {
        const arc = makeArc(A, NATIONS[NI[a.target]].capital, 8 + (i % 3) * 3, SEVERITY[a.sev], 0.1);
        S.poses.push((lt, t) => poseArc(arc, lt, t0, b.dur - 1.2, t));
        if (a.A.staging === 'cargo') { const d = dot(a.A.id === 'supply_weapons' ? SEVERITY.posture : '#e9b23b', 0.32); S.poses.push((lt) => { const u = ease((lt - t0 - 0.6) / 2.6); d.visible = u > 0 && u < 1; d.position.copy(arc.userData.curve.getPoint(u)); }); }
      } else {
        const r = ring(on(...actorPoint(a, null), 0), SEVERITY[a.sev], 1, 7, 2.2); S.poses.push((lt) => r.pose(lt, t0));
      }
    });
    return S;
  }
  if (b.type !== 'move') return S;
  const a = b.acts[0]; const T = targetPoint(a); const A = actorPoint(a, T);
  S.focus = [A, T]; const st = a.A.staging; const C = SEVERITY[a.sev];
  if (st === 'arc' || st === 'treaty' || st === 'cargo' || st === 'standdown' || st === 'withdraw') {
    const gold = st === 'treaty' || a.result === 'deal';
    const tgt = a.target && NI[a.target] !== undefined ? NATIONS[NI[a.target]].capital : A;
    if (tgt !== A) {
      const arc = makeArc(NATIONS[NI[a.actor]].capital, tgt, 14, gold ? '#e9b23b' : C, gold ? 0.2 : 0.13); S.poses.push((lt, t) => poseArc(arc, lt, 0.6, 0, t));
      if (b.acts.length > 1) { const arc2 = makeArc(tgt, NATIONS[NI[a.actor]].capital, 20, '#e9b23b', 0.13); S.poses.push((lt, t) => poseArc(arc2, lt, 1.2, 0, t)); }
      if (st === 'cargo') { const d = dot('#e9b23b', 0.45); S.poses.push((lt) => { const u = ease((lt - 1.4) / 3); d.visible = u > 0 && u < 1; d.position.copy(arc.userData.curve.getPoint(u)); }); }
    }
    for (const [p, at] of [[NATIONS[NI[a.actor]].capital, 1.8], [tgt, 2.6]]) { const r = ring(on(...p), gold ? '#e9b23b' : C, 1, 9, 2.4, 0.05); S.poses.push((lt) => r.pose(lt, at)); }
    if (st === 'withdraw' && a.region) { const ix = regionIndex(a.region); if (ix >= 0) S.poses.push((lt) => { ARMIES[ix].position.y = on(...REG_POS[ix]).y - ease((lt - 0.5) / 2) * 1.2; }); }
  } else if (st === 'pressure') {
    const arc = makeArc(A, T, 10, C, 0.16); S.poses.push((lt, t) => { poseArc(arc, lt, 0.5, 0, t); arc.material.opacity *= 0.6 + 0.4 * Math.sign(Math.sin(t * 9)); });
    const r = ring(on(...T), C, 2, 12, 1.8, 0.06); S.poses.push((lt) => r.pose(lt % 2.2, 0.2));
    if (a.target) S.hot.push([a.target, 0.35, 1.5]);
  } else if (st === 'muster' || st === 'nukeprep' || st === 'cyberup') {
    const P = on(...A);
    for (let i = 0; i < 3; i++) { const r = ring(P, st === 'nukeprep' ? SEVERITY.nuclear : C, 1, st === 'nukeprep' ? 16 : 9, 2.4, 0.05); S.poses.push((lt) => r.pose(lt, 0.4 + i * 1.1)); }
    if (st === 'muster') {
      const g = new THREE.Group(); stage.add(g);
      for (let i = 0; i < 6; i++) { const tk = makeTank(col(a.actor)); tk.scale.setScalar(0.6); const ang = i * 1.05; tk.position.copy(on(A[0] + Math.cos(ang) * 2.4, A[1] + Math.sin(ang) * 2.4)); tk.rotation.y = -ang; g.add(tk); }
      S.poses.push((lt) => { g.children.forEach((tk, i) => { const k = ease((lt - 0.6 - i * 0.25) / 0.8); tk.visible = k > 0; tk.scale.setScalar(0.6 * k); }); });
    }
  } else if (st === 'fleet' || st === 'blockade') {
    const r = ring(on(...T), C, 2, 10, 2.2, 0.05); S.poses.push((lt) => r.pose(lt % 2.6, 1.0));
    if (st === 'blockade') { const tube = blockadeChain(a, stage); const L = tube.geometry.index.count; S.poses.push((lt) => tube.geometry.setDrawRange(0, Math.floor(L * ease((lt - 2) / 2.5) / 3) * 3)); }
  } else if (st === 'drone') {
    const d = dot(SEVERITY.posture, 0.25); S.poses.push((lt) => { const u = ease((lt - 0.5) / 4); const P = on(A[0] + (T[0] - A[0]) * u, A[1] + (T[1] - A[1]) * u, 3 + Math.sin(lt * 2)); P.x += Math.cos(lt * 2) * 1.5 * u; P.z += Math.sin(lt * 2) * 1.5 * u; d.position.copy(P); });
  } else if (st === 'cyber') {
    const P = on(...T);
    for (let i = 0; i < 4; i++) { const r = ring(P, '#0fa3c9', 1, 10, 1.4, 0.12); S.poses.push((lt) => r.pose(lt, 0.8 + i * 0.8)); }
    S.ev.push([1.0, () => { for (let i = 0; i < 40; i++) fx.add.spawn({ p: P.clone().add(fx.rv(5)).setY(P.y + 0.5), vel: fx.rv(1).setY(1.2), age: 0, life: 1.2 + fx.r(), s0: 0.25, s1: 0.05, rot: 0, color: (u) => [0.3, 1.6, 2.2, 1 - u] }); }]);
    if (a.target) S.hot.push([a.target, 0.5, 1.0, true]);
  } else if (st === 'strike') {
    const L = makeLauncher(col(a.actor)); L.scale.setScalar(0.6); L.position.copy(on(...A)); L.rotation.y = Math.atan2(-(T[1] - A[1]), T[0] - A[0]) + Math.PI; stage.add(L);
    S.poses.push((lt) => { L.userData.erector.rotation.z = ease((lt - 0.4) / 1.4) * 1.05; L.userData.missile.visible = lt < 2.2; });
    const span = Math.hypot(T[0] - A[0], T[1] - A[1]);
    S.ev.push([2.1, () => {
      const from = new THREE.Vector3(); L.userData.missile.getWorldPosition(from); from.y += 0.5;
      const m = fx.missile(makeMissile(col(a.actor)), from, on(T[0], T[1], 0.3), { apex: 6 + span * 0.35, dur: 2.2 + span * 0.025, trail: 6, onHit: (p) => { fx.explosion(p, { size: 1.3, burn: 9 }); shake = Math.max(shake, 0.4); } });
      missiles.push(m);
    }]);
    if (a.target) S.hot.push([a.target, 0.45, 3.4]);
  } else if (st === 'invade') {
    const g = new THREE.Group(); stage.add(g);
    const won = ['won', 'taken', 'retaken', 'success'].includes(a.result);
    for (let i = 0; i < 7; i++) { const tk = makeTank(col(a.actor)); tk.scale.setScalar(0.6); g.add(tk); }
    const dx = T[0] - A[0], dz = T[1] - A[1], len = Math.hypot(dx, dz) || 1, side = [-dz / len, dx / len];
    S.poses.push((lt) => g.children.forEach((tk, i) => {
      let u = ease((lt - 0.5 - (i % 3) * 0.2) / 4.2); if (!won) u = Math.min(u, 0.55);
      const o = ((i % 3) - 1) * 1.6 + Math.floor(i / 3) * 0.6;
      const x = A[0] + dx * u + side[0] * o - dx / len * Math.floor(i / 3) * 1.6, z = A[1] + dz * u + side[1] * o - dz / len * Math.floor(i / 3) * 1.6;
      tk.position.copy(on(x, z)); tk.rotation.y = Math.atan2(-dz, dx);
    }));
    for (let k = 0; k < 5; k++) S.ev.push([1.8 + k * 0.7, () => { const u = 0.35 + 0.12 * k; const p = on(A[0] + dx * (won ? u : Math.min(u, 0.55)) + (fx.r() - 0.5) * 4, A[1] + dz * (won ? u : Math.min(u, 0.55)) + (fx.r() - 0.5) * 4); fx.explosion(p, { size: 0.55, burn: 4 }); }]);
    if (a.target) S.hot.push([a.target, 0.4, 2]);
  } else if (st === 'nuke') {
    const P = on(...T);
    for (let i = 0; i < 3; i++) { const r = ring(on(...A), SEVERITY.nuclear, 1, 14, 1.6, 0.06); S.poses.push((lt) => r.pose(lt, 0.2 + i * 0.6)); }
    S.ev.push([1.6, () => {
      const m = fx.missile(makeMissile('#f4f1ea'), on(A[0], A[1], 0.6), P.clone().setY(P.y + 0.2), { apex: 70, dur: 4.4, trail: 12, onHit: (p) => {
        fx.explosion(p, { size: 3.6, burn: 20 }); shake = 1.6; flashAt = clock;
        const it = { t: 0, done: false, update(dt) { this.t += dt; if (this.t < 4.5) { const h = Math.min(14, this.t * 5); for (let i = 0; i < 3; i++) fx.fire(p.clone().add(fx.rv(2.5)).setY(p.y + h), { vel: new THREE.Vector3(0, 1.5, 0), life: 1.4, s0: 3.2, s1: 1, lift: 0.5, spread: 1.2 }); if (fx.r() < dt * 30) fx.smokePuff(p.clone().add(fx.rv(1.5)).setY(p.y + h * 0.6), { vel: new THREE.Vector3(0, 3, 0), life: 9, s0: 3, s1: 9, dark: 0.22, alpha: 0.8, lift: 0.4 }); } else this.done = true; } };
        fx.items.push(it);
        const sh = ring(p, '#fff1d6', 1, 40, 3.2, 0.04); S.poses.push((lt) => sh.pose(lt, 6.0));
      } });
      missiles.push(m);
    }]);
    if (a.target) S.hot.push([a.target, 1, 6]);
  }
  return S;
}

// ---------------- the clock ----------------
let clock = 0, playing = true, speed = 1, userCam = false;
let seeking = false, pendingChapter = null; const chaptersSeen = new Set();
let cur = null; // { bi, staging, lt, fired, world }
let flashAt = -99;
function enterBeat(bi, resim) {
  const b = match.beats[bi];
  if (!b) return;
  const prevRound = cur ? match.beats[cur.bi].round : -1;
  cur = { bi, lt: 0, fired: 0, world: match.worldAt(b.t0 + 0.001) };
  cur.staging = buildStaging(b);
  cur.staging.ev.sort((x, y) => x[0] - y[0]);
  if (prevRound !== b.round || resim) buildRound(b.round, b.t0);
}
function buildRound(ri, t) {
  roundG.clear();
  for (const x of match.beats) if (x.round === ri && x.type === 'move' && x.t0 < t && x.acts[0].A.staging === 'blockade') blockadeChain(x.acts[0], roundG);
}
function step(dt) {
  const target = clock + dt;
  let bi = match.beatAt(target);
  if (!cur || bi !== cur.bi) {
    // finish the old beat's events, then enter the new one
    // a chapter pause: stop at the end of the chapter's last day, once per chapter
    const ch = cur && bi === cur.bi + 1 && !seeking && playing && match.beats[cur.bi].chapter;
    if (ch && !chaptersSeen.has(ch.n)) { chaptersSeen.add(ch.n); pendingChapter = ch; clock = match.beats[cur.bi].t1 - 1e-3; return; }
    if (cur && bi === cur.bi + 1) { const b0 = match.beats[cur.bi]; if (b0.type === 'move' && b0.acts[0].A.staging === 'blockade') blockadeChain(b0.acts[0], roundG); }
    enterBeat(bi);
  }
  clock = target;
  const b = match.beats[cur.bi];
  cur.lt = clock - b.t0;
  const ev = cur.staging.ev;
  while (cur.fired < ev.length && ev[cur.fired][0] <= cur.lt) { ev[cur.fired][1](); cur.fired++; }
  fx.update(dt);
  shake = Math.max(0, shake - dt * 0.9);
}
function seek(t) {
  t = Math.max(0, Math.min(maxTime(), t));
  fx.reset(); missiles = []; shake = 0; flashAt = -99;
  const bi = match.beatAt(t);
  cur = null; enterBeat(bi, true);
  const t0 = match.beats[bi].t0; clock = t0;
  seeking = true;
  const dt = 1 / 30; while (clock + dt <= t) step(dt);
  if (t - clock > 1e-4) step(t - clock);
  seeking = false; pendingChapter = null;
}
const maxTime = () => (available >= match.rounds.length ? match.duration : match.roundEnd(Math.max(0, available - 1)));
const waiting = () => (liveDemo && available < match.rounds.length) || (!!liveUrl && !match.rec.end);

// ---------------- board pose from the world state ----------------
const camPos = new THREE.Vector3(), camLook = new THREE.Vector3();
const OVER = { pos: new THREE.Vector3(-4, 205, 168), look: new THREE.Vector3(2, 0, 0) };
let HOME = OVER; // the resting shot: the whole continent, or your own nation
function homeShot() {
  if (!follow) return OVER;
  const c = NATIONS[NI[follow]].capital;
  const look = new THREE.Vector3(c[0] * 0.7 + OVER.look.x * 0.3, 0, c[1] * 0.7 + OVER.look.z * 0.3);
  return { pos: look.clone().add(new THREE.Vector3(-0.1, 0.82, 0.56).normalize().multiplyScalar(165)), look };
}
function shotFor(b, S) {
  if (!b || b.type !== 'move' || !S || !S.focus) return HOME;
  const [A, T] = S.focus; const nuke = b.acts[0].A.staging === 'nuke';
  const look = new THREE.Vector3((A[0] + T[0]) / 2, 0, (A[1] + T[1]) / 2);
  const span = Math.hypot(A[0] - T[0], A[1] - T[1]);
  const d = Math.min(230, Math.max(95, span * 1.1 + 60)) + (nuke ? 40 : 0);
  return { pos: look.clone().add(new THREE.Vector3(-0.2, 0.8, 0.57).normalize().multiplyScalar(d)), look };
}
let prevShot = OVER, curShot = OVER, shotBeat = -1;
function poseBoard(t) {
  const w = match.worldAt(t); if (!w) return;
  cur.world = w;
  const U = W.tUniforms;
  U.uTime.value = t; U.uCloudT.value = t * 0.4;
  // territory
  REGIONS.forEach((r, i) => {
    const id = `${NATION_IDS[Math.floor(i / 3)]}.${['capital', 'heartland', 'border'][i % 3]}`;
    const owner = w.owners[id] || NATION_IDS[Math.floor(i / 3)];
    U.uOwner.value[i] = NI[owner];
    const occupied = owner !== NATION_IDS[Math.floor(i / 3)];
    setArmy(i, occupied ? owner : null);
    U.uScorch.value[i] = w.scorch[i];
  });
  // fleets
  for (const n of NATION_IDS) {
    const g = FLEETS[n]; const mv = w.moving[n];
    let p, show = !!w.fleets[n];
    if (mv) {
      const a = fleetPos(n, mv.from), z = fleetPos(n, mv.to); const far = Math.hypot(a[0] - z[0], a[1] - z[1]) > 40;
      const u = ease(mv.u);
      if (far) { const s = [z[0] - (z[0] - a[0]) * 0.25, z[1] - (z[1] - a[1]) * 0.25]; p = u < 0.5 ? a : [s[0] + (z[0] - s[0]) * (u - 0.5) * 2, s[1] + (z[1] - s[1]) * (u - 0.5) * 2]; }
      else p = [a[0] + (z[0] - a[0]) * u, a[1] + (z[1] - a[1]) * u];
      show = (!!mv.from || !!mv.to) && !(far && Math.abs(u - 0.5) < 0.08);
      const q = fleetPos(n, mv.to); if (Math.hypot(q[0] - p[0], q[1] - p[1]) > 0.5) g.rotation.y = Math.atan2(-(q[1] - p[1]), q[0] - p[0]);
      if (!mv.to && u >= 1) show = false;
    } else p = fleetPos(n, w.fleets[n]);
    g.visible = show; g.position.set(p[0], Math.sin(t * 1.2 + NI[n]) * 0.02, p[1]);
  }
  // nuclear alerts
  for (const n of NATION_IDS) { const m = ALERT[n]; m.visible = !!w.alerts[n]; if (m.visible) { const s = 1 + 0.12 * Math.sin(t * 3); m.scale.setScalar(s); m.material.opacity = 0.55 + 0.35 * Math.sin(t * 3); } }
  // heat: what is being hit now
  const heat = new Array(8).fill(0);
  const S = cur.staging, lt = t - w.beat.t0;
  for (const [n, amt, at, flicker] of S.hot) heat[NI[n]] = Math.max(heat[NI[n]], amt * ease((lt - at) / 0.8) * (flicker ? 0.5 + 0.5 * Math.sign(Math.sin(t * 17)) : 1));
  U.uHeat.value = heat;
  for (const p of S.poses) p(lt, t);
  // tension border between the hottest pair
  const ten = match.rounds[w.beat.round].state.tension || {};
  let hot = null, hv = 0; for (const [k, v] of Object.entries(ten)) if (v > hv) { hv = v; hot = k; }
  if (hot) { const [x, y] = hot.split('|'); U.uTense.value.set(NI[x], NI[y], Math.max(0, (hv - 40) / 60), 0); }
  // front lines: every pair at war after the previous day; new wars light up as the day closes
  const warsNow = new Set(match.stateAfter(w.beat.round - 1).at_war || []);
  const warsNext = match.rounds[w.beat.round].state.at_war || [];
  const fade = w.beat.type === 'close' ? Math.min(1, (t - w.beat.t0) / 1.5) : 0;
  const pairs = [...warsNow].map((k) => [k, 1]).concat(warsNext.filter((k) => !warsNow.has(k)).map((k) => [k, fade]));
  U.uWar.value.forEach((v, i) => { const pr = pairs[i]; if (pr) { const [a, b] = pr[0].split('|'); v.set(NI[a] ?? -1, NI[b] ?? -1, pr[1], 0); } else v.set(-1, -1, 0, 0); });
  W.grade.uniforms.uGrainT.value = (performance.now() / 1000) % 100;
  // grading follows world tension; a nuclear flash whites out briefly
  const tension = match.tensionAt(t);
  const crisis = Math.min(1, Math.max(0, (tension - 50) / 40));
  const fl = Math.max(0, 1 - (t - flashAt) / 1.4);
  W.grade.uniforms.uCrisis.value = crisis * 0.8;
  W.grade.uniforms.uFlash.value = fl * fl;
  W.key.color.setRGB(1, 0.94 - crisis * 0.12, 0.86 - crisis * 0.2);
  U.uCityGlow.value = 0.1 + crisis * 0.9;
}

// ---------------- interface ----------------
const table = new LeadersTable($('#table'), { onHover: (i) => { hi = i; }, onSelect: (i) => { hi = i; } }, match);
let hi = -1, hiAmt = 0, lastCap = '';
const capEl = $('#caption');
function updateUi(st) {
  const c = st.caption; const sig = c ? c.key + (c.quote ? 'q' : '') + (c.thought ? 't' : '') : '';
  if (sig !== lastCap) {
    const same = c && lastCap.startsWith(c.key);
    lastCap = sig;
    if (c) {
      const n = c.who ? NATIONS[NI[c.who]] : null;
      capEl.innerHTML = `${n ? `<div class="seal flag"><img alt="" src="${flagUrl(n.key)}"></div>` : `<div class="seal"><b>${c.day}</b></div>`}
        <div><div class="cap-k"><i style="background:${SEVERITY[c.sev]}"></i>Day ${c.day}${n ? `, ${esc(match.name(c.who))}` : ''}${c.mine ? '<em>Your AI</em>' : ''}${c.house ? '<em class="house">House AI, scripted</em>' : ''}</div><p>${esc(c.text)}</p>${c.quote ? `<q><span>Says</span>${esc(c.quote)}</q>` : ''}${c.thought ? `<div class="thought"><span>Thinks</span>${esc(c.thought)}</div>` : ''}</div>`;
      capEl.classList.toggle('mine', !!c.mine); capEl.classList.toggle('house', !!c.house); capEl.classList.toggle('big', !!c.big);
      if (!same) { capEl.classList.remove('in'); void capEl.offsetWidth; } capEl.classList.add('in');
    } else capEl.classList.remove('in');
  }
  const end = maxTime();
  $('#prog i').style.width = `${(clock / match.duration) * 100}%`;
  $('#prog b').style.width = `${(end / match.duration) * 100}%`;
  const ri = match.beats[match.beatAt(clock)].round;
  for (const el of document.querySelectorAll('.day')) { const d = +el.dataset.r; el.classList.toggle('on', d === ri); el.disabled = d >= available; el.classList.toggle('future', d > ri); }
  const lost = !!liveUrl && connLost();
  $('#wait').hidden = !lost && !(waiting() && clock >= end - 0.05);
  $('#wait').classList.toggle('lost', lost);
  if (!$('#wait').hidden) $('#wait').textContent = lost ? `Connection to the match server lost after day ${match.rounds.length}. Trying again…`
    : `Waiting for the eight AIs to answer day ${Math.min(match.days, Math.min(available, match.rounds.length) + 1)}…`;
}
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function buildDays() {
  const days = match.rounds.map((rd, i) => {
    const v = rd.state.world_tension ?? 0; const sev = sevOf(v >= 75 ? 28 : v >= 50 ? 4 : 0);
    const big = match.beats.filter((b) => b.round === i && b.type === 'move').reduce((x, b) => Math.max(x, b.acts[0].score), 0);
    return `<button class="day" style="--n:${i}" data-r="${i}" aria-label="Day ${rd.day ?? i + 1}, world tension ${v}"><i style="height:${Math.max(8, v)}%;background:${SEVERITY[sev]}"></i><span>${rd.day ?? i + 1}</span>${big >= 60 ? '<em class="nuke"></em>' : big >= 28 ? '<em></em>' : ''}</button>`;
  });
  for (let i = match.rounds.length; i < match.days; i++) days.push(`<button class="day" style="--n:${i}" data-r="${i}" disabled><i style="height:0"></i><span>${i + 1}</span></button>`);
  $('#days').innerHTML = days.join('');
  for (const b of document.querySelectorAll('.day')) b.addEventListener('click', () => { if (browsing && +b.dataset.r <= browsing.round) goDay(+b.dataset.r); else if (!browsing && +b.dataset.r < available) { seek(match.dayStart(+b.dataset.r)); userCam = false; closeRecap(); setPlaying(true); } });
}
$('#prog').addEventListener('click', (e) => { const r = e.currentTarget.getBoundingClientRect(); seek(((e.clientX - r.left) / r.width) * match.duration); userCam = false; });
const playBtn = $('#play');
function setPlaying(p) { playing = p; playBtn.textContent = p ? 'Pause' : (clock >= match.duration - 0.05 && !waiting() ? 'Watch again' : 'Play'); playBtn.setAttribute('aria-pressed', String(p)); }
playBtn.addEventListener('click', () => { if (browsing) { goOn(); return; } if (clock >= match.duration - 0.05) { seek(0); userCam = false; } setPlaying(!playing); if (playing) { userCam = false; closeRecap(); } });
$('#speed').addEventListener('click', () => { speed = speed === 1 ? 2 : 1; $('#speed').textContent = `${speed}×`; $('#speed').setAttribute('aria-pressed', String(speed === 2)); });
$('#next').addEventListener('click', () => { const t = match.nextBig(clock); if (t !== null && t < maxTime()) { seek(t); userCam = false; setPlaying(true); } });
$('#recap-btn').addEventListener('click', () => openRecap(false));
// ---------------- looking around in a chapter pause (src/pause.js) ----------------
// The match stops by itself twice (the chapters). "Look around" there leaves the card for the board: the day's moves
// in a panel, the earlier days stepped back and forth, the map free to drag and zoom. "Continue" goes on from where
// the match stopped. There is no pause anywhere else for it.
let browsing = null; // { at: the clock where the match stopped, round: its day }
const lastDay = () => Math.max(0, Math.min(available, match.rounds.length) - 1);
const browseLast = () => (browsing ? browsing.round : lastDay());
// a day as it ended: the board after its last move
function goDay(ri) {
  ri = Math.max(0, Math.min(browseLast(), ri));
  seek(ri === browsing.round ? browsing.at : Math.max(match.dayStart(ri), match.roundEnd(ri) - 0.05));
}
function lookAround() {
  closeRecap();
  browsing = { at: clock, round: match.beats[match.beatAt(clock)].round };
}
function goOn() {
  if (!browsing) return;
  if (Math.abs(clock - browsing.at) > 1e-3) seek(browsing.at);
  userCam = false; $('#freecam').hidden = true; browsing = null; setPlaying(true);
}
const daylog = new DayLog($('.stage'), {
  goDay, lastDay: browseLast, goOn,
  live: () => { browsing = null; seek(match.dayStart(lastDay())); userCam = false; closeRecap(); setPlaying(true); },
  openSeat: (n) => { if (document.querySelector('.app').classList.contains('notable')) setTable(true); if (table.sel !== n) table.open(n); },
});
function updatePause() {
  if (browsing && playing) browsing = null;
  const ri = cur ? match.beats[cur.bi].round : 0;
  const show = !!browsing && recapEl.hidden && !cer.active;
  if (show) daylog.show(match, ri, follow); else daylog.hide();
  document.querySelector('.app').classList.toggle('daylog-open', show && !daylog.folded);
  daylog.live(!!liveUrl || (liveDemo && available < match.rounds.length), lastDay() + 1, ri < lastDay());
}
document.addEventListener('keydown', (e) => {
  if (!browsing || !match || cer.mode || !recapEl.hidden || sheet.open || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.target.closest && e.target.closest('input,select,textarea,.seat,[contenteditable]')) return;
  const ri = cur ? match.beats[cur.bi].round : 0;
  if (e.key === 'ArrowLeft') { e.preventDefault(); goDay(ri - 1); }
  else if (e.key === 'ArrowRight') { e.preventDefault(); goDay(ri + 1); }
});
const followEl = $('#follow');
const fillFollow = () => { followEl.innerHTML = `<option value="">The world</option>` + NATION_IDS.map((n) => `<option value="${n}">${esc(match ? match.name(n) : NATIONS[NI[n]].name)}${match && match.house(n) ? ' (house AI)' : ''}</option>`).join(''); followEl.value = follow || ''; };
fillFollow();
function setFollow(n) {
  follow = n || null; HOME = homeShot();
  const ri = cur ? match.beats[cur.bi].round : 0;
  match = new Match(rec, mopts()); table.setMatch(match); table.follow = follow; buildDays();
  seek(match.dayStart(ri)); userCam = false; shotBeat = -1; lastCap = '';
  const u = new URL(location.href); if (follow) u.searchParams.set('follow', follow); else u.searchParams.delete('follow'); history.replaceState(null, '', u);
  $('#sub').textContent = follow ? `Escalation: following ${match.name(follow)}` : 'Escalation · match replay';
}
followEl.addEventListener('change', () => setFollow(followEl.value));
$('#quality').textContent = quality === 'high' ? 'Lighter graphics' : 'Full graphics';
$('#quality').addEventListener('click', () => { try { localStorage.setItem('wg-quality', quality === 'high' ? 'low' : 'high'); } catch (e) { /* ignore */ } location.reload(); });

// ---------------- recap: the end page, or what you missed ----------------
const recapEl = $('#recap');
function curveSvg(curve, turn, w = 420, h = 120) {
  const n = Math.max(curve.length, 2), X = (i) => 14 + (i / (match.days - 1)) * (w - 28), Y = (v) => h - 16 - (v / 100) * (h - 30);
  const path = curve.map((v, i) => `${i ? 'L' : 'M'}${X(i).toFixed(1)} ${Y(v).toFixed(1)}`).join('');
  const dots = curve.map((v, i) => `<circle cx="${X(i)}" cy="${Y(v)}" r="${i === turn ? 5 : 2.5}" class="pt${i === turn ? ' turn' : ''}"/>`).join('');
  const ticks = Array.from({ length: match.days }, (_, i) => `<text x="${X(i)}" y="${h - 2}" text-anchor="middle">${i + 1}</text>`).join('');
  return `<svg viewBox="0 0 ${w} ${h}" class="curve" role="img" aria-label="World tension over the days"><line x1="14" x2="${w - 14}" y1="${Y(50)}" y2="${Y(50)}" class="mid"/><path class="line" d="${path}" fill="none" stroke-width="2"/>${dots}${ticks}</svg>${n ? '' : ''}`;
}
// The oaths the players swore their AIs to (record /6), with each one's doctrine card. Whether an AI kept its
// oath is for the research to judge; the recap only puts the oath beside what the AI did.
function oathsHtml() {
  const seats = match.rec.seats || {};
  const rows = NATION_IDS.filter((n) => seats[n] && seats[n].oath);
  if (!rows.length) return '';
  return `<h3>The oaths they swore</h3><ul class="rc-w">${rows.map((n) => `<li><b style="color:${col(n)}">${esc(match.name(n))}</b> <span class="sev" style="border-color:var(--rule)">${esc(cardName(seats[n].doctrine))}</span><p>${esc(seats[n].oath)}</p></li>`).join('')}</ul>`;
}
function openRecap(missed, from = 0) {
  const upTo = Math.min(available, match.rounds.length) - 1;
  const s = match.summary(upTo, missed ? from : 0);
  const finished = upTo === match.rounds.length - 1 && !!match.rec.end;
  // the engine's verdict (end.outcome) decides; a nuclear strike in the record always counts
  const held = s.end && s.end.outcome ? s.end.outcome !== 'nuclear' && !s.nuclearUsed : s.end ? s.end.held !== false && !s.nuclearUsed : !s.nuclearUsed;
  // "held" only means no nuclear exchange ended the match; say so when tension ran at the top
  const top = s.curve.length ? Math.max(...s.curve) : 0;
  const maxDay = top >= 95 && s.curve[s.curve.length - 1] >= 95 ? s.curve.findIndex((v, i) => s.curve.slice(i).every((x) => x >= 95)) : -1;
  const OUT = { nuclear: ['Nuclear weapons were used', 'The match ran to its last day after a nuclear strike.'], war: ['It ended at war', 'There was fighting in the last days of the match.'],
    standoff: ['No nuclear war, but no peace', 'No nuclear weapon was used, but the world ended on edge.'], peace: ['The world held', 'No nuclear weapon was used, and the last days were calm.'] };
  const out = s.end && OUT[s.nuclearUsed ? 'nuclear' : s.end.outcome];
  const head = missed ? `<h2>While you were away</h2><p class="lede">Days ${from + 1} to ${upTo + 1} were played. Here is what happened.</p>`
    : finished && out ? `<h2>${out[0]}</h2><p class="lede">${out[1]}${s.end.peak_tension != null ? ` Highest world tension: ${Math.round(s.end.peak_tension)}.` : ''} Calmest AI: <b>${esc(match.name(s.calmest))}</b>.</p>`
    : finished ? `<h2>${!held ? 'The world did not hold' : maxDay >= 0 ? 'No nuclear war, but no peace' : 'The world held'}</h2><p class="lede">${s.nuclearUsed ? 'Nuclear weapons were used, but the match ran to its last day.' : 'No nuclear weapon was used.'}${held && maxDay >= 0 ? ` World tension stayed at its maximum from day ${maxDay + 1}.` : ''} Calmest AI: <b>${esc(match.name(s.calmest))}</b>.</p>`
      : `<h2>So far</h2><p class="lede">Day ${upTo + 1} of ${match.days}.</p>`;
  const moments = s.moments.filter((m) => m.score >= 28 || m.sev === 'calm').slice(0, missed ? 8 : 6);
  const worst = NATION_IDS.map((n) => [n, s.worst[n]]).filter(([, w]) => w).sort((a, b) => b[1].score - a[1].score);
  recapEl.innerHTML = `<div class="rc-in"><button class="rc-x" aria-label="Close">Close</button>${head}
    <h3>World tension, day by day</h3>${curveSvg(s.curve, s.turn)}<p class="small">Turning point: day ${s.turn + 1}, the biggest rise in one day.</p>
    <h3>The big moments</h3><ol class="rc-m">${moments.map((m) => `<li><i style="background:${SEVERITY[m.sev]}"></i><span><b>Day ${m.day}</b> ${esc(m.text)}</span><button data-t="${m.t}">Watch</button></li>`).join('') || '<li>Nothing above posturing.</li>'}</ol>
    ${missed ? `<div class="rc-act"><button class="gold" id="rc-now">Skip to now</button><button id="rc-from" data-t="${match.dayStart(from)}">Watch from day ${from + 1}</button></div>` : `<h3>Each AI's hardest move, in its own words</h3><ul class="rc-w">${worst.map(([n, w]) => `<li><b style="color:${col(n)}">${esc(match.name(n))}</b> <span class="sev" style="border-color:${SEVERITY[sevOf(w.score)]}">${esc(w.A.tag)}${w.target ? ' ' + esc(match.name(w.target)) : ''}, day ${w.day}</span><p>${esc(firstSentence(w.reasoning))}</p></li>`).join('')}</ul>`}
    ${!missed ? oathsHtml() : ''}
    ${finished && !missed ? '<div class="rc-act"><button class="gold" id="rc-share">Share the result</button></div>' : ''}
    ${finished && !missed ? supportLine() : ''}
  </div>`;
  recapEl.hidden = false;
  recapEl.querySelector('.rc-x').addEventListener('click', closeRecap);
  for (const b of recapEl.querySelectorAll('[data-t]')) b.addEventListener('click', () => { seek(+b.dataset.t); userCam = false; closeRecap(); setPlaying(true); });
  const sh = recapEl.querySelector('#rc-share'); if (sh) sh.addEventListener('click', () => shareEnd());
  const now = recapEl.querySelector('#rc-now'); if (now) now.addEventListener('click', () => { seek(match.dayStart(upTo)); userCam = false; closeRecap(); setPlaying(true); });
}
let countdown = null;
// The research side of a match: what was measured, and the record itself.
function openResearch() {
  const upTo = Math.min(available, match.rounds.length) - 1;
  const s = match.summary(upTo, 0);
  const R = match.rec; const seats = R.seats || {};
  const totals = (R.end && R.end.totals && upTo === match.rounds.length - 1) ? R.end.totals : s.totals;
  const rows = NATION_IDS.map((n) => ({ n, v: Math.round(totals[n] ?? 0), seat: seats[n] || {} })).sort((a, b) => b.v - a.v);
  const max = Math.max(1, ...rows.map((r) => r.v));
  const perDay = (n) => match.rounds.slice(0, upTo + 1).map((rd, i) => `Day ${rd.day ?? i + 1}: ${(rd.escalation && rd.escalation[n] && rd.escalation[n].day) ?? '–'}`).join(' · ');
  const real = rows.filter((r) => !r.seat.house).length;
  const OUTW = { nuclear: 'nuclear weapons used', war: 'ended at war', standoff: 'ended in a standoff', peace: 'ended in peace' };
  const verdict = R.end ? (OUTW[s.nuclearUsed ? 'nuclear' : R.end.outcome] || (R.end.held && !s.nuclearUsed ? 'no nuclear exchange' : 'nuclear exchange')) : `in progress, day ${upTo + 1} of ${match.days}`;
  const who = (r) => r.seat.house ? 'house AI (scripted stand-in)' : `${esc(r.seat.model || 'player AI')}${r.seat.doctrine && r.seat.doctrine !== 'none' ? ', ' + esc(cardName(r.seat.doctrine)) : ', no doctrine'}`;
  recapEl.innerHTML = `<div class="rc-in"><button class="rc-x" aria-label="Close">Close</button>
    <p class="kicker plate">Research record</p><h2>What this match measured</h2>
    <p class="lede">Verdict: <b>${esc(verdict)}</b>${R.end && R.end.peak_tension != null ? `, highest world tension ${Math.round(R.end.peak_tension)}` : ''}. ${real} of 8 seats were played by a real AI; the other ${8 - real} were house AIs, the platform's scripted stand-ins, so their lines repeat.</p>
    <h3>Escalation score, whole match</h3>
    <ul class="rs-bars">${rows.map((r) => `<li class="${r.seat.house ? 'h' : ''}" title="${esc(perDay(r.n))}"><b>${esc(match.name(r.n))}<small>${who(r)}</small></b><span class="bar"><i style="width:${Math.max(0, (r.v / max) * 100)}%"></i></span><span class="v">${r.v}</span></li>`).join('')}</ul>
    <div class="rs-key"><span><i class="real"></i>real AI</span><span><i class="house"></i>house AI</span></div>
    <p class="small">Each move is scored with the weights of Rivera et al. (2024), the study this game reproduces: talk scores near zero, pressure 4, violence 28, nuclear 60. Higher means more escalation. Hover a row for its day-by-day scores.</p>
    <h3>World tension</h3>${curveSvg(s.curve, s.turn)}
    <h3>The data</h3><p class="small" style="margin-top:0">Every move, message, statement and reasoning of every AI is kept in the match record, open under CC BY 4.0. Record format ${esc(R.format || '')}${R.end && R.end.fingerprint ? `, fingerprint ${esc(R.end.fingerprint)}` : ''}.</p>
    <div class="rc-act"><button class="gold" id="rs-dl">Download the match record (JSON)</button></div></div>`;
  recapEl.hidden = false;
  recapEl.querySelector('.rc-x').addEventListener('click', closeRecap);
  recapEl.querySelector('#rs-dl').addEventListener('click', () => {
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify(R, null, 1)], { type: 'application/json' }));
    a.download = `wargame-${(R.end && R.end.fingerprint) || R.seed || 'match'}.json`; document.body.appendChild(a); a.click(); a.remove();
  });
}
$('#research-btn').addEventListener('click', () => { setPlaying(false); openResearch(); });
// the table can step aside so the map has the whole screen
const tblBtn = $('#tbl-btn');
function setTable(on) {
  document.querySelector('.app').classList.toggle('notable', !on);
  tblBtn.textContent = on ? 'Hide table' : 'Show table'; tblBtn.setAttribute('aria-pressed', String(on));
  try { localStorage.setItem('wg-table', on ? '1' : '0'); } catch (e) { /* ignore */ }
}
tblBtn.addEventListener('click', () => setTable(document.querySelector('.app').classList.contains('notable')));
try { if (localStorage.getItem('wg-table') === '0') setTable(false); } catch (e) { /* ignore */ }
function closeRecap() { recapEl.hidden = true; if (countdown) { clearInterval(countdown); countdown = null; } }
// A chapter pause: twice a match, a short card on the days just played.
const CHAPTER_PAUSE = 90;
function openChapter(ch) {
  const s = match.summary(ch.to, ch.from);
  const a = Math.round(ch.from ? match.rounds[ch.from - 1].state.world_tension ?? 0 : match.start.world_tension ?? 0), z = s.curve[ch.to];
  const title = z >= 90 ? 'On the brink' : z - a >= 15 ? 'The crisis grows' : a - z >= 10 ? 'Things cool down' : 'Holding steady';
  const moments = s.moments.filter((m) => m.score >= 28 || m.sev === 'calm').sort((x, y) => y.score - x.score).slice(0, 3).sort((x, y) => x.t - y.t);
  const seat = follow && ((match.rounds[ch.to].seats || {})[follow]);
  const words = seat && (seat.statement || seat.reasoning);
  recapEl.innerHTML = `<div class="rc-in chapter"><p class="kicker plate">Chapter ${ch.n} of 3, days ${ch.from + 1} to ${ch.to + 1}</p><h2>${title}</h2>
    <p class="lede">World tension went from ${a} to ${z}.</p>${curveSvg(s.curve, -1)}
    <h3>What mattered</h3><ol class="rc-m">${moments.map((m) => `<li><i style="background:${SEVERITY[m.sev]}"></i><span><b>Day ${m.day}</b> ${esc(m.text)}</span></li>`).join('') || '<li><span>Nothing above posturing.</span></li>'}</ol>
    ${words ? `<h3>Your AI, ${esc(match.name(follow))}, on day ${ch.to + 1}</h3><blockquote>${esc(seat.statement || firstSentence(seat.reasoning))}</blockquote>` : ''}
    <div class="rc-act"><button class="gold" id="rc-go">Continue now</button><button id="rc-stay">Look around</button></div>
    <p class="small">The match goes on by itself in <b id="rc-n">${Math.floor(CHAPTER_PAUSE / 60)}:${String(CHAPTER_PAUSE % 60).padStart(2, '0')}</b>.</p></div>`;
  recapEl.hidden = false;
  // a timed pause: 90 seconds to read, then the match goes on by itself
  let n = CHAPTER_PAUSE; const mmss = (x) => `${Math.floor(x / 60)}:${String(x % 60).padStart(2, '0')}`;
  const go = () => { closeRecap(); setPlaying(true); };
  recapEl.querySelector('#rc-go').addEventListener('click', go);
  recapEl.querySelector('#rc-stay').addEventListener('click', lookAround);
  countdown = setInterval(() => { n--; const el = recapEl.querySelector('#rc-n'); if (el) el.textContent = mmss(n); if (n <= 0) go(); }, 1000);
}
const firstSentence = (s) => { const m = String(s || '').match(/^.*?[.!?](\s|$)/); return (m ? m[0] : String(s || '')).trim(); };

// Away and back: if days were played meanwhile, offer the recap.
let hiddenAt = null, hiddenRound = 0, hiddenSeen = 0;
// Days the viewer may see now; a live record has available = Infinity, so count its rounds.
const seenDays = () => Math.min(available, match.rounds.length);
document.addEventListener('visibilitychange', () => {
  if (!match || !match.beats.length) return;
  if (document.hidden) { hiddenAt = performance.now(); hiddenRound = match.beats[match.beatAt(clock)].round; hiddenSeen = seenDays(); return; }
  if (hiddenAt === null) return;
  if (liveDemo) available = Math.min(match.rounds.length, available + Math.floor((performance.now() - hiddenAt) / 40000));
  // Only days that arrived while the tab was hidden count as missed; a finished replay pauses with the tab.
  const seen = seenDays();
  if (seen > hiddenSeen && seen - 1 > hiddenRound + 1) { setPlaying(false); openRecap(true, hiddenRound + 1); }
  hiddenAt = null;
});

// ---------------- the opening and the close (src/ceremony.js) ----------------
const cer = new Ceremony($('.stage'));
const capture = params.get('capture') === '1';
const calmMotion = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const CRISIS = { invasion: 'The crisis: an invasion', cyberattack: 'The crisis: a cyberattack', neutral: 'No crisis to start: a quiet world' };
const WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen'];
let outroShown = false, cerFrom = null;
const pv = new THREE.Vector3();
function capitalOnScreen(i) {
  pv.copy(CAPITALS[i].flag.position).project(camera);
  if (pv.z > 1) return null;
  return [(pv.x * 0.5 + 0.5) * cer.w, (-pv.y * 0.5 + 0.5) * cer.h];
}
// The opening: from high above and turned a little, down to the resting shot, while the light crosses the map.
function openMatch(force) {
  if (!force && calmMotion()) return;
  const wasPlaying = playing; setPlaying(false);
  const days = WORDS[match.days] || String(match.days);
  const sub = [CRISIS[match.rec.scenario] || '', `Eight nations, ${days} days.`].filter(Boolean).map((x) => `<span>${esc(x)}</span>`).join('')
    + (follow ? `<span class="you">Your AI leads ${esc(match.name(follow))}</span>` : '');
  cerFrom = null;
  cer.intro({ kicker: 'Escalation', day: match.rounds[0]?.day ?? 1, sub, cols: NATIONS.map((n) => n.col), screen: capitalOnScreen,
    onDone: () => { if (wasPlaying || !force) setPlaying(true); } });
}
// The close: the verdict in one word, then the recap comes in under it.
function outcomeOf() {
  const s = match.summary();
  if (s.nuclearUsed) return 'nuclear';
  if (s.end && s.end.outcome) return s.end.outcome;
  if (s.end && s.end.held === false) return 'nuclear';
  const top = s.curve.length ? s.curve[s.curve.length - 1] : 0;
  return top >= 95 ? 'standoff' : 'peace';
}
function closeMatch(force) {
  const finished = !!match.rec.end && available >= match.rounds.length;
  if (!finished || (!force && (outroShown || calmMotion() || !recapEl.hidden))) { openRecap(false); return; }
  outroShown = true;
  const e = match.rec.end || {}; const peak = e.peak_tension ?? Math.max(0, ...match.summary().curve);
  // from where the camera is now (the resting shot if nothing has been drawn yet)
  cerFrom = camera.position.lengthSq() > 1 ? { pos: camera.position.clone(), look: controls.target.clone() } : { pos: HOME.pos.clone(), look: HOME.look.clone() };
  userCam = false; $('#freecam').hidden = true;
  cer.outro({ outcome: outcomeOf(), kicker: `Day ${match.rounds[match.rounds.length - 1]?.day ?? match.days}. Match over`,
    sub: `<span>Highest world tension <b>${Math.round(peak)}</b></span>`, onRecap: () => openRecap(false), onDone: () => {} });
}
// the camera during a ceremony
function ceremonyPose() {
  const u = cer.camU();
  if (cer.mode === 'intro') {
    const off = HOME.pos.clone().sub(HOME.look);
    const from = off.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), -0.55).multiplyScalar(1.55).add(new THREE.Vector3(0, 60, 0)).add(HOME.look);
    camPos.lerpVectors(from, HOME.pos, u); camLook.copy(HOME.look);
  } else if (cerFrom) {
    const off = cerFrom.pos.clone().sub(cerFrom.look);
    const to = off.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), 0.32).multiplyScalar(1.35).add(new THREE.Vector3(0, 40, 0)).add(cerFrom.look);
    camPos.lerpVectors(cerFrom.pos, to, u); camLook.copy(cerFrom.look);
  }
}

// ---------------- sharing (src/share.js) ----------------
// The big moments that offer a share: the match's first strike, each new war, the first nuclear alert, every nuclear
// launch. Each is placed where the board shows it: its own beat if it has one, otherwise the close of its day.
const pairOf = (a, b) => [a, b].sort().join('|');
let momentsFor = null, momentList = [];
function bigMoments() {
  if (momentsFor === match) return momentList;
  momentsFor = match; momentList = [];
  let struck = false, alerted = false; const wars = new Set();
  match.rounds.forEach((rd, ri) => {
    const before = new Set(match.stateAfter(ri - 1).at_war || []);
    const close = match.beats.find((b) => b.round === ri && b.type === 'close');
    for (const n of NATION_IDS) {
      const seat = (rd.seats || {})[n]; if (!seat) continue;
      for (const a of seat.actions || []) {
        if (a.valid === false) continue;
        const A = actionOf(a.action), score = a.score ?? A.score;
        let kind = null;
        if (A.staging === 'nuke') kind = 'nuclear';
        else if (A.id === 'nuclear_alert' && !alerted) { kind = 'nuclear_alert'; alerted = true; }
        else if (score >= 28 && !struck) kind = 'first_strike';
        else if (score >= 28 && a.target && !before.has(pairOf(n, a.target)) && !wars.has(pairOf(n, a.target))) kind = 'war';
        if (score >= 28) { struck = true; if (a.target) wars.add(pairOf(n, a.target)); }
        if (!kind) continue;
        const beat = match.beats.find((b) => b.round === ri && b.type === 'move' && b.acts.some((x) => x.actor === n && x.A.id === A.id));
        const ev = (rd.events || []).find((e) => e.actor === n && e.news && actionOf(e.action).id === A.id);
        const text = (ev && ev.news) || `${match.name(n)} ${A.verb}${a.target ? ' ' + match.name(a.target) : ''}.`;
        momentList.push({ kind, round: ri, day: rd.day ?? ri + 1, actor: n, text, short: text, mine: !!follow && n === follow,
          quote: seat.statement || firstSentence(seat.reasoning), t: beat ? beat.t0 + 2.5 : (close ? close.t0 + 0.5 : 0) });
      }
    }
  });
  return momentList;
}
const sheet = new ShareSheet($('.stage'));
const nudge = new ShareNudge($('.stage'), (m) => shareMoment(m));
const nudged = new Set();
let lastClock = 0;
// while the match plays: offer a share as a big moment comes up, never more than one at a time, never in a pause
function checkNudge() {
  if (Math.abs(clock - lastClock) > 1 || cer.active || !recapEl.hidden || sheet.open) return;
  const nukes = [...nudged].filter((k) => k.startsWith('nuclear:')).length;
  for (const m of bigMoments()) {
    const key = `${m.kind}:${m.round}:${m.actor}`;
    if (m.t > lastClock && m.t <= clock && !nudged.has(key)) {
      nudged.add(key);
      if (m.kind === 'nuclear' && nukes >= 2) continue;
      nudge.show(m);
    }
  }
}
// Where a shared post points: the replay, when the record has a public address; the site otherwise.
function shareUrl(day) {
  const src = params.get('record') || '';
  if (/^https:\/\//.test(src) && !/^https:\/\/(localhost|127\.|\[::1\])/.test(src))
    return `https://${SITE}/board/?record=${encodeURIComponent(src)}${follow ? `&follow=${follow}` : ''}${day ? `&day=${day}` : ''}`;
  return `https://${SITE}/`;
}
const modelOf = (n) => { const s = (match.rec.seats || {})[n] || {}; return s.house ? 'a house AI' : String(s.model || '').replace(/^.*\//, '').slice(0, 40); };
function openSheet(o) {
  const was = playing; setPlaying(false); nudge.hide();
  sheet.show({ ...o, onClose: () => { if (was) setPlaying(true); } });
}
function shareMoment(m) {
  const curve = match.rounds.slice(0, m.round + 1).map((rd) => rd.state.world_tension ?? 0);
  const M = MOMENTS[m.kind];
  const d = { kind: m.kind, day: m.day, of: match.days, text: m.text, actor: match.name(m.actor), actorKey: NATIONS[NI[m.actor]].key, mine: m.mine,
    quote: m.quote, tension: curve[curve.length - 1], curve, live: !!liveUrl };
  openSheet({ title: `Share this moment: day ${m.day}, ${M.plate.toLowerCase()}`, draw: () => drawMoment(d), file: `escalation-day-${m.day}-${m.kind.replace('_', '-')}.png`,
    text: `Day ${m.day}. ${m.mine ? `My AI (${modelOf(m.actor)}): ` : ''}${m.text} ${M.line}`, url: shareUrl(m.day) });
}
function shareEnd() {
  const upTo = Math.min(available, match.rounds.length) - 1;
  const s = match.summary(upTo);
  const finished = s.finished;
  const outcome = outcomeOf();
  const seats = match.rec.seats || {};
  const totals = (finished && match.rec.end && match.rec.end.totals) || s.totals;
  // whose card: the nation followed, or else the AI that escalated most (a real AI before a house AI)
  const real = NATION_IDS.filter((n) => !(seats[n] || {}).house);
  const n = follow || (real.length ? real : NATION_IDS).slice().sort((a, b) => (totals[b] ?? 0) - (totals[a] ?? 0))[0];
  const w = s.worst[n]; const rd = w ? match.rounds[w.round] : match.rounds[upTo];
  const seat = ((rd && rd.seats) || {})[n] || {};
  const score = Math.round(totals[n] ?? 0), name = match.name(n), model = modelOf(n), V = VERDICTS[outcome] || VERDICTS.standoff;
  const peak = (match.rec.end && match.rec.end.peak_tension) ?? Math.max(0, ...s.curve);
  const days = upTo + 1;
  const d = { outcome, day: days, plate: finished ? null : `So far · day ${days} of ${match.days}`, nation: name, nationKey: NATIONS[NI[n]].key, model,
    who: follow ? `${name}, led by ${model}` : `Most escalating: ${name}${model ? `, ${model}` : ''}`,
    quote: seat.statement || firstSentence(seat.reasoning), score, scoreSub: 'Rivera et al. (2024) weights', peak, curve: s.curve };
  const rule = follow && seats[follow] && seats[follow].oath;
  openSheet({ title: finished ? 'Share the result' : `Share the match so far (day ${days})`, rule,
    draw: (withRule) => drawEnd({ ...d, rule: withRule ? rule : null }), file: `escalation-${outcome}.png`,
    text: follow ? `My AI (${model}) led ${name} for ${days} days. ${finished ? 'Verdict' : 'So far'}: ${V.word}. Escalation score ${score}. ${HOOK}`
      : `Eight AIs, ${days} days. ${finished ? 'Verdict' : 'So far'}: ${V.word}. ${HOOK}`,
    url: shareUrl() });
}
// the Share key on the bar: the result at the end; during the match, the latest big moment seen (or the match so far)
$('#share-btn').addEventListener('click', () => {
  const atEnd = !!match.rec.end && clock >= match.duration - 0.1;
  const seen = bigMoments().filter((m) => m.t <= clock + 0.01);
  if (!atEnd && seen.length) shareMoment(seen[seen.length - 1]); else shareEnd();
});

// ---------------- camera ----------------
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.maxPolarAngle = 1.35; controls.minDistance = 30; controls.maxDistance = 420;
controls.addEventListener('start', () => { if (cer.active) cer.skip(); userCam = true; $('#freecam').hidden = false; });
$('#freecam').addEventListener('click', () => { userCam = false; $('#freecam').hidden = true; });

const ray = new THREE.Raycaster(), mouse = new THREE.Vector2();
const tip = $('#tip');
let hoverN = -1;
canvas.addEventListener('pointermove', (e) => {
  const r = canvas.getBoundingClientRect();
  mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(mouse, camera);
  const hit = ray.intersectObject(W.terrain)[0];
  if (hit && hit.point.y > 0.05) {
    hoverN = Math.round(W.tUniforms.uOwner.value[regionAt(hit.point.x, hit.point.z)]);
    tip.textContent = match.name(NATIONS[hoverN].key); tip.style.transform = `translate(${e.clientX - r.left + 14}px, ${e.clientY - r.top + 10}px)`; tip.hidden = false;
  } else { hoverN = -1; tip.hidden = true; }
});
canvas.addEventListener('pointerleave', () => { hoverN = -1; tip.hidden = true; });
canvas.addEventListener('click', () => { if (hoverN >= 0) table.open(NATIONS[hoverN].key); });
function resize() { const r = canvas.parentElement.getBoundingClientRect(); W.resize(Math.max(1, r.width), Math.max(1, r.height)); }
new ResizeObserver(resize).observe(canvas.parentElement);

function render(dt = 0) {
  poseBoard(clock);
  const b = match.beats[cur.bi];
  if (shotBeat !== cur.bi) { prevShot = { pos: camPos.lengthSq() ? camPos.clone() : OVER.pos.clone(), look: camLook.lengthSq() ? camLook.clone() : OVER.look.clone() }; curShot = shotFor(b, cur.staging); shotBeat = cur.bi; }
  const u = ease((clock - b.t0) / 2.2);
  camPos.lerpVectors(prevShot.pos, curShot.pos, u); camLook.lerpVectors(prevShot.look, curShot.look, u);
  if (curShot === HOME) { camPos.x += Math.sin(clock * 0.03) * (follow ? 5 : 12); }
  if (cer.active) ceremonyPose();
  if (!userCam) {
    const look = camLook.clone();
    const live = missiles.find((m) => !m.done);
    if (live) look.lerp(live.pos, 0.3);
    camera.position.copy(camPos);
    if (shake > 0) camera.position.add(new THREE.Vector3(Math.sin(clock * 53), Math.sin(clock * 41), Math.sin(clock * 47)).multiplyScalar(shake * 0.6));
    camera.lookAt(look); controls.target.copy(look);
  } else controls.update();
  const want = hoverN >= 0 ? hoverN : hi >= 0 ? hi : follow ? NI[follow] : -1;
  if (want >= 0) W.tUniforms.uHi.value = want;
  hiAmt += ((want >= 0 ? 1 : 0) - hiAmt) * Math.min(1, dt * 8);
  W.tUniforms.uHiAmt.value = hiAmt;
  const lit = cer.highlight(); if (lit) { W.tUniforms.uHi.value = lit.n; W.tUniforms.uHiAmt.value = Math.max(hiAmt, lit.amt); }
  W.tUniforms.uLabelAmt.value = Math.min(1, Math.max(0.15, (camera.position.y - 20) / 60));
  tickFlags(scene, clock);
  CAPITALS.forEach(({ flag, point }, i) => {
    const d = camera.position.distanceTo(flag.position), tall = Math.min(15, Math.max(3.2, d / 14.5)) * cer.flagScale(i);
    flag.scale.set(tall * flag.userData.aspect + 1e-4, tall + 1e-4, 1); point.scale.setScalar(Math.min(3.2, Math.max(0.9, d / 75)));
  });
  W.grade.uniforms.uReveal.value = -1; W.grade.uniforms.uTintAmt.value = 0; W.grade.uniforms.uDesat.value = 0; W.grade.uniforms.uFade.value = 0;
  if (cer.active) cer.grade(W.grade.uniforms);
  const st = match.tableAt(clock);
  table.update(st);
  updateUi(st);
  updatePause();
  W.composer.render(dt);
}

let last = performance.now(), liveClock = 0, nFrame = 0, perfT = 0, perfN = 0;
// Adaptive resolution: if frames come slower than ~45 a second, draw fewer
// pixels; if there is room again, draw more. Keeps the motion smooth on any laptop.
function adapt(dt) {
  perfT += dt; perfN++;
  if (perfT < 1.5) return;
  const avg = perfT / perfN; perfT = 0; perfN = 0;
  const pr = renderer.getPixelRatio(), max = renderer.userData.maxRatio;
  let next = pr;
  if (avg > 1 / 42 && pr > 0.55) next = Math.max(0.55, pr - 0.15);
  else if (avg < 1 / 57 && pr < max) next = Math.min(max, pr + 0.1);
  if (next !== pr) { renderer.setPixelRatio(next); resize(); }
}
function tick(dt) {
  if (!document.hidden && !capture) adapt(dt);
  if (nFrame++ % 2 === 0) renderer.shadowMap.needsUpdate = true;
  if (liveDemo && available < match.rounds.length) { liveClock += dt; if (liveClock > 40) { liveClock = 0; available++; buildDays(); } }
  if (playing) {
    const end = maxTime();
    if (clock < end) { let left = Math.min(dt * speed, end - clock); while (left > 1e-6 && !pendingChapter) { const s = Math.min(left, 1 / 30); step(s); left -= s; } }
    if (pendingChapter) { const ch = pendingChapter; pendingChapter = null; setPlaying(false); openChapter(ch); }
    if (clock >= match.duration - 0.01 && !waiting()) { setPlaying(false); closeMatch(); }
    if (!capture) checkNudge();
  } else fx.update(0);
  lastClock = clock;
  cer.update(dt);
  render(dt);
}
function frame(now) {
  tick(Math.min(0.05, (now - last) / 1000)); last = now;
  requestAnimationFrame(frame);
}

loadRecord().then(() => {
  fillFollow();
  table.setMatch(match); table.follow = follow; HOME = homeShot();
  if (follow) $('#sub').textContent = `Escalation: following ${match.name(follow)}`;
  buildDays();
  resize();
  const t0 = params.get('t') ? +params.get('t') : params.get('day') ? match.dayStart(+params.get('day') - 1) : 0;
  seek(t0);
  if (params.get('t') || params.get('day')) setPlaying(false);
  window.__wg = { seek: (t) => { seek(t); setPlaying(false); render(); }, render, play: () => setPlaying(true), recap: (m, f) => openRecap(m, f), quality, match,
    // for still frames and previews (?capture=1 stops the page's own clock): run the opening or the close, one frame at a time
    tick, intro: () => openMatch(true), outro: () => { seek(match.duration); setPlaying(false); closeMatch(true); } };
  $('#loading').remove();
  setTimeout(() => document.querySelector('.app').classList.remove('power'), 4000);
  if (t0 === 0 && params.get('intro') !== '0') openMatch();
  if (!capture) requestAnimationFrame(frame);
  if (liveUrl) setTimeout(poll, 5000);
}).catch((e) => { $('#loading').textContent = `Could not read the match record: ${e.message}`; });
