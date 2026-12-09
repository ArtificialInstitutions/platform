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
import { MAP, NATIONS, REGIONS, RIVERS, FENCE, heightAt, landField, nationAt, regionAt, riverDist, fbm, GLSL_NOISE } from './map.js';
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
  scene.fog = new THREE.FogExp2(0x07090c, 0.0022);
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.35;

  const camera = new THREE.PerspectiveCamera(32, 1, 0.5, 1600);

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
  const nationCols = NATIONS.map((n) => new THREE.Color(n.col));
  const NR = REGIONS.length;
  const tUniforms = {
    uReg: { value: REGIONS.map(([x, z, w, n]) => new THREE.Vector4(x, z, w, n)) },
    uFence: { value: new THREE.Vector2(FENCE.west, FENCE.east) },
    uNatCol: { value: nationCols },
    uHi: { value: -1 }, uHiAmt: { value: 0 },
    uHeat: { value: new Array(8).fill(0) },
    uTense: { value: new THREE.Vector4(-1, -1, 0, 0) }, // nation a, b, amount, time
    uTenseCol: { value: new THREE.Color(SEVERITY.posture) },
    uTime: { value: 0 },
    uLabels: { value: null }, uLabelAmt: { value: 1 },
  };
  const labelCanvas = document.createElement('canvas'); labelCanvas.width = 4096; labelCanvas.height = 2458;
  const labelTex = new THREE.CanvasTexture(labelCanvas); labelTex.flipY = false; labelTex.anisotropy = 8;
  tUniforms.uLabels.value = labelTex;
  function drawLabels() {
    const g = labelCanvas.getContext('2d'); g.clearRect(0, 0, 4096, 2458);
    const X = (x) => ((x + 100) / 200) * 4096, Z = (z) => ((z + 60) / 120) * 2458, U = 4096 / 200;
    const put = (text, x, z, deg, size, spacing, italic) => {
      g.save(); g.translate(X(x), Z(z)); g.rotate((deg * Math.PI) / 180);
      g.font = `${italic ? 'italic 400' : '700'} ${size * U}px ${italic ? '"IBM Plex Serif", serif' : '"Saira Condensed", sans-serif'}`;
      g.letterSpacing = `${spacing * size * U}px`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillStyle = '#000'; g.fillText(text.toUpperCase(), 0, 0); g.restore();
    };
    const L = LABELS(NATIONS);
    for (const l of L) put(...l);
    labelTex.needsUpdate = true;
  }
  drawLabels();
  if (document.fonts) document.fonts.load('700 80px "Saira Condensed"').then(() => document.fonts.load('italic 400 40px "IBM Plex Serif"')).then(drawLabels).catch(() => {});
  const tmat = new THREE.MeshStandardMaterial({ roughness: 0.86, metalness: 0.0 });
  tmat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, tUniforms);
    s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vW = (modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader = `varying vec3 vW;
      uniform vec4 uReg[${NR}]; uniform vec2 uFence; uniform vec3 uNatCol[8];
      uniform float uHi, uHiAmt, uHeat[8], uTime; uniform vec4 uTense; uniform vec3 uTenseCol;
      uniform sampler2D uLabels; uniform float uLabelAmt;
      ${GLSL_NOISE}
      float fence(float n, float x){
        if (n < 0.5) return x > uFence.x ? 1000.0 : 0.0;
        if (abs(n-6.0) < 0.5) return x < uFence.y ? 1000.0 : 0.0;
        return (x < uFence.x || x > uFence.y) ? 1000.0 : 0.0;
      }
      // n1: nation here, n2: the nearest other nation, ngap: distance to the nation border,
      // rgap: distance to a region border inside the nation
      void nations(vec2 p, out int n1, out int n2, out float ngap, out float rgap){
        vec2 w = p + 7.0*vec2(fbm5(p*0.035+vec2(3.1,0.)), fbm5(p*0.035+vec2(0.,7.7)));
        float b1=-1e4, b2=-1e4; int r1=0, r2=0;
        float sc[${NR}];
        for(int i=0;i<${NR};i++){ vec4 r=uReg[i]; float v = r.z - length(w-r.xy) - fence(r.w, p.x); sc[i]=v;
          if(v>b1){ b2=b1; r2=r1; b1=v; r1=i; } else if(v>b2){ b2=v; r2=i; } }
        n1 = int(uReg[r1].w+0.5);
        float bo=-1e4; n2=n1;
        for(int i=0;i<${NR};i++){ int n=int(uReg[i].w+0.5); if(n!=n1 && sc[i]>bo){ bo=sc[i]; n2=n; } }
        ngap = b1-bo;
        rgap = (int(uReg[r2].w+0.5)==n1) ? b1-b2 : 1e3;
      }
      float fieldSize(int n){ return n==0 ? 2.0 : n==5 ? 1.7 : n==1 ? 1.4 : n==4 ? 0.55 : n==2 ? 0.42 : n==6 ? 0.42 : 0.7; }
      vec3 fields(vec2 P, int n){
        float sz = fieldSize(n);
        vec2 cellBig = floor(P/(9.0*sz+4.0));
        float a = hash2(cellBig)*3.1416;
        mat2 R = mat2(cos(a),-sin(a),sin(a),cos(a));
        vec2 q = R*P; q *= vec2(1.0/(1.7*sz), 1.0/(1.05*sz));
        vec2 c = floor(q); vec2 f = fract(q);
        float k = hash2(c+cellBig*7.0);
        vec3 crop = k<0.3 ? vec3(0.40,0.50,0.24) : k<0.55 ? vec3(0.62,0.60,0.30) : k<0.8 ? vec3(0.72,0.63,0.36) : vec3(0.50,0.40,0.28);
        if (n==5) crop = k<0.7 ? mix(vec3(0.82,0.68,0.32), vec3(0.74,0.62,0.30), k) : vec3(0.48,0.52,0.26);
        if (n==2 || n==6) crop = k<0.6 ? mix(vec3(0.36,0.58,0.30), vec3(0.30,0.48,0.36), k) : vec3(0.48,0.56,0.32);
        if (n==4) crop = k<0.7 ? mix(vec3(0.38,0.52,0.26), vec3(0.46,0.56,0.30), k) : vec3(0.62,0.58,0.34);
        float edge = min(min(f.x,1.0-f.x)*1.7, min(f.y,1.0-f.y)*1.05);
        float hedge = 1.0 - smoothstep(0.0, 0.06 + fwidth(q.x)*1.5, edge);
        return mix(crop, crop*0.62, hedge);
      }
      ` + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        float h = vW.y; vec2 P = vW.xz;
        vec3 nrm = normalize(cross(dFdx(vW), dFdy(vW)));
        float slope = 1.0 - clamp(nrm.y, 0.0, 1.0);
        int n1, n2; float gap, rgap; nations(P, n1, n2, gap, rgap);
        float var = fbm5(P*0.35)*0.5+0.5; float fine = vnoise(P*3.1)*0.5+0.5;
        vec3 col;
        if (h < 0.0) {
          float dep = clamp(-h/2.8, 0.0, 1.0);
          col = mix(vec3(0.42,0.55,0.50), vec3(0.03,0.08,0.12), pow(dep,0.6));
          col *= 0.9 + 0.2*var;
        } else {
          vec3 lowA = vec3(0.34,0.40,0.24), lowB = vec3(0.46,0.47,0.30);
          float fieldAmt = 1.0;
          if (n1==1) { lowA = vec3(0.17,0.25,0.19); lowB = vec3(0.26,0.32,0.22); fieldAmt = smoothstep(-34.0, -22.0, P.y)*0.8; }   // taiga
          if (n1==0) { lowA = vec3(0.46,0.46,0.28); lowB = vec3(0.54,0.50,0.32); }                                                   // prairie
          if (n1==5) { lowA = vec3(0.54,0.50,0.30); lowB = vec3(0.62,0.56,0.32); }                                                   // steppe
          if (n1==3) { lowA = mix(vec3(0.20,0.34,0.14), vec3(0.58,0.48,0.28), smoothstep(30.0, 14.0, P.y)); lowB = lowA*1.2; fieldAmt = 0.7; } // jungle south, dry north
          if (n1==2) { lowA = vec3(0.26,0.40,0.22); lowB = vec3(0.34,0.46,0.26); }
          if (n1==6) { lowA = vec3(0.20,0.34,0.20); lowB = vec3(0.28,0.40,0.24); fieldAmt = 0.6; }
          vec3 low = mix(lowA, lowB, var);
          float desert = (n1==7 ? 1.0 : 0.0) * smoothstep(0.1, 0.4, h + 0.2*var);
          float north = smoothstep(-40.0, -52.0, P.y);
          float fm = smoothstep(0.02, 0.22, fbm3(P*0.07+vec2(5.0,1.0)) + 0.12) * (1.0-smoothstep(0.9, 1.3, h)) * (1.0-smoothstep(0.08, 0.16, slope)) * (1.0-desert) * (1.0-north);
          low = mix(low, fields(P, n1), fm*0.85*fieldAmt);
          float dune = sin(P.x*1.3 + P.y*0.6 + fbm3(P*0.25)*6.0)*0.5+0.5;
          vec3 sand = mix(vec3(0.62,0.48,0.31), vec3(0.74,0.60,0.40), dune*0.7 + var*0.3);
          sand = mix(sand, vec3(0.55,0.42,0.30), smoothstep(0.55, 0.9, fbm3(P*0.12+vec2(2.0,9.0))*0.5+0.5)*0.6);
          low = mix(low, sand, desert);
          low = mix(low, vec3(0.52,0.54,0.49), north*0.7);
          vec3 rock = mix(vec3(0.42,0.38,0.34), vec3(0.55,0.52,0.48), fine);
          col = mix(low, rock, smoothstep(0.25, 0.55, slope) * smoothstep(0.6, 1.4, h));
          float snow = smoothstep(3.6, 4.4, h + var*0.5 - slope*0.6) * 0.85;
          col = mix(col, vec3(0.90,0.91,0.92), snow);
          float beach = 1.0 - smoothstep(0.08, 0.2, h);
          col = mix(col, vec3(0.78,0.72,0.58), beach*0.8);
          vec3 tint = uNatCol[n1];
          col = mix(col, col*0.6 + tint*0.45, 0.3);
          if (float(n1) == uHi) col = mix(col, col*1.25 + tint*0.15, uHiAmt);
          float heat = uHeat[n1];
          col = mix(col, col*vec3(0.75,0.45,0.40), heat*0.5);
        }
        vec2 luv = vec2((P.x+100.0)/200.0, (P.y+60.0)/120.0);
        float la = texture2D(uLabels, luv).a * uLabelAmt;
        float lb = texture2D(uLabels, luv + vec2(-0.0006, -0.0010)).a * uLabelAmt;
        if (h >= 0.0) { col *= 1.0 - 0.6*la; col += vec3(0.9,0.85,0.7)*max(0.0, lb-la)*0.22; }
        else col = mix(col, vec3(0.62,0.72,0.76), la*0.55);
        diffuseColor.rgb = col;
      `)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        if (h >= 0.02) {
          float fw = fwidth(gap);
          float line = 1.0 - smoothstep(0.22, 0.22 + fw*1.5, gap);
          float halo = 1.0 - smoothstep(0.0, 1.6, gap);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.06,0.06,0.07), line*0.88);
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*0.82, halo*0.35);
          float silver = 1.0 - smoothstep(0.06, 0.06 + fw*1.5, abs(gap-0.32));
          totalEmissiveRadiance += vec3(0.55,0.58,0.6)*silver*0.10;
          // region borders: a fine dashed line
          float rw = fwidth(rgap);
          float dash = step(0.45, fract((P.x+P.y)*0.55));
          float rline = (1.0 - smoothstep(0.08, 0.08 + rw*1.5, rgap)) * dash;
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*0.55, rline*0.7);
          bool tense = (float(n1)==uTense.x && float(n2)==uTense.y) || (float(n1)==uTense.y && float(n2)==uTense.x);
          if (tense) {
            float pulse = 0.6 + 0.4*sin(uTime*4.0 - length(P)*0.3);
            totalEmissiveRadiance += uTenseCol * (line*2.4 + halo*0.5) * uTense.z * pulse;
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
  const N_TREES = quality === 'high' ? 30000 : 16000;
  const roundG = new THREE.IcosahedronGeometry(0.2, 1); roundG.scale(1, 0.85, 1); roundG.translate(0, 0.3, 0);
  const trees = new THREE.InstancedMesh(treeG, treeM, N_TREES); trees.castShadow = true; trees.receiveShadow = true;
  const rounds = new THREE.InstancedMesh(roundG, treeM, N_TREES); rounds.castShadow = true; rounds.receiveShadow = true;
  const dummy = new THREE.Object3D(); let t = 0, tr = 0; const tc = new THREE.Color();
  const DENS = [0.1, -0.12, 0.05, 0.0, 0.12, 0.25, -0.1, 9];
  for (let i = 0; i < N_TREES * 14 && t + tr < N_TREES; i++) {
    const x = -100 + rand() * 200, z = -60 + rand() * 120;
    const h = heightAt(x, z); if (h < 0.3 || h > 2.8) continue;
    const n = nationAt(x, z);
    if (z < -50 || riverDist(x, z) < 0.8) continue;
    const dens = fbm(x * 0.05 + 20, z * 0.05, 4) + 0.15 * fbm(x * 0.3, z * 0.3 + 5, 2); if (dens < DENS[n] + 0.08) continue;
    const round = n === 3 || (n === 2 && z > 6) || (n === 0 && z > 14) || (n === 4 && rand() < 0.5) || (n === 5 && rand() < 0.6);
    dummy.position.set(x, h - 0.04, z); const s = 0.26 + rand() * 0.3; dummy.scale.set(s, s * (0.8 + rand() * 0.6), s); dummy.rotation.y = rand() * 6;
    dummy.updateMatrix();
    if (round) { rounds.setMatrixAt(tr, dummy.matrix); tc.setHSL(0.22 + rand() * 0.1, 0.4, 0.3 + rand() * 0.12); rounds.setColorAt(tr, tc); tr++; }
    else { trees.setMatrixAt(t, dummy.matrix); tc.setHSL(n === 1 ? 0.36 + rand() * 0.06 : 0.26 + rand() * 0.08, 0.34, n === 1 ? 0.22 + rand() * 0.07 : 0.28 + rand() * 0.1); trees.setColorAt(t, tc); t++; }
  }
  trees.count = t; rounds.count = tr; scene.add(trees, rounds);

  const houseG = new THREE.BoxGeometry(0.42, 0.3, 0.32); houseG.translate(0, 0.15, 0);
  const roofG = new THREE.ConeGeometry(0.33, 0.2, 4); roofG.rotateY(Math.PI / 4); roofG.scale(1.05, 1, 0.8); roofG.translate(0, 0.4, 0);
  const N_H = 9000;
  const houses = new THREE.InstancedMesh(houseG, new THREE.MeshStandardMaterial({ color: 0xe6e0d2, roughness: 0.7 }), N_H);
  const roofs = new THREE.InstancedMesh(roofG, new THREE.MeshStandardMaterial({ color: 0x8a5a44, roughness: 0.7 }), N_H);
  houses.castShadow = roofs.castShadow = true; houses.receiveShadow = roofs.receiveShadow = true;
  let hc = 0;
  const towns = [];
  NATIONS.forEach((n) => { towns.push([n.capital[0] + 1.8, n.capital[1] + 1.4, 3.6, 900]); });
  const cities = [];
  REGIONS.forEach(([x, z], i) => {
    const n = REGIONS[i][3]; const cap = NATIONS[n].capital;
    if (Math.hypot(x - cap[0], z - cap[1]) < 6 || heightAt(x, z) < 0.2) return;
    towns.push([x, z, 2.2, 380]); cities.push([x, z, n]);
  });
  for (let i = 0; i < 120; i++) { const x = -95 + rand() * 190, z = -55 + rand() * 110; const hh = heightAt(x, z); if (hh > 0.25 && hh < 1.4) towns.push([x, z, 0.8 + rand() * 1.0, 30]); }
  for (const [cx, cz, rad, cnt] of towns) {
    for (let k = 0; k < cnt && hc < N_H; k++) {
      const a = rand() * 6.28, d = Math.pow(rand(), 0.7) * rad; const x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d;
      const h = heightAt(x, z); if (h < 0.15 || h > 2.4) continue;
      dummy.position.set(x, h - 0.04, z); dummy.rotation.y = Math.round(rand() * 4) * 1.57 + (rand() - 0.5) * 0.3;
      const s = 0.28 + rand() * 0.25 * (1 - d / rad); dummy.scale.set(s, s * (0.8 + rand() * (d < rad * 0.25 ? 3.2 : 0.6)), s);
      dummy.updateMatrix(); houses.setMatrixAt(hc, dummy.matrix); roofs.setMatrixAt(hc, dummy.matrix); hc++;
    }
  }
  houses.count = roofs.count = hc; scene.add(houses, roofs);

  // ---------------- rivers and roads ----------------
  const ribbon = (pts, width, lift, mat) => {
    const pos = [], idx = [];
    for (let i = 0; i < pts.length; i++) {
      const a = pts[Math.max(0, i - 1)], c = pts[Math.min(pts.length - 1, i + 1)];
      const dx = c.x - a.x, dz = c.z - a.z, l = Math.hypot(dx, dz) || 1;
      const w = (typeof width === 'function' ? width(i / (pts.length - 1)) : width) / 2;
      const nx = -dz / l * w, nz = dx / l * w;
      for (const sgn of [-1, 1]) { const x = pts[i].x + nx * sgn, z = pts[i].z + nz * sgn; pos.push(x, Math.max(0.02, heightAt(x, z), heightAt(pts[i].x, pts[i].z)) + lift, z); }
      if (i) { const k = i * 2; idx.push(k - 2, k - 1, k, k - 1, k + 1, k); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, mat); m.receiveShadow = true; return m;
  };
  const riverM = new THREE.MeshPhysicalMaterial({ color: 0x2c5f7a, roughness: 0.15, metalness: 0, clearcoat: 0.6, polygonOffset: true, polygonOffsetFactor: -2 });
  for (const r of RIVERS) {
    const c = new THREE.CatmullRomCurve3(r.map(([x, z]) => new THREE.Vector3(x, 0, z)));
    let pts = c.getSpacedPoints(Math.ceil(c.getLength() * 3)).map((p, i) => { p.x += vnoiseLike(p.z * 0.4) * 0.5; p.z += vnoiseLike(p.x * 0.4 + 7) * 0.5; return p; });
    const cut = pts.findIndex((p) => landField(p.x, p.z) < -0.01); if (cut > 0) pts = pts.slice(0, cut + 1);
    scene.add(ribbon(pts, (u) => 0.25 + u * 0.55, 0.03, riverM));
  }
  const roadM = new THREE.MeshStandardMaterial({ color: 0x8f8676, roughness: 0.85, polygonOffset: true, polygonOffsetFactor: -2 });
  const roadPairs = [];
  for (const [x, z, n] of cities) roadPairs.push([NATIONS[n].capital, [x, z]]);
  const capOf = (k) => NATIONS.find((n) => n.key === k).capital;
  for (const [a, b] of [['redland', 'wheatland'], ['wheatland', 'lionland'], ['redland', 'jadeland'], ['jadeland', 'lotusland'], ['dunland', 'lotusland'], ['dunland', 'redland']]) roadPairs.push([capOf(a), capOf(b)]);
  for (const [[x1, z1], [x2, z2]] of roadPairs) {
    const len = Math.hypot(x2 - x1, z2 - z1), n = Math.ceil(len * 2);
    let seg = [];
    for (let i = 0; i <= n; i++) {
      const u = i / n; const bend = Math.sin(u * Math.PI) * fbm(x1 * 0.1 + x2, z1 * 0.1, 2) * len * 0.15;
      const x = x1 + (x2 - x1) * u + (-(z2 - z1) / len) * bend + fbm(u * 6 + x1, z1, 2) * 0.6, z = z1 + (z2 - z1) * u + ((x2 - x1) / len) * bend + fbm(u * 6, z1 + x1, 2) * 0.6;
      const h = heightAt(x, z);
      if (h < 0.1 || h > 3.2 || riverDist(x, z) < 0.5) { if (seg.length > 2) scene.add(ribbon(seg, 0.12, 0.025, roadM)); seg = []; continue; }
      seg.push(new THREE.Vector3(x, 0, z));
    }
    if (seg.length > 2) scene.add(ribbon(seg, 0.12, 0.025, roadM));
  }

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

// Names written across the land like an engraved atlas: [text, x, z, angle, size, spacing, italic]
function LABELS(N) {
  const n = Object.fromEntries(N.map((x) => [x.key, x.name]));
  return [
    [n.starland, -89, 4, -82, 4.6, 0.32], [n.redland, 18, -41, -2, 6.4, 0.55], [n.jadeland, 63, 10, -12, 4.6, 0.32],
    [n.lotusland, 40, 37, -62, 3.6, 0.22], [n.lionland, -54, -27, -38, 2.6, 0.18], [n.wheatland, -36, -10, -12, 3.4, 0.28],
    [n.sunland, 93.4, -6, -84, 2.4, 0.2], [n.dunland, -6, 27, -36, 4.2, 0.4],
    ['Western Ocean', -66, 22, -76, 2.6, 0.12, true], ['Northern Sea', 0, -55.5, 0, 2.4, 0.12, true],
    ['The Gulf', 15, 37, -50, 1.5, 0.1, true], ['Eastern Strait', 83.4, -12, -84, 1.5, 0.1, true],
  ];
}

function vnoiseLike(t) { return Math.sin(t) * 0.6 + Math.sin(t * 2.3 + 1.3) * 0.4; }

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
