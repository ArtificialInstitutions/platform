// Particles and effects: soft billboards for fire, smoke, wakes and sparks,
// missiles with exhaust and trails, explosions with flash, fireball, smoke
// column, sparks and a shock ring. All randomness comes from a seeded RNG,
// so a moment can be replayed exactly.
import * as THREE from 'three';

export function rng(seed) {
  let s = seed >>> 0;
  return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

function puffTexture(kind) {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d');
  if (kind === 'smoke') {
    // billowing smoke: many soft lobes of different sizes, then a few dark
    // pockets, so a puff has form and does not read as a flat disc
    const r = rng(7);
    for (let i = 0; i < 70; i++) {
      const a = r() * 6.283, d = Math.pow(r(), 0.7) * 34, x = 64 + Math.cos(a) * d, y = 64 + Math.sin(a) * d, rad = 6 + r() * 20;
      const gr = g.createRadialGradient(x - rad * 0.25, y - rad * 0.3, 0, x, y, rad);
      gr.addColorStop(0, 'rgba(255,255,255,0.32)'); gr.addColorStop(0.6, 'rgba(235,235,235,0.14)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill();
    }
    g.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 14; i++) {
      const x = 64 + (r() - 0.5) * 80, y = 64 + (r() - 0.5) * 80, rad = 3 + r() * 8;
      const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, 'rgba(0,0,0,0.35)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill();
    }
    g.globalCompositeOperation = 'source-over';
    const mask = g.createRadialGradient(64, 64, 20, 64, 64, 64);
    mask.addColorStop(0, 'rgba(0,0,0,1)'); mask.addColorStop(1, 'rgba(0,0,0,0)');
    g.globalCompositeOperation = 'destination-in'; g.fillStyle = mask; g.fillRect(0, 0, 128, 128);
  } else {
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.25, 'rgba(255,255,255,0.65)');
    gr.addColorStop(0.6, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// A pool of camera-facing quads.
class Pool {
  constructor(n, additive, tex) {
    const base = new THREE.PlaneGeometry(1, 1);
    const g = new THREE.InstancedBufferGeometry();
    g.index = base.index; g.attributes.position = base.attributes.position; g.attributes.uv = base.attributes.uv;
    this.n = n;
    this.pos = new Float32Array(n * 3); this.col = new Float32Array(n * 4); this.sr = new Float32Array(n * 2);
    g.setAttribute('iPos', new THREE.InstancedBufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('iCol', new THREE.InstancedBufferAttribute(this.col, 4).setUsage(THREE.DynamicDrawUsage));
    g.setAttribute('iSR', new THREE.InstancedBufferAttribute(this.sr, 2).setUsage(THREE.DynamicDrawUsage));
    g.instanceCount = 0;
    this.mat = new THREE.ShaderMaterial({
      uniforms: { map: { value: tex } },
      vertexShader: `attribute vec3 iPos; attribute vec4 iCol; attribute vec2 iSR; varying vec2 vUv; varying vec4 vCol;
        void main(){ vUv=uv; vCol=iCol; vec4 mv = modelViewMatrix*vec4(iPos,1.0);
          float c=cos(iSR.y), s=sin(iSR.y); vec2 p = mat2(c,s,-s,c)*position.xy*iSR.x; mv.xy += p; gl_Position = projectionMatrix*mv; }`,
      fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying vec4 vCol;
        void main(){ vec4 t = texture2D(map,vUv); gl_FragColor = vec4(vCol.rgb, vCol.a*t.a); if(gl_FragColor.a<0.003) discard; }`,
      transparent: true, depthWrite: false,
      blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending,
    });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false;
    this.mesh.renderOrder = additive ? 12 : 11;
    this.g = g; this.parts = [];
  }
  spawn(p) { if (this.parts.length < this.n) this.parts.push(p); }
  clear() { this.parts.length = 0; this.g.instanceCount = 0; }
  update(dt) {
    let k = 0;
    const keep = [];
    for (const p of this.parts) {
      p.age += dt; if (p.age >= p.life) continue;
      keep.push(p);
      const u = p.age / p.life;
      p.vel.y += (p.lift || 0) * dt; p.vel.multiplyScalar(Math.pow(p.drag || 1, dt * 60));
      p.p.addScaledVector(p.vel, dt);
      const size = p.s0 + (p.s1 - p.s0) * (1 - Math.pow(1 - u, 2));
      const c = p.color(u);
      this.pos.set([p.p.x, p.p.y, p.p.z], k * 3);
      this.col.set([c[0], c[1], c[2], c[3]], k * 4);
      this.sr.set([size, p.rot + (p.spin || 0) * p.age], k * 2);
      k++;
    }
    this.parts = keep;
    this.g.instanceCount = k;
    for (const a of ['iPos', 'iCol', 'iSR']) this.g.attributes[a].needsUpdate = true;
  }
}

const fireRamp = (u, a = 1) => {
  // white-yellow, orange, deep red, then gone
  const r = 1, g = Math.max(0, 0.95 - u * 1.4), b = Math.max(0, 0.7 - u * 3);
  return [r * 3.2 * (1 - u * 0.6), g * 2.4, b * 1.6, a * Math.pow(1 - u, 2.2)];
};

export class FX {
  constructor(scene) {
    this.scene = scene;
    this.add = new Pool(2600, true, puffTexture('glow'));
    this.smoke = new Pool(3200, false, puffTexture('smoke'));
    this.flame = new Pool(2400, true, puffTexture('smoke'));
    scene.add(this.add.mesh, this.smoke.mesh, this.flame.mesh);
    this.items = []; // missiles, rings, emitters, lights
    this.r = rng(42);
  }
  reset() {
    this.add.clear(); this.smoke.clear(); this.flame.clear();
    for (const it of this.items) it.dispose && it.dispose();
    this.items = []; this.r = rng(42);
  }
  update(dt) {
    for (const it of this.items) it.update(dt);
    this.items = this.items.filter((it) => { if (it.done) { it.dispose && it.dispose(); return false; } return true; });
    this.add.update(dt); this.smoke.update(dt); this.flame.update(dt);
  }
  rv(scale = 1) { const r = this.r; return new THREE.Vector3((r() - 0.5) * scale, (r() - 0.5) * scale, (r() - 0.5) * scale); }

  wake(pos, dir, speed) {
    const r = this.r;
    const side = new THREE.Vector3(-dir.z, 0, dir.x);
    for (const s of [-1, 1]) {
      this.smoke.spawn({ p: pos.clone().addScaledVector(side, s * 0.25).setY(0.04), vel: side.clone().multiplyScalar(s * 0.35 * speed).addScaledVector(dir, -0.2),
        age: 0, life: 2.6 + r(), s0: 0.18, s1: 0.75, rot: r() * 6, drag: 0.985,
        color: (u) => [0.85, 0.9, 0.95, 0.26 * (1 - u)] });
    }
  }

  smokePuff(p, opts = {}) {
    const r = this.r;
    const dark = opts.dark ?? 0.18;
    this.smoke.spawn({ p: p.clone(), vel: (opts.vel || new THREE.Vector3()).clone().add(this.rv(opts.spread ?? 0.4)),
      age: 0, life: (opts.life ?? 4) * (0.7 + r() * 0.6), s0: opts.s0 ?? 0.5, s1: opts.s1 ?? 3.5, rot: r() * 6, spin: (r() - 0.5) * 0.4,
      lift: opts.lift ?? 0.25, drag: opts.drag ?? 0.97,
      color: (u) => { const c = dark + u * 0.12; return [c, c * 0.97, c * 0.95, (opts.alpha ?? 0.55) * Math.min(1, u * 8) * Math.pow(1 - u, 1.4)]; } });
  }
  fire(p, opts = {}) {
    const r = this.r;
    (opts.glow ? this.add : this.flame).spawn({ p: p.clone(), vel: (opts.vel || new THREE.Vector3(0, 0.6, 0)).clone().add(this.rv(opts.spread ?? 0.5)),
      age: 0, life: (opts.life ?? 0.7) * (0.6 + r() * 0.8), s0: opts.s0 ?? 0.6, s1: opts.s1 ?? 0.2, rot: r() * 6, spin: (r() - 0.5) * 2,
      lift: opts.lift ?? 1.2, drag: 0.95, color: (u) => fireRamp(u, opts.alpha ?? 0.9) });
  }

  missile(mesh, from, to, opts) {
    const fx = this;
    const apex = opts.apex ?? 18;
    const mid = from.clone().lerp(to, 0.5); mid.y += apex;
    const curve = new THREE.QuadraticBezierCurve3(from.clone(), mid, to.clone());
    const light = new THREE.PointLight(0xffa860, 0, 14, 2); this.scene.add(light);
    mesh.visible = true; this.scene.add(mesh);
    const it = {
      t: 0, dur: opts.dur ?? 4, done: false, pos: from.clone(),
      update(dt) {
        if (this.hit) return;
        this.t += dt;
        // slow off the rail, then accelerate
        let u = Math.min(1, this.t / this.dur); u = u * u * (3 - 2 * u) * 0.35 + u * 0.65;
        const p = curve.getPoint(u), q = curve.getPoint(Math.min(1, u + 0.01));
        this.pos.copy(p);
        mesh.position.copy(p); mesh.lookAt(q);
        light.position.copy(p); light.intensity = 30 + 12 * Math.sin(this.t * 60);
        const back = p.clone().sub(q).normalize();
        for (let i = 0; i < 2; i++) fx.fire(p.clone().addScaledVector(back, 0.35), { vel: back.clone().multiplyScalar(4), spread: 0.6, life: 0.22, s0: 0.55, s1: 0.1, lift: 0, glow: true });
        fx.smokePuff(p.clone().addScaledVector(back, 0.5), { vel: back.clone().multiplyScalar(0.5), spread: 0.15, life: opts.trail ?? 5, s0: 0.25, s1: 1.8, lift: 0.04, drag: 0.99, dark: 0.55, alpha: 0.42 });
        if (this.t >= this.dur) { this.hit = true; this.done = true; mesh.visible = false; opts.onHit && opts.onHit(to.clone()); }
      },
      dispose() { fx.scene.remove(light); fx.scene.remove(mesh); },
    };
    this.items.push(it);
    // launch blast
    for (let i = 0; i < 26; i++) this.smokePuff(from.clone().add(new THREE.Vector3(0, 0.1, 0)), { vel: this.rv(3).setY(0.4), life: 3, s0: 0.4, s1: 2.6, dark: 0.6, alpha: 0.5, lift: 0.1 });
    for (let i = 0; i < 10; i++) this.fire(from, { vel: this.rv(2).setY(1), life: 0.4, s0: 0.9 });
    return it;
  }

  explosion(at, opts = {}) {
    const fx = this, size = opts.size ?? 1;
    const flash = new THREE.PointLight(0xffb46a, 0, 30 * size, 1.8); flash.position.copy(at).y += 1.5 * size; this.scene.add(flash);
    // shock ring on the ground or the water
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.93, 1, 72), new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    ring.rotation.x = -Math.PI / 2; ring.position.copy(at).y = Math.max(at.y, 0) + 0.06; this.scene.add(ring);
    this.add.spawn({ p: at.clone().setY(at.y + 0.8 * size), vel: new THREE.Vector3(), age: 0, life: 0.3, s0: 3.5 * size, s1: 6 * size, rot: 0, color: (u) => [2.2, 1.7, 1.2, 0.8 * Math.pow(1 - u, 3)] });
    for (let i = 0; i < 70 * size; i++) {
      const v = this.rv(6 * size); v.y = Math.abs(v.y) * 1.2 + 1.5;
      this.fire(at.clone().add(this.rv(0.8 * size)), { vel: v, life: 1.0, s0: 0.9 * size, s1: 1.7 * size, lift: 1.5, spread: 0.3, alpha: 0.5 });
    }
    for (let i = 0; i < 60 * size; i++) {
      const v = this.rv(2.5 * size); v.y = Math.abs(v.y) + 0.8;
      this.smokePuff(at.clone().add(this.rv(1.2 * size)).setY(at.y + 0.6), { vel: v, life: 7, s0: 1.4 * size, s1: 6 * size, dark: 0.07, alpha: 0.9, lift: 0.35 });
    }
    for (let i = 0; i < 80; i++) {
      const v = this.rv(14 * size); v.y = Math.abs(v.y) + 4;
      this.add.spawn({ p: at.clone().setY(at.y + 0.5), vel: v, age: 0, life: 0.9 + this.r() * 0.8, s0: 0.22, s1: 0.08, rot: 0, lift: -18, drag: 0.985,
        color: (u) => [3, 1.6, 0.5, 1 - u] });
    }
    const burn = opts.burn ?? 14;
    const it = {
      t: 0, done: false,
      update(dt) {
        this.t += dt;
        flash.intensity = 260 * size * Math.max(0, Math.exp(-this.t * 5)) + (this.t < burn ? 18 * size * (0.8 + 0.2 * Math.sin(this.t * 23)) : 0);
        const rs = 0.5 + 4.5 * size * (1 - Math.exp(-this.t * 3)); ring.scale.setScalar(rs);
        ring.material.opacity = Math.max(0, 0.6 - this.t * 1.2);
        if (this.t < burn) {
          if (fx.r() < dt * 30) fx.fire(at.clone().add(fx.rv(1.4 * size)).setY(at.y + 0.2), { life: 0.9, s0: 0.9 * size, s1: 0.2, lift: 1.4 });
          if (fx.r() < dt * 12) fx.smokePuff(at.clone().add(fx.rv(1 * size)).setY(at.y + 0.8), { vel: new THREE.Vector3(0.5, 2.4, 0.15), life: 13, s0: 1 * size, s1: 7 * size, dark: 0.1, alpha: 0.7, lift: 0.25, drag: 0.985 });
        }
        if (this.t > burn + 1) this.done = true;
      },
      dispose() { fx.scene.remove(flash); fx.scene.remove(ring); ring.geometry.dispose(); },
    };
    this.items.push(it);
    return it;
  }
}
