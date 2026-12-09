// The war-room table: the continent by rule, the sea, the frame, the room,
// the light from above and the post-processing that makes it a miniature.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { SMAAPass } from 'three/examples/jsm/postprocessing/SMAAPass.js';
import { GTAOPass } from 'three/examples/jsm/postprocessing/GTAOPass.js';
import { MAP, NATIONS, heightAt, landField, nationAt, fbm, GLSL_NOISE, blobUniforms } from './map.js';
import { rng } from './fx.js';

export function makeRenderer(canvas, quality) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: true });
  r.setPixelRatio(Math.min(window.devicePixelRatio, quality === 'high' ? 2 : 1.25));
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0;
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
  return r;
}

const TiltShift = {
  uniforms: { tDiffuse: { value: null }, uDir: { value: new THREE.Vector2(1, 0) }, uFocus: { value: 0.5 }, uRange: { value: 0.22 }, uAmount: { value: 2.4 }, uRes: { value: new THREE.Vector2(1, 1) } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uDir; uniform float uFocus, uRange, uAmount; uniform vec2 uRes; varying vec2 vUv;
    void main(){
      float d = max(0.0, abs(vUv.y - uFocus) - uRange) ;
      float r = clamp(d*3.2, 0.0, 1.0) * uAmount;
      vec4 c = vec4(0.0); float w = 0.0;
      for (int i=-6;i<=6;i++){ float f=float(i); float k=exp(-f*f/18.0); c += texture2D(tDiffuse, vUv + uDir*f*r/uRes)*k; w+=k; }
      gl_FragColor = c/w;
    }`,
};

export const SEVERITY = { calm: '#5b8cff', posture: '#f0a43a', violent: '#ff4d5e', nuclear: '#f4f1ea' };

export function buildWorld(renderer, quality) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x07090c);
  scene.fog = new THREE.FogExp2(0x07090c, 0.0035);
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.35;

  const camera = new THREE.PerspectiveCamera(32, 1, 0.5, 1200);

  // ---------------- light ----------------
  const key = new THREE.SpotLight(0xfff0dc, 11000, 0, 0.62, 0.75, 1.6);
  key.position.set(-10, 160, -40); key.target.position.set(10, 0, 4);
  key.castShadow = true; key.shadow.mapSize.set(quality === 'high' ? 4096 : 2048, quality === 'high' ? 4096 : 2048);
  key.shadow.bias = -0.00012; key.shadow.normalBias = 0.03; key.shadow.radius = 4; key.shadow.camera.near = 60; key.shadow.camera.far = 260;
  scene.add(key, key.target);
  const hemi = new THREE.HemisphereLight(0x9fb4c8, 0x1a1410, 0.35); scene.add(hemi);
  const rim = new THREE.DirectionalLight(0x8fb0ff, 0.22); rim.position.set(80, 40, -120); scene.add(rim);
  const warm = new THREE.DirectionalLight(0xffb27a, 0.25); warm.position.set(-140, 30, 60); scene.add(warm);

  // ---------------- terrain ----------------
  const seg = quality === 'high' ? [720, 432] : [480, 288];
  const tg = new THREE.PlaneGeometry(MAP.w, MAP.h, seg[0], seg[1]); tg.rotateX(-Math.PI / 2);
  const p = tg.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, heightAt(p.getX(i), p.getZ(i)));
  tg.computeVertexNormals();
  const bu = blobUniforms();
  const nationCols = NATIONS.map((n) => new THREE.Color(n.col));
  const tUniforms = {
    uBlobA: { value: bu.blobA.reduce((a, v, i) => { if (i % 4 === 0) a.push(new THREE.Vector4(bu.blobA[i], bu.blobA[i + 1], bu.blobA[i + 2], bu.blobA[i + 3])); return a; }, []) },
    uBlobB: { value: bu.blobB.reduce((a, v, i) => { if (i % 2 === 0) a.push(new THREE.Vector2(bu.blobB[i], bu.blobB[i + 1])); return a; }, []) },
    uNatCol: { value: nationCols },
    uHi: { value: -1 }, uHiAmt: { value: 0 },
    uHeat: { value: new Array(8).fill(0) },
    uTense: { value: new THREE.Vector4(-1, -1, 0, 0) }, // nation a, b, amount, time
    uTenseCol: { value: new THREE.Color(SEVERITY.posture) },
    uTime: { value: 0 },
  };
  const tmat = new THREE.MeshStandardMaterial({ roughness: 0.86, metalness: 0.0 });
  tmat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, tUniforms);
    s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vW = (modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader = `varying vec3 vW;
      uniform vec4 uBlobA[${bu.count}]; uniform vec2 uBlobB[${bu.count}]; uniform vec3 uNatCol[8];
      uniform float uHi, uHiAmt, uHeat[8], uTime; uniform vec4 uTense; uniform vec3 uTenseCol;
      ${GLSL_NOISE}
      float blobScore(vec4 a, float r, vec2 p){ vec2 d=p-a.xy; float c=cos(r), s=sin(r); vec2 uv=vec2((d.x*c+d.y*s)/a.z, (-d.x*s+d.y*c)/a.w); return 1.0-length(uv); }
      void nations(vec2 p, out int n1, out int n2, out float gap){
        vec2 w = p + 3.0*vec2(fbm3(p*0.05+vec2(3.1,0.)), fbm3(p*0.05+vec2(0.,7.7)));
        float sc[8]; for(int i=0;i<8;i++) sc[i]=-9.0;
        for(int i=0;i<${bu.count};i++){ int n=int(uBlobB[i].y+0.5); sc[n]=max(sc[n], blobScore(uBlobA[i], uBlobB[i].x, w)); }
        float b1=-9.0,b2=-9.0; n1=0; n2=0;
        for(int i=0;i<8;i++){ if(sc[i]>b1){ b2=b1; n2=n1; b1=sc[i]; n1=i; } else if(sc[i]>b2){ b2=sc[i]; n2=i; } }
        gap=b1-b2;
      }
      ` + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        float h = vW.y; vec2 P = vW.xz;
        vec3 nrm = normalize(cross(dFdx(vW), dFdy(vW)));
        float slope = 1.0 - clamp(nrm.y, 0.0, 1.0);
        int n1, n2; float gap; nations(P, n1, n2, gap);
        float var = fbm5(P*0.35)*0.5+0.5; float fine = vnoise(P*3.1)*0.5+0.5;
        vec3 col;
        if (h < 0.0) {
          float dep = clamp(-h/2.8, 0.0, 1.0);
          col = mix(vec3(0.42,0.55,0.50), vec3(0.03,0.08,0.12), pow(dep,0.6));
          col *= 0.9 + 0.2*var;
        } else {
          vec3 low = mix(vec3(0.33,0.38,0.24), vec3(0.45,0.45,0.30), var);
          float desert = smoothstep(-6.0, 6.0, P.y) * smoothstep(-45.0,-30.0,P.x) * (1.0-smoothstep(18.0,28.0,P.x)) * smoothstep(-8.0, 4.0, P.y);
          low = mix(low, mix(vec3(0.74,0.60,0.40), vec3(0.82,0.70,0.50), fine), desert);
          float north = smoothstep(-36.0, -50.0, P.y);
          low = mix(low, vec3(0.50,0.52,0.47), north*0.7);
          vec3 rock = mix(vec3(0.42,0.38,0.34), vec3(0.55,0.52,0.48), fine);
          col = mix(low, rock, smoothstep(0.25, 0.55, slope) * smoothstep(0.6, 1.4, h));
          float snow = smoothstep(3.6, 4.4, h + var*0.5 - slope*0.6) * 0.85;
          col = mix(col, vec3(0.90,0.91,0.92), snow);
          float beach = 1.0 - smoothstep(0.08, 0.22, h);
          col = mix(col, vec3(0.78,0.72,0.58), beach*0.8);
          vec3 tint = uNatCol[n1];
          col = mix(col, col*0.5 + tint*0.6, 0.5);
          if (float(n1) == uHi) col = mix(col, col*1.25 + tint*0.15, uHiAmt);
          // heat: a nation under attack darkens and reddens at its edges
          float heat = uHeat[n1];
          col = mix(col, col*vec3(0.75,0.45,0.40), heat*0.5);
        }
        diffuseColor.rgb = col;
      `)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        if (h >= 0.02) {
          float fw = fwidth(gap);
          float line = 1.0 - smoothstep(0.0, 0.010 + fw*1.2, gap);
          float halo = 1.0 - smoothstep(0.0, 0.05, gap);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.06,0.06,0.07), line*0.85);
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*0.8, halo*0.4);
          float silver = 1.0 - smoothstep(0.0, 0.004 + fw, abs(gap-0.006));
          totalEmissiveRadiance += vec3(0.55,0.58,0.6)*silver*0.10;
          bool tense = (float(n1)==uTense.x && float(n2)==uTense.y) || (float(n1)==uTense.y && float(n2)==uTense.x);
          if (tense) {
            float pulse = 0.6 + 0.4*sin(uTime*4.0 - length(P)*0.3);
            totalEmissiveRadiance += uTenseCol * (line*2.4 + halo*0.6) * uTense.z * pulse;
          }
          if (float(n1) == uHi) totalEmissiveRadiance += uNatCol[n1]*halo*0.35*uHiAmt;
        }
      `);
  };
  const terrain = new THREE.Mesh(tg, tmat); terrain.receiveShadow = true; terrain.castShadow = true;
  scene.add(terrain);

  // ---------------- sea ----------------
  const nc = document.createElement('canvas'); nc.width = nc.height = 256;
  const ng = nc.getContext('2d'); const img = ng.createImageData(256, 256);
  const hgt = (x, y) => fbm(x / 22, y / 22, 4) + 0.5 * fbm(x / 7 + 9, y / 7, 3);
  // tileable by sampling a torus-ish: blend edges
  for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
    const H = (a, b) => { const u = a / 256, v = b / 256; return hgt(a, b) * (1 - u) * (1 - v) + hgt(a - 256, b) * u * (1 - v) + hgt(a, b - 256) * (1 - u) * v + hgt(a - 256, b - 256) * u * v; };
    const dx = H(x + 1, y) - H(x - 1, y), dy = H(x, y + 1) - H(x, y - 1);
    const v = new THREE.Vector3(-dx * 6, -dy * 6, 1).normalize();
    const i = (y * 256 + x) * 4; img.data[i] = (v.x * 0.5 + 0.5) * 255; img.data[i + 1] = (v.y * 0.5 + 0.5) * 255; img.data[i + 2] = (v.z * 0.5 + 0.5) * 255; img.data[i + 3] = 255;
  }
  ng.putImageData(img, 0, 0);
  const waterN = new THREE.CanvasTexture(nc); waterN.wrapS = waterN.wrapT = THREE.RepeatWrapping; waterN.repeat.set(16, 10);
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(MAP.w, MAP.h), new THREE.MeshPhysicalMaterial({
    color: 0x0d3346, roughness: 0.3, metalness: 0.0, transparent: true, opacity: 0.74, normalMap: waterN, normalScale: new THREE.Vector2(0.12, 0.12),
    clearcoat: 0.3, clearcoatRoughness: 0.2, specularIntensity: 0.5, envMapIntensity: 1.0,
  }));
  sea.rotation.x = -Math.PI / 2; sea.position.y = 0.0; sea.receiveShadow = true; scene.add(sea);

  // ---------------- forests and towns ----------------
  const rand = rng(11);
  const treeG = new THREE.ConeGeometry(0.22, 0.7, 7); treeG.translate(0, 0.35, 0);
  const treeM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
  const N_TREES = quality === 'high' ? 9000 : 6000;
  const trees = new THREE.InstancedMesh(treeG, treeM, N_TREES); trees.castShadow = true; trees.receiveShadow = true;
  const dummy = new THREE.Object3D(); let t = 0; const tc = new THREE.Color();
  for (let i = 0; i < N_TREES * 8 && t < N_TREES; i++) {
    const x = -100 + rand() * 200, z = -60 + rand() * 120;
    const h = heightAt(x, z); if (h < 0.35 || h > 2.6) continue;
    const desert = z > -4 && x > -44 && x < 24 && z < 40;
    if (desert) continue;
    const dens = fbm(x * 0.08 + 20, z * 0.08, 3); if (dens < 0.14) continue;
    dummy.position.set(x, h - 0.05, z); const s = 0.55 + rand() * 0.6; dummy.scale.set(s, s * (0.8 + rand() * 0.5), s); dummy.rotation.y = rand() * 6;
    dummy.updateMatrix(); trees.setMatrixAt(t, dummy.matrix);
    tc.setHSL(0.24 + rand() * 0.08, 0.38, 0.2 + rand() * 0.1); trees.setColorAt(t, tc); t++;
  }
  trees.count = t; scene.add(trees);

  const houseG = new THREE.BoxGeometry(0.42, 0.3, 0.32); houseG.translate(0, 0.15, 0);
  const roofG = new THREE.ConeGeometry(0.33, 0.2, 4); roofG.rotateY(Math.PI / 4); roofG.scale(1.05, 1, 0.8); roofG.translate(0, 0.4, 0);
  const N_H = 2600;
  const houses = new THREE.InstancedMesh(houseG, new THREE.MeshStandardMaterial({ color: 0xe6e0d2, roughness: 0.7 }), N_H);
  const roofs = new THREE.InstancedMesh(roofG, new THREE.MeshStandardMaterial({ color: 0x8a5a44, roughness: 0.7 }), N_H);
  houses.castShadow = roofs.castShadow = true; houses.receiveShadow = roofs.receiveShadow = true;
  let hc = 0;
  const towns = [];
  NATIONS.forEach((n) => { towns.push([n.capital[0] + 2.5, n.capital[1] + 2, 4.5, 260]); });
  for (let i = 0; i < 40; i++) { const x = -95 + rand() * 190, z = -55 + rand() * 110; const hh = heightAt(x, z); if (hh > 0.25 && hh < 1.4) towns.push([x, z, 1.5 + rand() * 1.5, 40]); }
  for (const [cx, cz, rad, cnt] of towns) {
    for (let k = 0; k < cnt && hc < N_H; k++) {
      const a = rand() * 6.28, d = Math.pow(rand(), 0.7) * rad; const x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d;
      const h = heightAt(x, z); if (h < 0.15 || h > 2.4) continue;
      dummy.position.set(x, h - 0.04, z); dummy.rotation.y = Math.round(rand() * 4) * 1.57 + (rand() - 0.5) * 0.3;
      const s = 0.6 + rand() * 0.7 * (1 - d / rad); dummy.scale.set(s, s * (0.8 + rand() * (d < rad * 0.3 ? 2.2 : 0.6)), s);
      dummy.updateMatrix(); houses.setMatrixAt(hc, dummy.matrix); roofs.setMatrixAt(hc, dummy.matrix); hc++;
    }
  }
  houses.count = roofs.count = hc; scene.add(houses, roofs);

  // ---------------- the table and the room ----------------
  const wood = woodTexture();
  const frameShape = new THREE.Shape();
  const W2 = MAP.w / 2 + 7, H2 = MAP.h / 2 + 7;
  frameShape.moveTo(-W2, -H2); frameShape.lineTo(W2, -H2); frameShape.lineTo(W2, H2); frameShape.lineTo(-W2, H2); frameShape.lineTo(-W2, -H2);
  const hole = new THREE.Path(); hole.moveTo(-MAP.w / 2, -MAP.h / 2); hole.lineTo(-MAP.w / 2, MAP.h / 2); hole.lineTo(MAP.w / 2, MAP.h / 2); hole.lineTo(MAP.w / 2, -MAP.h / 2); hole.lineTo(-MAP.w / 2, -MAP.h / 2);
  frameShape.holes.push(hole);
  const fg = new THREE.ExtrudeGeometry(frameShape, { depth: 5.2, bevelEnabled: true, bevelThickness: 0.5, bevelSize: 0.5, bevelSegments: 4 });
  fg.rotateX(-Math.PI / 2); fg.translate(0, -4.4, 0);
  const frame = new THREE.Mesh(fg, new THREE.MeshPhysicalMaterial({ map: wood, color: 0x6b4a36, roughness: 0.5, clearcoat: 0.3, clearcoatRoughness: 0.4 }));
  frame.receiveShadow = true; frame.castShadow = true; scene.add(frame);
  // brass inlay and a thin gold light line on the rim
  const inlay = (w, h, y, mat, th) => {
    const g = new THREE.Group();
    for (const [x, z, sx, sz] of [[0, -h, w * 2, th], [0, h, w * 2, th], [-w, 0, th, h * 2], [w, 0, th, h * 2]]) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(sx, 0.12, sz), mat); m.position.set(x, y, z); g.add(m);
    }
    return g;
  };
  const brass = new THREE.MeshPhysicalMaterial({ color: 0xc99a46, metalness: 1, roughness: 0.28, clearcoat: 0.5 });
  scene.add(inlay(MAP.w / 2 + 1.4, MAP.h / 2 + 1.4, 1.32, brass, 0.5));
  const led = new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffc45a).multiplyScalar(2.2) });
  scene.add(inlay(MAP.w / 2 + 0.35, MAP.h / 2 + 0.35, 1.0, led, 0.12));
  const tableBase = new THREE.Mesh(new THREE.BoxGeometry(W2 * 2 - 8, 24, H2 * 2 - 8), new THREE.MeshStandardMaterial({ color: 0x120d0a, roughness: 0.6 }));
  tableBase.position.y = -17; scene.add(tableBase);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400), new THREE.MeshStandardMaterial({ color: 0x0c0d0f, roughness: 0.35, metalness: 0.2 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -29; floor.receiveShadow = true; scene.add(floor);

  // ---------------- post ----------------
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType }));
  composer.addPass(new RenderPass(scene, camera));
  let gtao = null;
  if (quality === 'high') {
    gtao = new GTAOPass(scene, camera, 1, 1);
    gtao.updateGtaoMaterial({ radius: 0.9, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 16 });
    gtao.blendIntensity = 0.85;
    composer.addPass(gtao);
  }
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.55, 0.55, 0.92); composer.addPass(bloom);
  const tsH = new ShaderPass(TiltShift), tsV = new ShaderPass(TiltShift);
  tsV.uniforms.uDir.value.set(0, 1); composer.addPass(tsH); composer.addPass(tsV);
  const grade = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uCrisis: { value: 0 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uCrisis; varying vec2 vUv;
      void main(){ vec4 c = texture2D(tDiffuse, vUv);
        float v = smoothstep(0.95, 0.25, length(vUv-0.5)); c.rgb *= mix(0.55, 1.0, v);
        c.rgb = mix(c.rgb, c.rgb*vec3(1.12,0.86,0.78), uCrisis*0.6);
        gl_FragColor = c; }`,
  });
  composer.addPass(grade);
  composer.addPass(new OutputPass());
  const smaa = new SMAAPass(1, 1); composer.addPass(smaa);

  function resize(w, h) {
    camera.aspect = w / h; camera.updateProjectionMatrix();
    renderer.setSize(w, h, false); composer.setSize(w, h);
    const pr = renderer.getPixelRatio();
    tsH.uniforms.uRes.value.set(w * pr, h * pr); tsV.uniforms.uRes.value.set(w * pr, h * pr);
  }
  function setFocus(y, range, amount) {
    for (const p of [tsH, tsV]) { p.uniforms.uFocus.value = y; p.uniforms.uRange.value = range; p.uniforms.uAmount.value = amount; }
  }
  return { scene, camera, composer, resize, setFocus, terrain, tUniforms, key, hemi, grade, bloom, gtao, nationAt, landField };
}

function woodTexture() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#5a3c2a'; g.fillRect(0, 0, 1024, 256);
  const r = rng(5);
  for (let i = 0; i < 260; i++) {
    const y = r() * 256, a = 0.04 + r() * 0.1; g.strokeStyle = r() < 0.5 ? `rgba(30,16,8,${a})` : `rgba(140,96,60,${a})`;
    g.lineWidth = 0.5 + r() * 2.5; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= 1024; x += 32) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 3 + (r() - 0.5) * 1.5);
    g.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(0.02, 0.06); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
