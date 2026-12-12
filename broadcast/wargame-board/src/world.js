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
  const r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  r.userData = { maxRatio: Math.min(window.devicePixelRatio, quality === 'high' ? 1.5 : 1) };
  r.setPixelRatio(r.userData.maxRatio);
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0;
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.autoUpdate = false;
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

// Weather: one cloud field, drawn on a sheet high above the land and as
// shadows on the ground, so both always agree.
const CLOUD_Y = 11.0;
const CLOUD_GLSL = /* glsl */ `
#define CLOUD_Y ${CLOUD_Y.toFixed(1)}
float cloudCover(vec2 P, float t){
  vec2 Q = P + vec2(t*0.9, t*0.25);
  float c = fbm5(Q*0.016 + vec2(3.0,8.0)) + 0.45*fbm5(Q*0.07) + 0.12*fbm3(Q*0.3);
  return smoothstep(0.18, 0.62, c);
}
`;

// Deep enough to read as ink on the light map, bright enough for the dark console.
export const SEVERITY = { calm: '#2f6fd0', posture: '#e58a12', violent: '#e02438', nuclear: '#ffffff' };

export function buildWorld(renderer, quality) {
  const scene = new THREE.Scene();
  // The board is a printed raised-relief wall map under a lamp: paper land
  // inked by nation, water in flat depth steps, the relief real.
  const HAZE = 0x5f7a80;
  scene.background = new THREE.Color(HAZE);
  scene.fog = new THREE.Fog(HAZE, 600, 1900);
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.35;

  const camera = new THREE.PerspectiveCamera(32, 1, 0.5, 2400);

  // ---------------- light ----------------
  // One sun, far away, so every mountain throws the same long shadow.
  const SUN = new THREE.Vector3(-120, 150, -70).normalize();
  const key = new THREE.DirectionalLight(0xfff2dd, 1.9);
  key.position.copy(SUN).multiplyScalar(220); key.target.position.set(0, 0, 0);
  key.castShadow = true; key.shadow.mapSize.set(quality === 'high' ? 2048 : 1024, quality === 'high' ? 2048 : 1024);
  const sc = key.shadow.camera; sc.left = -125; sc.right = 125; sc.top = 90; sc.bottom = -90; sc.near = 60; sc.far = 420;
  key.shadow.bias = -0.0004; key.shadow.normalBias = 0.04; key.shadow.radius = 3;
  scene.add(key, key.target);
  const hemi = new THREE.HemisphereLight(0xf0e9d8, 0x5a5348, 0.75); scene.add(hemi);
  const rim = new THREE.DirectionalLight(0xfff3df, 0.15); rim.position.set(80, 40, -120); scene.add(rim);

  // ---------------- terrain ----------------
  const seg = quality === 'high' ? [560, 336] : [360, 216];
  const tg = new THREE.PlaneGeometry(MAP.w, MAP.h, seg[0], seg[1]); tg.rotateX(-Math.PI / 2);
  const p = tg.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, heightAt(p.getX(i), p.getZ(i)));
  tg.computeVertexNormals();
  const nationCols = NATIONS.map((n) => new THREE.Color(n.col));
  // Cities: capitals, one per region, and scattered towns. Drawn as built-up
  // ground in the terrain shader, never as little houses.
  const NC = 64; const cities = []; const crand = rng(11);
  NATIONS.forEach((n) => cities.push(new THREE.Vector4(n.capital[0] + 1.2, n.capital[1] + 0.8, 3.0, 1)));
  REGIONS.forEach(([x, z, , n]) => { const c = NATIONS[n].capital; if (Math.hypot(x - c[0], z - c[1]) > 6 && heightAt(x, z) > 0.2) cities.push(new THREE.Vector4(x, z, 1.7, 0.8)); });
  for (let i = 0; i < 4000 && cities.length < NC; i++) {
    const x = -96 + crand() * 192, z = -56 + crand() * 112, h = heightAt(x, z);
    if (h < 0.2 || h > 1.2 || cities.some((c) => Math.hypot(c.x - x, c.y - z) < 7)) continue;
    cities.push(new THREE.Vector4(x, z, 0.6 + crand() * 0.7, 0.5));
  }
  while (cities.length < NC) cities.push(new THREE.Vector4(1e4, 1e4, 0, 0));
  const NR = REGIONS.length;
  const tUniforms = {
    uReg: { value: REGIONS.map(([x, z, w, n]) => new THREE.Vector4(x, z, w, n)) },
    uOwner: { value: REGIONS.map((r) => r[3]) }, // who holds each region now
    uScorch: { value: REGIONS.map(() => 0) },     // nuclear damage, 0..1
    uFence: { value: new THREE.Vector2(FENCE.west, FENCE.east) },
    uNatCol: { value: nationCols },
    uHi: { value: -1 }, uHiAmt: { value: 0 },
    uHeat: { value: new Array(8).fill(0) },
    uTense: { value: new THREE.Vector4(-1, -1, 0, 0) }, // nation a, b, amount, time
    uTenseCol: { value: new THREE.Color(SEVERITY.posture) },
    uTime: { value: 0 },
    uLabels: { value: null }, uLabelAmt: { value: 1 },
    uCity: { value: cities }, uCityGlow: { value: 0 },
    uCloudT: { value: 0 }, uCloudAmt: { value: 0 }, uSun: { value: SUN }, uBakeMode: { value: 1 },
  };
  const labelCanvas = document.createElement('canvas'); labelCanvas.width = 4096; labelCanvas.height = 2458;
  const labelTex = new THREE.CanvasTexture(labelCanvas); labelTex.flipY = false; labelTex.anisotropy = 8;
  tUniforms.uLabels.value = labelTex;
  function drawLabels() {
    const g = labelCanvas.getContext('2d'); g.clearRect(0, 0, 4096, 2458);
    const X = (x) => ((x + 100) / 200) * 4096, Z = (z) => ((z + 60) / 120) * 2458, U = 4096 / 200;
    const put = (text, x, z, deg, size, spacing, italic) => {
      g.save(); g.translate(X(x), Z(z)); g.rotate((deg * Math.PI) / 180);
      g.font = `${italic ? 'italic 400' : '400'} ${size * U * (italic ? 1 : 0.62)}px ${italic ? 'Spectral, serif' : 'Michroma, sans-serif'}`;
      g.letterSpacing = `${spacing * size * U}px`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillStyle = '#000'; g.fillText(text.toUpperCase(), 0, 0); g.restore();
    };
    const L = LABELS(NATIONS);
    for (const l of L) put(...l);
    labelTex.needsUpdate = true;
  }
  drawLabels();
  if (document.fonts) document.fonts.load('400 80px Michroma').then(() => document.fonts.load('italic 400 40px Spectral')).then(drawLabels).catch(() => {});
  const tmat = new THREE.MeshStandardMaterial({ roughness: 0.86, metalness: 0.0 });
  tmat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, tUniforms);
    s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vW = (modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader = `varying vec3 vW;
      uniform vec4 uReg[${NR}]; uniform float uOwner[${NR}]; uniform float uScorch[${NR}]; uniform vec2 uFence; uniform vec3 uNatCol[8];
      int gReg; int gR2; float gB12; float gNg; uniform float uBakeMode;
      uniform float uHi, uHiAmt, uHeat[8], uTime; uniform vec4 uTense; uniform vec3 uTenseCol;
      uniform sampler2D uLabels; uniform float uLabelAmt;
      uniform vec4 uCity[${NC}]; uniform float uCityGlow, uCloudT, uCloudAmt; uniform vec3 uSun;
      ${GLSL_NOISE}
      ${CLOUD_GLSL}
      // built-up ground: 0 outside a city, 1 in its centre
      float urban(vec2 P, out float core){
        float u = 0.0; core = 0.0;
        vec2 w = P + 1.3*vec2(fbm3(P*0.4), fbm3(P*0.4+vec2(4.0,2.0)));
        for (int i=0;i<${NC};i++){ vec4 c = uCity[i]; float d = length(w-c.xy)/max(c.z,0.01);
          float k = 1.0 - smoothstep(0.25, 1.0, d); u = max(u, k*c.w); core = max(core, (1.0-smoothstep(0.0,0.35,d))*c.w); }
        return u * smoothstep(-0.2, 0.25, fbm3(P*1.7)+0.35*u);
      }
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
        n1 = int(uOwner[r1]+0.5); gReg = r1; gR2 = r2; gB12 = b1-b2;
        float bo=-1e4; n2=n1;
        for(int i=0;i<${NR};i++){ int n=int(uOwner[i]+0.5); if(n!=n1 && sc[i]>bo){ bo=sc[i]; n2=n; } }
        ngap = b1-bo;
        rgap = (int(uOwner[r2]+0.5)==n1) ? b1-b2 : 1e3; gNg = ngap;
      }
      float fieldSize(int n){ return 0.42*(n==0 ? 2.0 : n==5 ? 1.7 : n==1 ? 1.4 : n==4 ? 0.55 : n==2 ? 0.42 : n==6 ? 0.42 : 0.7); }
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
        hedge *= 1.0 - smoothstep(0.12, 0.35, fwidth(q.x));
        return mix(crop, crop*0.8, hedge);
      }
      ` + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        float h = vW.y; vec2 P = vW.xz; vec3 cityLight = vec3(0.0); vec3 baseCol = vec3(0.0); float cGlowB = 0.0;
        vec3 nrm = normalize(cross(dFdx(vW), dFdy(vW)));
        float slope = 1.0 - clamp(nrm.y, 0.0, 1.0);
        int n1, n2; float gap, rgap; nations(P, n1, n2, gap, rgap);
        float var = fbm5(P*0.35)*0.5+0.5; float fine = vnoise(P*3.1)*0.5+0.5;
        vec3 col;
        if (h < 0.0) {
          float dep = clamp(-h/2.8, 0.0, 1.0);
          col = mix(vec3(0.42,0.56,0.56), vec3(0.17,0.30,0.37), pow(dep,0.6));
          col *= 0.9 + 0.2*var; baseCol = col;
        } else {
          vec3 lowA = vec3(0.34,0.40,0.24), lowB = vec3(0.46,0.47,0.30);
          float fieldAmt = 1.0;
          if (n1==1) { lowA = vec3(0.17,0.25,0.19); lowB = vec3(0.26,0.32,0.22); fieldAmt = smoothstep(-34.0, -22.0, P.y)*0.8; }   // taiga
          if (n1==0) { lowA = vec3(0.38,0.42,0.24); lowB = vec3(0.50,0.48,0.28); }                                                   // prairie
          if (n1==5) { lowA = vec3(0.44,0.44,0.24); lowB = vec3(0.54,0.50,0.28); }                                                   // steppe
          if (n1==3) { lowA = mix(vec3(0.20,0.34,0.14), vec3(0.50,0.42,0.24), smoothstep(30.0, 14.0, P.y)); lowB = lowA*1.2; fieldAmt = 0.7; } // jungle south, dry north
          if (n1==2) { lowA = vec3(0.26,0.40,0.22); lowB = vec3(0.34,0.46,0.26); }
          if (n1==6) { lowA = vec3(0.20,0.34,0.20); lowB = vec3(0.28,0.40,0.24); fieldAmt = 0.6; }
          vec3 low = mix(lowA, lowB, var);
          float desert = (n1==7 ? 1.0 : 0.0) * smoothstep(0.1, 0.4, h + 0.2*var);
          float north = smoothstep(-40.0, -52.0, P.y);
          float fm = smoothstep(0.02, 0.22, fbm3(P*0.07+vec2(5.0,1.0)) + 0.12) * (1.0-smoothstep(0.9, 1.3, h)) * (1.0-smoothstep(0.08, 0.16, slope)) * (1.0-desert) * (1.0-north);
          low = mix(low, fields(P, n1), fm*0.85*fieldAmt);
          float dune = sin(P.x*1.3 + P.y*0.6 + fbm3(P*0.25)*6.0)*0.5+0.5;
          vec3 sand = mix(vec3(0.56,0.38,0.21), vec3(0.70,0.52,0.32), dune*0.7 + var*0.3);
          sand = mix(sand, vec3(0.40,0.28,0.20), smoothstep(0.5, 0.85, fbm3(P*0.12+vec2(2.0,9.0))*0.5+0.5)*0.7);
          low = mix(low, sand, desert);
          // forests: dark canopy in broad patches, thicker in the north
          float fo = fbm3(P*0.045+vec2(11.0,3.0)) + 0.3*fbm3(P*0.35) + (n1==1 ? 0.35 : n1==6 ? 0.25 : n1==3 ? 0.2*smoothstep(30.0,40.0,P.y) : n1==7 || n1==5 ? -0.6 : 0.0);
          float forest = smoothstep(0.05, 0.25, fo) * (1.0-desert) * (1.0-smoothstep(1.6, 2.6, h)) * (1.0-north*0.6);
          vec3 canopy = (n1==1 ? vec3(0.10,0.17,0.12) : vec3(0.13,0.22,0.11)) * (0.75 + 0.5*(vnoise(P*5.0)*0.5+0.5));
          low = mix(low, canopy, forest*0.9);
          low = mix(low, vec3(0.52,0.54,0.49), north*0.7);
          float core; float ub = urban(P, core) * (1.0-smoothstep(0.9, 1.6, h));
          vec2 blk = fract(P*2.4 + vec2(fbm3(P*0.2))*0.3);
          float street = 1.0 - smoothstep(0.0, 0.12, min(min(blk.x,1.0-blk.x), min(blk.y,1.0-blk.y)));
          street *= 1.0 - smoothstep(0.1, 0.3, fwidth(P.x*2.4));
          vec3 town = mix(vec3(0.46,0.44,0.40), vec3(0.62,0.60,0.56), hash2(floor(P*2.4))) * (1.0 - street*0.25);
          town = mix(town, vec3(0.70,0.68,0.64), core*0.5);
          low = mix(low, town, ub*0.85);
          vec3 rock = mix(vec3(0.42,0.38,0.34), vec3(0.55,0.52,0.48), fine);
          col = mix(low, rock, smoothstep(0.25, 0.55, slope) * smoothstep(0.6, 1.4, h));
          float snow = smoothstep(3.6, 4.4, h + var*0.5 - slope*0.6) * 0.85;
          col = mix(col, vec3(0.90,0.91,0.92), snow);
          float beach = 1.0 - smoothstep(0.08, 0.2, h);
          col = mix(col, vec3(0.78,0.72,0.58), beach*0.8);
          baseCol = col;
          vec3 tint = uNatCol[n1];
          col = mix(col, col*0.6 + tint*0.45, 0.16);
          if (float(n1) == uHi) col = mix(col, col*1.25 + tint*0.15, uHiAmt);
          float heat = uHeat[n1];
          col = mix(col, col*vec3(0.75,0.45,0.40), heat*0.5);
          float cGlow = ub * step(0.55, hash2(floor(P*4.0))) * (0.4 + core); cGlowB = cGlow;
          cityLight = vec3(1.0,0.72,0.42) * cGlow * uCityGlow;
          // nuclear damage: burnt ground, dead cities, embers
          float sc = 0.0; for (int i=0;i<${NR};i++) if (i==gReg) sc = uScorch[i];
          if (sc > 0.0) {
            float burnt = smoothstep(-0.3, 0.3, fbm3(P*0.25)+sc*0.8-0.4);
            col = mix(col, vec3(0.10,0.09,0.08)*(0.7+0.6*fine), sc*burnt);
            cityLight *= 1.0 - sc;
            cityLight += vec3(1.0,0.35,0.1) * step(0.93, hash2(floor(P*5.0))) * sc * burnt * (0.6+0.4*sin(uTime*3.0+hash2(floor(P*5.0))*20.0));
          }
        }
        // cloud shadows, cast along the sun
        float csh = cloudCover(P + uSun.xz/uSun.y*CLOUD_Y, uCloudT);
        col *= 1.0 - 0.42*csh*uCloudAmt;
        vec2 luv = vec2((P.x+100.0)/200.0, (P.y+60.0)/120.0);
        float la = texture2D(uLabels, luv).a * uLabelAmt;
        float lb = texture2D(uLabels, luv + vec2(-0.0006, -0.0010)).a * uLabelAmt;
        if (h >= 0.0) { col *= 1.0 - 0.6*la; col += vec3(0.9,0.85,0.7)*max(0.0, lb-la)*0.22; }
        else col = mix(col, vec3(0.62,0.72,0.76), la*0.55);
        diffuseColor.rgb = col;
      `)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += cityLight;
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
      `)
      .replace('#include <dithering_fragment>', `#include <dithering_fragment>
        if (uBakeMode > 2.5) gl_FragColor = vec4(clamp(gNg/8.0, 0.0, 1.0), 0.0, 0.0, 1.0);
        else if (uBakeMode > 1.5) gl_FragColor = vec4(float(gReg)/23.0, float(gR2)/23.0, clamp(cGlowB, 0.0, 1.0), clamp(h*0.1+0.5, 0.0, 1.0));
        else if (uBakeMode > 0.5) gl_FragColor = vec4(sqrt(clamp(baseCol, 0.0, 1.0)), clamp(gB12/4.0, 0.0, 1.0));
      `);
  };
  const terrain = new THREE.Mesh(tg, tmat); terrain.receiveShadow = true; terrain.castShadow = true;
  scene.add(terrain);

  // ---------------- bake ----------------
  // Everything about the land that never changes (biomes, fields, forests,
  // cities, which region is where) is drawn once, from straight above, into
  // three textures (colour, ids, distance to the national border as the map
  // was printed). Each frame then only reads them and adds what does change:
  // who holds each region, borders, highlights, damage, names. This is what
  // keeps the board smooth on a laptop.
  const BW = quality === 'high' ? 4096 : 2048, BH = Math.round(BW * MAP.h / MAP.w);
  const bakeCam = new THREE.OrthographicCamera(-MAP.w / 2, MAP.w / 2, MAP.h / 2, -MAP.h / 2, 1, 400);
  bakeCam.position.set(0, 200, 0); bakeCam.up.set(0, 0, -1); bakeCam.lookAt(0, 0, 0);
  const albRT = new THREE.WebGLRenderTarget(BW, BH, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true });
  const idRT = new THREE.WebGLRenderTarget(BW, BH, { generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: true });
  const ngRT = new THREE.WebGLRenderTarget(BW / 2, BH / 2, { generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: true });
  albRT.texture.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const bakeScene = new THREE.Scene(); bakeScene.add(terrain);
  const oldTM = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
  for (const [mode, rt] of [[1, albRT], [2, idRT], [3, ngRT]]) {
    tUniforms.uBakeMode.value = mode; renderer.setRenderTarget(rt); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(bakeScene, bakeCam);
  }
  renderer.setRenderTarget(null); renderer.toneMapping = oldTM; tUniforms.uBakeMode.value = 0;
  scene.add(terrain);
  tmat.dispose();
  // A small tiling texture of fine grain: up close it gives the ground a
  // surface (soil, scrub, field texture) instead of a smooth painted look.
  const dc = document.createElement('canvas'); dc.width = dc.height = 256;
  const dg = dc.getContext('2d'); const dimg = dg.createImageData(256, 256);
  const tile = (f, x, y, per) => { const u = x / 256, v = y / 256; return f(x, y) * (1 - u) * (1 - v) + f(x - 256, y) * u * (1 - v) + f(x, y - 256) * (1 - u) * v + f(x - 256, y - 256) * u * v; };
  const f1 = (x, y) => fbm(x / 6, y / 6, 3), f2 = (x, y) => fbm(x / 23 + 5, y / 23 + 3, 4), f3 = (x, y) => fbm(x / 2.2 + 9, y / 2.2, 2);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
    const i = (y * 256 + x) * 4;
    dimg.data[i] = Math.max(0, Math.min(255, (tile(f1, x, y) * 0.5 + 0.5) * 255));
    dimg.data[i + 1] = Math.max(0, Math.min(255, (tile(f2, x, y) * 0.5 + 0.5) * 255));
    dimg.data[i + 2] = Math.max(0, Math.min(255, (tile(f3, x, y) * 0.5 + 0.5) * 255));
    dimg.data[i + 3] = 255;
  }
  dg.putImageData(dimg, 0, 0);
  const detTex = new THREE.CanvasTexture(dc); detTex.wrapS = detTex.wrapT = THREE.RepeatWrapping; detTex.anisotropy = 8;
  const rmat = new THREE.MeshStandardMaterial({ roughness: 0.86, metalness: 0.0 });
  Object.assign(tUniforms, { uAlb: { value: albRT.texture }, uIds: { value: idRT.texture }, uNg: { value: ngRT.texture }, uDet: { value: detTex },
    uWar: { value: Array.from({ length: 8 }, () => new THREE.Vector4(-1, -1, 0, 0)) } });
  rmat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, tUniforms);
    s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vW = (modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader = `varying vec3 vW;
      uniform sampler2D uAlb, uIds, uNg, uLabels, uDet; uniform vec4 uWar[8]; float gDet; uniform float uOwner[${NR}]; uniform float uScorch[${NR}]; uniform vec3 uNatCol[8];
      uniform float uHi, uHiAmt, uHeat[8], uTime, uLabelAmt, uCityGlow; uniform vec4 uTense; uniform vec3 uTenseCol;
      float hsh(vec2 p){ return fract(sin(p.x*127.1 + p.y*311.7)*43758.5453); }
      ` + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        float h = vW.y; vec2 P = vW.xz;
        vec2 buv = vec2((P.x + ${(MAP.w / 2).toFixed(1)})/${MAP.w.toFixed(1)}, (${(MAP.h / 2).toFixed(1)} - P.y)/${MAP.h.toFixed(1)});
        vec4 A = texture2D(uAlb, buv); vec4 I = texture2D(uIds, buv);
        vec3 col = A.rgb*A.rgb; float gap = A.a*4.0;
        // fine surface grain, strongest up close
        float camD = distance(cameraPosition, vW);
        float nearK = 1.0 - smoothstep(40.0, 190.0, camD);
        vec3 D1 = texture2D(uDet, P*0.55).rgb, D2 = texture2D(uDet, P*0.13 + 0.37).rgb;
        gDet = (D1.r*0.55 + D1.b*0.25 + D2.g*0.6) * nearK * step(0.0, h);
        if (h >= 0.0) col *= mix(1.0, 0.72 + 0.56*D1.r*D2.g + 0.16*D1.b, 0.75*nearK) * (0.92 + 0.16*D2.r);
        int r1 = int(I.r*23.0+0.5), r2 = int(I.g*23.0+0.5);
        int n1 = int(uOwner[r1]+0.5), n2 = int(uOwner[r2]+0.5);
        vec3 cityLight = vec3(0.0);
        if (h >= 0.0) {
          // paper: the ground keeps its relief and a trace of its own colour
          float L0 = dot(col, vec3(0.299,0.587,0.114));
          col = mix(vec3(0.62,0.56,0.43)*(0.35 + 1.5*L0), col, 0.15);
          // the nation's ink over all its land, deepest in a band along the
          // frontier as it was printed, the way an atlas does it
          float band = 1.0 - smoothstep(0.0, 3.4, texture2D(uNg, buv).r*8.0);
          vec3 tint = uNatCol[n1];
          col = mix(col, mix(col*1.2, tint*(0.26 + 1.3*L0), 0.8), 0.66 + 0.34*band); col *= 1.0 - 0.25*band;
          if (float(n1) == uHi) col = mix(col, col*1.12 + tint*0.10, uHiAmt);
          col = mix(col, col*vec3(0.75,0.45,0.40), uHeat[n1]*0.5);
          // towns are printed dark; their lights only show faintly
          col = mix(col, vec3(0.22,0.16,0.14), I.b*0.45);
          cityLight = vec3(1.0,0.72,0.42) * I.b * uCityGlow * 0.25;
          float sc = uScorch[r1];
          if (sc > 0.0) {
            vec2 cell = floor(P*5.0); float burnt = smoothstep(0.2, 0.7, hsh(floor(P*0.6)) + sc*0.5);
            col = mix(col, vec3(0.10,0.09,0.08)*(0.7+0.6*hsh(floor(P*3.0))), sc*burnt);
            cityLight *= 1.0 - sc;
            cityLight += vec3(1.0,0.35,0.1) * step(0.93, hsh(cell)) * sc * burnt * (0.6+0.4*sin(uTime*3.0+hsh(cell)*20.0));
          }
        }
        vec2 luv = vec2((P.x+100.0)/200.0, (P.y+60.0)/120.0);
        float la = texture2D(uLabels, luv).a * uLabelAmt;
        float lb = texture2D(uLabels, luv + vec2(-0.0006, -0.0010)).a * uLabelAmt;
        if (h >= 0.0) col = mix(col, vec3(0.13,0.10,0.09), la*0.78);
        else col = mix(col, vec3(0.16,0.25,0.30), la*0.55);
        diffuseColor.rgb = col;
      `)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        {
          // bump the normal by the grain, so it catches the sun
          float hd = gDet*0.09;
          vec3 sX = dFdx(-vViewPosition), sY = dFdy(-vViewPosition);
          vec3 R1 = cross(sY, normal), R2 = cross(normal, sX); float det = dot(sX, R1);
          vec3 grad = sign(det)*(dFdx(hd)*R1 + dFdy(hd)*R2);
          normal = normalize(abs(det)*normal - grad);
        }
      `)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += cityLight;
        if (h >= 0.02) {
          float fw = max(fwidth(gap), 0.002);
          if (n1 != n2) {
            float line = 1.0 - smoothstep(0.22, 0.22 + fw*1.5, gap);
            float halo = 1.0 - smoothstep(0.0, 1.6, gap);
            diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.16,0.09,0.08), line*0.88);
            diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*0.82, halo*0.35);
            // on a light map a border under pressure is inked, not lit
            bool tense = (float(n1)==uTense.x && float(n2)==uTense.y) || (float(n1)==uTense.y && float(n2)==uTense.x);
            if (tense) {
              float tk = clamp(line + halo*0.55, 0.0, 1.0) * uTense.z * (0.6 + 0.4*sin(uTime*4.0 - length(P)*0.3));
              diffuseColor.rgb = mix(diffuseColor.rgb, uTenseCol, tk);
              totalEmissiveRadiance += uTenseCol * line * 0.5 * uTense.z;
            }
            // a front line: two nations at war, a red border with marching fire
            float war = 0.0;
            for (int i=0;i<8;i++){ vec4 w = uWar[i]; if ((float(n1)==w.x && float(n2)==w.y) || (float(n1)==w.y && float(n2)==w.x)) war = max(war, w.z); }
            if (war > 0.0) {
              float march = smoothstep(0.35, 0.5, fract((P.x*0.9 - P.y*0.6)*0.45 - uTime*0.35)) * smoothstep(0.95, 0.8, fract((P.x*0.9 - P.y*0.6)*0.45 - uTime*0.35));
              float wide = 1.0 - smoothstep(0.0, 0.7, gap);
              diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(0.55,0.42,0.38), (1.0 - smoothstep(0.0, 2.2, gap))*0.6*war);
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.78,0.06,0.07), clamp(line + wide*march*0.9 + halo*0.25, 0.0, 1.0) * war);
              totalEmissiveRadiance += vec3(1.0,0.22,0.12) * (line*0.5 + wide*march*0.7) * war * (0.85 + 0.15*sin(uTime*7.0 + P.x));
            }
            if (float(n1) == uHi) totalEmissiveRadiance += uNatCol[n1]*halo*0.35*uHiAmt;
          } else {
            float dash = step(0.45, fract((P.x+P.y)*0.55));
            float rline = (1.0 - smoothstep(0.08, 0.08 + fw*1.5, gap)) * dash;
            diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*0.55, rline*0.7);
          }
        }
      `);
  };
  terrain.material = rmat;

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
  const SEA = 2600; waterN.repeat.set(16 * SEA / MAP.w, 16 * SEA / MAP.w);
  const seaMat = new THREE.MeshPhysicalMaterial({
    color: 0x5f8088, roughness: 0.8, metalness: 0.0, transparent: true, opacity: 1, normalMap: waterN, normalScale: new THREE.Vector2(0.03, 0.03),
    clearcoat: 0.0, clearcoatRoughness: 0.12, specularIntensity: 0.7, envMapIntensity: 0.25,
  });
  // Water as a chart prints it: flat tints that step darker with depth, a fine
  // line at each step, and a pale edge along every coast.
  seaMat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, { uIds: tUniforms.uIds, uTime: tUniforms.uTime, uDet: tUniforms.uDet });
    sh.vertexShader = 'varying vec3 vW;\n' + sh.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n vW = (modelMatrix*vec4(transformed,1.0)).xyz;');
    sh.fragmentShader = `varying vec3 vW; uniform sampler2D uIds, uDet; uniform float uTime; float gFoam;
      ${GLSL_NOISE}
      ` + sh.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 P = vW.xz;
        vec2 buv = vec2((P.x + ${(MAP.w / 2).toFixed(1)})/${MAP.w.toFixed(1)}, (${(MAP.h / 2).toFixed(1)} - P.y)/${MAP.h.toFixed(1)});
        float inMap = step(0.0, buv.x)*step(buv.x, 1.0)*step(0.0, buv.y)*step(buv.y, 1.0);
        float hb = (texture2D(uIds, buv).a - 0.5)*10.0;
        float hs = (texture2D(uIds, buv + vec2(0.0015, 0.0)).a + texture2D(uIds, buv - vec2(0.0015, 0.0)).a + texture2D(uIds, buv + vec2(0.0, 0.0025)).a + texture2D(uIds, buv - vec2(0.0, 0.0025)).a - 2.0)*2.5;
        float d = mix(6.0, max(0.0, -mix(hb, hs, 0.6)), inMap);
        float big = fbm3(P*0.012 + vec2(uTime*0.004, 0.0));
        float stp = min(floor(d/0.75), 3.0)/3.0;
        vec3 wc = mix(vec3(0.36,0.54,0.58), vec3(0.12,0.27,0.36), stp);
        wc *= 0.97 + 0.03*big;
        float iso = 1.0 - smoothstep(0.0, 0.05, abs(fract(d/0.75 + 0.5) - 0.5));
        wc = mix(wc, wc*0.86, iso*step(d, 2.4)*inMap);
        // the coast: a pale band (the waves themselves are not printed)
        vec3 dn = texture2D(uDet, P*0.35 + vec2(uTime*0.02, 0.0)).rgb;
        float surf = (1.0 - smoothstep(0.0, 0.16 + 0.1*dn.r, d)) * inMap;
        float waves = smoothstep(0.82, 0.98, sin(d*26.0 - uTime*1.3 + dn.g*4.0)*0.5+0.5) * (1.0 - smoothstep(0.1, 0.75, d)) * smoothstep(0.35, 0.6, dn.b) * inMap;
        gFoam = clamp(surf*0.9 + waves*0.0, 0.0, 1.0);
        diffuseColor.rgb = mix(wc, vec3(0.90,0.90,0.84), gFoam);
        diffuseColor.a = mix(0.62, 0.97, smoothstep(0.0, 1.6, d)) + gFoam*0.3;
      `)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix(roughnessFactor, 0.9, gFoam);');
  };
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(SEA, SEA), seaMat);
  sea.rotation.x = -Math.PI / 2; sea.position.y = 0.0; sea.receiveShadow = true; scene.add(sea);
  // the open ocean floor beyond the mapped seabed
  const deep = new THREE.Mesh(new THREE.PlaneGeometry(SEA, SEA), new THREE.MeshStandardMaterial({ color: new THREE.Color().setRGB(0.17, 0.30, 0.37), roughness: 1 }));
  deep.rotation.x = -Math.PI / 2; deep.position.y = -2.95; scene.add(deep);

  // ---------------- clouds ----------------
  const cloudU = { uCloudT: tUniforms.uCloudT, uCloudAmt: tUniforms.uCloudAmt, uSun: tUniforms.uSun };
  const clouds = new THREE.Mesh(new THREE.PlaneGeometry(MAP.w * 1.8, MAP.h * 1.8), new THREE.ShaderMaterial({
    uniforms: cloudU, transparent: true, depthWrite: false,
    vertexShader: 'varying vec3 vW; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec3 vW; uniform float uCloudT, uCloudAmt; uniform vec3 uSun;
      ${GLSL_NOISE}
      ${CLOUD_GLSL}
      void main(){
        vec2 P = vW.xz; float c = cloudCover(P, uCloudT);
        float lit = 0.78 + 0.22*(c - cloudCover(P + uSun.xz*2.0, uCloudT));
        float edge = smoothstep(${(MAP.w * 0.9).toFixed(1)}, ${(MAP.w * 0.55).toFixed(1)}, abs(P.x)) * smoothstep(${(MAP.h * 0.9).toFixed(1)}, ${(MAP.h * 0.5).toFixed(1)}, abs(P.y));
        float near = smoothstep(25.0, 90.0, distance(cameraPosition, vW));
        gl_FragColor = vec4(vec3(0.93,0.95,0.97)*lit, c*0.82*uCloudAmt*near*edge);
      }`,
  }));
  clouds.rotation.x = -Math.PI / 2; clouds.position.y = CLOUD_Y; clouds.renderOrder = 5; clouds.visible = false; // off: they got in the way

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
  const riverM = new THREE.MeshPhysicalMaterial({ color: 0x4f8697, roughness: 0.15, metalness: 0, clearcoat: 0.6, polygonOffset: true, polygonOffsetFactor: -2 });
  for (const r of RIVERS) {
    const c = new THREE.CatmullRomCurve3(r.map(([x, z]) => new THREE.Vector3(x, 0, z)));
    let pts = c.getSpacedPoints(Math.ceil(c.getLength() * 3)).map((p, i) => { p.x += vnoiseLike(p.z * 0.4) * 0.5; p.z += vnoiseLike(p.x * 0.4 + 7) * 0.5; return p; });
    const cut = pts.findIndex((p) => landField(p.x, p.z) < -0.01); if (cut > 0) pts = pts.slice(0, cut + 1);
    scene.add(ribbon(pts, (u) => 0.12 + u * 0.3, 0.03, riverM));
  }
  // ---------------- post ----------------
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType }));
  composer.addPass(new RenderPass(scene, camera));
  let gtao = null;
  if (false) {
    gtao = new GTAOPass(scene, camera, 1, 1);
    gtao.updateGtaoMaterial({ radius: 0.9, distanceExponent: 1.4, thickness: 1.2, scale: 1.0, samples: 16 });
    gtao.blendIntensity = 0.85;
    composer.addPass(gtao);
  }
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.55, 0.55, 0.92); composer.addPass(bloom);
  // No tilt-shift: blurring the near and far edges is exactly what makes a
  // landscape read as a miniature. The board must read as real land.
  const tsH = new ShaderPass(TiltShift), tsV = new ShaderPass(TiltShift);
  tsV.uniforms.uDir.value.set(0, 1);
  const grade = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, uCrisis: { value: 0 }, uFlash: { value: 0 }, uGrainT: { value: 0 },
      // the opening and the close (src/ceremony.js): a band of light across the screen, a tint, a fade, a loss of colour
      uReveal: { value: -1 }, uTint: { value: new THREE.Vector3(1, 1, 1) }, uTintAmt: { value: 0 }, uDesat: { value: 0 }, uFade: { value: 0 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uCrisis, uFlash, uGrainT, uReveal, uTintAmt, uDesat, uFade; uniform vec3 uTint; varying vec2 vUv;
      float hh(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
      void main(){ vec4 c = texture2D(tDiffuse, vUv);
        // the lamp over the map: light falls off toward the corners
        float v = smoothstep(0.95, 0.25, length((vUv-0.5)*vec2(1.0,0.85))); c.rgb *= mix(0.42, 1.0, v);
        // warm paper, a touch of contrast, a little grain
        c.rgb *= vec3(1.03,1.0,0.93);
        c.rgb = 0.18*pow(max(c.rgb, vec3(0.0))/0.18, vec3(1.05));
        float l2 = dot(c.rgb, vec3(0.2126,0.7152,0.0722)); c.rgb = mix(vec3(l2), c.rgb, 0.98);
        c.rgb += (hh(vUv*1000.0 + uGrainT) - 0.5)*0.025;
        c.rgb = mix(c.rgb, c.rgb*vec3(1.12,0.86,0.78), uCrisis*0.6);
        // the close: the outcome's light over the whole picture
        float l3 = dot(c.rgb, vec3(0.2126,0.7152,0.0722));
        c.rgb = mix(c.rgb, vec3(l3), uDesat);
        c.rgb = mix(c.rgb, c.rgb*uTint, uTintAmt);
        c.rgb = mix(c.rgb, vec3(0.039,0.074,0.098), uFade);
        // the opening: dark until a band of light crosses from west to east; just behind its edge the map is overexposed
        if (uReveal > -0.5) {
          float s = vUv.x*0.85 + (1.0-vUv.y)*0.15;
          float lit = 1.0 - smoothstep(uReveal-0.22, uReveal, s);
          float hot = smoothstep(uReveal-0.3, uReveal, s) * lit;
          c.rgb *= mix(0.05, 1.0, lit) * (1.0 + hot*0.45);
          float d = s - uReveal;
          c.rgb += vec3(1.0,0.86,0.32) * (exp(-d*d/0.00006)*0.85 + exp(-d*d/0.004)*0.16);
        }
        c.rgb = mix(c.rgb, vec3(1.6,1.5,1.35), uFlash*0.85);
        gl_FragColor = c; }`,
  });
  composer.addPass(grade);
  composer.addPass(new OutputPass());
  if (quality === 'high') composer.addPass(new SMAAPass(1, 1));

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
