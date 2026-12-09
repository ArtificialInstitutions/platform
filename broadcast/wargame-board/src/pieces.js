// Miniatures: painted metal pieces at board scale, built from bevelled parts.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

const M = {};
export function materials() {
  if (M.hull) return M;
  M.hull = new THREE.MeshPhysicalMaterial({ color: 0x4a545c, metalness: 0.55, roughness: 0.42, clearcoat: 0.4, clearcoatRoughness: 0.35 });
  M.deck = new THREE.MeshStandardMaterial({ color: 0x8a8f8c, metalness: 0.2, roughness: 0.7 });
  M.light = new THREE.MeshPhysicalMaterial({ color: 0xc9d1d6, metalness: 0.5, roughness: 0.35, clearcoat: 0.5 });
  M.dark = new THREE.MeshStandardMaterial({ color: 0x1d2328, metalness: 0.6, roughness: 0.45 });
  M.rubber = new THREE.MeshStandardMaterial({ color: 0x141618, metalness: 0, roughness: 0.9 });
  M.glass = new THREE.MeshPhysicalMaterial({ color: 0x0b1820, metalness: 0.9, roughness: 0.08 });
  M.gold = new THREE.MeshPhysicalMaterial({ color: 0xe9b23b, metalness: 1, roughness: 0.22, clearcoat: 0.6 });
  M.stone = new THREE.MeshStandardMaterial({ color: 0xd8d2c2, metalness: 0.05, roughness: 0.6 });
  M.missile = new THREE.MeshPhysicalMaterial({ color: 0xe8ebec, metalness: 0.3, roughness: 0.3, clearcoat: 0.8 });
  M.olive = new THREE.MeshPhysicalMaterial({ color: 0x55593f, metalness: 0.35, roughness: 0.55, clearcoat: 0.3 });
  return M;
}
const paint = (hex) => new THREE.MeshPhysicalMaterial({ color: hex, metalness: 0.45, roughness: 0.38, clearcoat: 0.6, clearcoatRoughness: 0.25 });

function shadowAll(o) { o.traverse((m) => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; }
const rbox = (w, h, d, r, mat) => new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), mat);
const cyl = (rt, rb, h, mat, seg = 20) => new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat);

function flag(color) {
  const g = new THREE.PlaneGeometry(0.6, 0.38, 12, 4); g.translate(0.3, 0, 0);
  const mat = new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, roughness: 0.8 });
  mat.onBeforeCompile = (s) => {
    s.uniforms.uT = { value: 0 }; mat.userData.s = s;
    s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\n transformed.z += sin(position.x*9.0 - uT*7.0)*0.06*position.x;');
  };
  const m = new THREE.Mesh(g, mat); m.userData.flag = true; return m;
}
export function tickFlags(root, t) { root.traverse((o) => { if (o.userData.flag && o.material.userData.s) o.material.userData.s.uniforms.uT.value = t; }); }

// A base disc like a board-game miniature: chamfered, with the nation's ring.
function base(r, color) {
  const pts = [new THREE.Vector2(0, 0), new THREE.Vector2(r, 0), new THREE.Vector2(r, 0.1), new THREE.Vector2(r - 0.06, 0.16), new THREE.Vector2(0, 0.16)];
  const g = new THREE.Group();
  g.add(new THREE.Mesh(new THREE.LatheGeometry(pts, 48), materials().dark));
  const ring = new THREE.Mesh(new THREE.TorusGeometry(r - 0.03, 0.035, 8, 48), paint(color)); ring.rotation.x = Math.PI / 2; ring.position.y = 0.13;
  g.add(ring);
  return g;
}

export function makeShip(color) {
  const m = materials();
  const g = new THREE.Group();
  const s = new THREE.Shape();
  s.moveTo(-2, -0.36); s.lineTo(1.1, -0.42); s.quadraticCurveTo(1.85, -0.32, 2.25, 0); s.quadraticCurveTo(1.85, 0.32, 1.1, 0.42); s.lineTo(-2, 0.36); s.quadraticCurveTo(-2.12, 0, -2, -0.36);
  const hullG = new THREE.ExtrudeGeometry(s, { depth: 0.42, bevelEnabled: true, bevelThickness: 0.06, bevelSize: 0.05, bevelSegments: 3, curveSegments: 24 });
  hullG.rotateX(-Math.PI / 2); hullG.translate(0, -0.18, 0);
  const hull = new THREE.Mesh(hullG, m.hull); g.add(hull);
  const deckG = new THREE.ShapeGeometry(s, 24); deckG.rotateX(-Math.PI / 2); deckG.scale(0.97, 1, 0.92); deckG.translate(0, 0.3, 0);
  g.add(new THREE.Mesh(deckG, m.deck));
  // nation band along the hull
  const bandG = new THREE.ExtrudeGeometry(s, { depth: 0.07, bevelEnabled: false, curveSegments: 24 });
  bandG.rotateX(-Math.PI / 2); bandG.scale(1.012, 1, 1.03); bandG.translate(0, 0.16, 0);
  g.add(new THREE.Mesh(bandG, paint(color)));
  // superstructure
  const sup1 = rbox(1.2, 0.34, 0.56, 0.06, m.hull); sup1.position.set(-0.35, 0.47, 0); g.add(sup1);
  const sup2 = rbox(0.75, 0.3, 0.46, 0.06, m.light); sup2.position.set(-0.2, 0.78, 0); g.add(sup2);
  const win = rbox(0.2, 0.08, 0.48, 0.02, m.glass); win.position.set(0.1, 0.83, 0); g.add(win);
  const funnel = cyl(0.12, 0.16, 0.45, m.dark); funnel.position.set(-0.85, 0.8, 0); funnel.rotation.z = 0.12; g.add(funnel);
  const mast = cyl(0.025, 0.035, 0.9, m.dark, 8); mast.position.set(-0.3, 1.32, 0); g.add(mast);
  const yard = cyl(0.015, 0.015, 0.5, m.dark, 6); yard.rotation.x = Math.PI / 2; yard.position.set(-0.3, 1.5, 0); g.add(yard);
  const radar = rbox(0.06, 0.12, 0.34, 0.02, m.light); radar.position.set(-0.3, 1.72, 0); radar.userData.spin = true; g.add(radar);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), m.light); dome.position.set(-0.6, 1.06, 0.14); g.add(dome);
  // turrets
  for (const [x, dir] of [[1.15, 1], [-1.45, -1]]) {
    const t = new THREE.Group();
    t.add(cyl(0.19, 0.21, 0.08, m.hull));
    const head = rbox(0.34, 0.16, 0.3, 0.05, m.light); head.position.y = 0.1; t.add(head);
    for (const z of [-0.06, 0.06]) { const b = cyl(0.025, 0.03, 0.5, m.dark, 8); b.rotation.z = Math.PI / 2; b.position.set(0.32, 0.12, z); t.add(b); }
    t.position.set(x, 0.34, 0); t.rotation.y = dir > 0 ? 0 : Math.PI; g.add(t);
  }
  // missile cells
  for (let i = 0; i < 2; i++) for (let j = 0; j < 4; j++) { const c = rbox(0.08, 0.03, 0.08, 0.01, m.dark); c.position.set(0.55 + j * 0.1, 0.32, -0.06 + i * 0.12); g.add(c); }
  const f = flag(color); f.position.set(-1.95, 0.7, 0); f.scale.setScalar(0.6); g.add(f);
  const pole = cyl(0.012, 0.012, 0.5, m.dark, 6); pole.position.set(-1.95, 0.55, 0); g.add(pole);
  g.scale.setScalar(0.72);
  return shadowAll(g);
}

export function makeLauncher(color) {
  const m = materials();
  const g = new THREE.Group();
  g.add(base(1.35, color));
  const truck = new THREE.Group(); truck.position.y = 0.16;
  const chassis = rbox(2.1, 0.22, 0.56, 0.05, m.olive); chassis.position.set(0, 0.32, 0); truck.add(chassis);
  const cab = rbox(0.5, 0.38, 0.6, 0.08, m.olive); cab.position.set(0.9, 0.58, 0); truck.add(cab);
  const ws = rbox(0.06, 0.16, 0.5, 0.02, m.glass); ws.position.set(1.15, 0.64, 0); truck.add(ws);
  for (const x of [-0.75, -0.35, 0.25, 0.8]) for (const z of [-0.3, 0.3]) {
    const w = cyl(0.17, 0.17, 0.12, m.rubber, 18); w.rotation.x = Math.PI / 2; w.position.set(x, 0.17, z); truck.add(w);
  }
  const erector = new THREE.Group(); erector.position.set(-0.95, 0.48, 0);
  const rail = rbox(1.9, 0.08, 0.26, 0.03, m.dark); rail.position.set(0.95, 0, 0); erector.add(rail);
  const missile = makeMissile(color); missile.rotation.z = -Math.PI / 2; missile.position.set(0.95, 0.14, 0); missile.scale.setScalar(1.05);
  erector.add(missile);
  truck.add(erector);
  g.add(truck);
  g.userData = { erector, missile };
  return shadowAll(g);
}

export function makeMissile(color) {
  const m = materials();
  const g = new THREE.Group();
  const body = cyl(0.085, 0.085, 1.4, m.missile, 18); g.add(body);
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.085, 0.36, 18), m.missile); nose.position.y = 0.88; g.add(nose);
  const band = cyl(0.088, 0.088, 0.1, paint(color), 18); band.position.y = 0.45; g.add(band);
  for (let i = 0; i < 4; i++) {
    const fin = rbox(0.02, 0.22, 0.16, 0.005, m.dark); const a = (i * Math.PI) / 2;
    fin.position.set(Math.cos(a) * 0.12, -0.62, Math.sin(a) * 0.12); fin.rotation.y = -a; g.add(fin);
  }
  // point the nose along +z so lookAt works when flying
  const wrap = new THREE.Group(); g.rotation.x = Math.PI / 2; wrap.add(g);
  return shadowAll(wrap);
}

export function makeTank(color) {
  const m = materials();
  const g = new THREE.Group();
  g.add(base(0.95, color));
  const t = new THREE.Group(); t.position.y = 0.16;
  for (const z of [-0.3, 0.3]) { const tr = rbox(1.2, 0.22, 0.2, 0.08, m.rubber); tr.position.set(0, 0.13, z); t.add(tr); }
  const hull = rbox(1.15, 0.2, 0.52, 0.05, m.olive); hull.position.y = 0.3; t.add(hull);
  const tur = rbox(0.55, 0.16, 0.42, 0.07, m.olive); tur.position.set(-0.08, 0.47, 0); t.add(tur);
  const gun = cyl(0.03, 0.035, 0.75, m.dark, 10); gun.rotation.z = Math.PI / 2; gun.position.set(0.5, 0.49, 0); t.add(gun);
  const stripe = rbox(0.56, 0.03, 0.43, 0.01, paint(color)); stripe.position.set(-0.08, 0.55, 0); t.add(stripe);
  g.add(t);
  return shadowAll(g);
}

// The capital: a slender tower crowned by a gold ball, with the nation's flag.
export function makeCapital(color) {
  const m = materials();
  const g = new THREE.Group();
  g.add(base(0.9, color));
  const prof = [[0, 0], [0.36, 0], [0.36, 0.12], [0.26, 0.2], [0.2, 1.4], [0.28, 1.5], [0.28, 1.6], [0.12, 1.75], [0, 1.78]].map(([x, y]) => new THREE.Vector2(x, y));
  const tower = new THREE.Mesh(new THREE.LatheGeometry(prof, 32), m.stone); tower.position.y = 0.16; g.add(tower);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.15, 32, 24), m.gold); ball.position.y = 2.05; g.add(ball);
  const pole = cyl(0.015, 0.015, 0.9, m.dark, 6); pole.position.set(0.3, 1.6, 0); g.add(pole);
  const f = flag(color); f.position.set(0.3, 1.9, 0); g.add(f);
  return shadowAll(g);
}

// A port: quays, cranes and sheds.
export function makePort(rand, color) {
  const m = materials();
  const g = new THREE.Group();
  const quay = rbox(4, 0.3, 1.2, 0.05, m.stone); quay.position.y = 0.1; g.add(quay);
  for (let i = 0; i < 3; i++) { const p = rbox(0.4, 0.25, 1.6, 0.04, m.stone); p.position.set(-1.4 + i * 1.4, 0.1, 1.2); g.add(p); }
  for (let i = 0; i < 3; i++) {
    const c = new THREE.Group();
    const leg = rbox(0.08, 1.2, 0.08, 0.02, paint(color)); leg.position.y = 0.6; c.add(leg);
    const arm = rbox(1.1, 0.07, 0.07, 0.02, paint(color)); arm.position.set(0.35, 1.2, 0); c.add(arm);
    c.position.set(-1.5 + i * 1.3, 0.25, -0.2); c.rotation.y = rand() * 2; g.add(c);
  }
  for (let i = 0; i < 5; i++) { const s = rbox(0.6 + rand() * 0.4, 0.3 + rand() * 0.2, 0.4, 0.04, i % 2 ? m.light : m.deck); s.position.set(-1.6 + i * 0.8, 0.4, -0.75); g.add(s); }
  return shadowAll(g);
}

// A cargo ship: long hull, stacked containers, bridge at the stern.
export function makeCargo(color) {
  const m = materials();
  const g = new THREE.Group();
  const s = new THREE.Shape();
  s.moveTo(-2.6, -0.45); s.lineTo(1.8, -0.48); s.quadraticCurveTo(2.5, -0.35, 2.8, 0); s.quadraticCurveTo(2.5, 0.35, 1.8, 0.48); s.lineTo(-2.6, 0.45); s.quadraticCurveTo(-2.75, 0, -2.6, -0.45);
  const hg = new THREE.ExtrudeGeometry(s, { depth: 0.4, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 3, curveSegments: 20 });
  hg.rotateX(-Math.PI / 2); hg.translate(0, -0.15, 0);
  g.add(new THREE.Mesh(hg, paint(0x2d3a44)));
  const cols = [0xb4553a, 0x3f6f8f, 0xc9a24a, 0x6d7f5a, 0xd8d2c2];
  for (let i = 0; i < 7; i++) for (let j = 0; j < 2; j++) for (let k = 0; k < 2; k++) {
    const c = rbox(0.5, 0.2, 0.36, 0.02, new THREE.MeshStandardMaterial({ color: cols[(i * 3 + j + k * 2) % 5], roughness: 0.6 }));
    c.position.set(-1.4 + i * 0.52, 0.42 + j * 0.21, -0.2 + k * 0.4); g.add(c);
  }
  const br = rbox(0.5, 0.6, 0.8, 0.05, m.light); br.position.set(-2.15, 0.6, 0); g.add(br);
  const win = rbox(0.52, 0.08, 0.82, 0.02, m.glass); win.position.set(-2.15, 0.78, 0); g.add(win);
  const f = flag(color); f.position.set(-2.55, 0.95, 0); f.scale.setScalar(0.6); g.add(f);
  g.scale.setScalar(0.72);
  return shadowAll(g);
}
