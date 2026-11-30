import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { geoContains } from 'd3-geo';
import GEO from '../geo.json';

const OPT = { glow: true, motion: !matchMedia('(prefers-reduced-motion: reduce)').matches, speed: 1, borders: true, clouds: true };
const $ = id => document.getElementById(id);
const canvas = $('scene');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
const scene = new THREE.Scene(); const FOG = new THREE.Color('#080807'); scene.background = FOG; scene.fog = new THREE.FogExp2(FOG, 0.055);
const camera = new THREE.PerspectiveCamera(38, 1, 0.02, 80);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
const pickOf = arr => arr[Math.floor(Math.random() * arr.length)];
const ease = (cur, target, k, dt) => cur + (target - cur) * (1 - Math.exp(-k * dt));

/* ================= The hall ================= */
const hall = new THREE.Group(); scene.add(hall);
const FLOOR_Y = -1.75;
{
  const floor = new THREE.Mesh(new THREE.CircleGeometry(30, 96), new THREE.MeshStandardMaterial({ color: '#0c0b09', metalness: 0.85, roughness: 0.38 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = FLOOR_Y; hall.add(floor);
}
function dashedRing(radius, dashes, fill, color, opacity) {
  const pos = [];
  for (let i = 0; i < dashes; i++) {
    const a0 = (i / dashes) * Math.PI * 2, a1 = a0 + (Math.PI * 2 / dashes) * fill, steps = 6;
    for (let s = 0; s < steps; s++) { const a = a0 + (a1 - a0) * s / steps, b = a0 + (a1 - a0) * (s + 1) / steps; pos.push(Math.cos(a) * radius, 0, Math.sin(a) * radius, Math.cos(b) * radius, 0, Math.sin(b) * radius); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false }));
}
const strips = [];
[[1.5, 48, 0.7, '#f5e61b', 0.9, 0.05], [2.4, 20, 0.45, '#a89a78', 0.55, -0.11], [3.3, 64, 0.5, '#f5e61b', 0.4, 0.07], [4.6, 30, 0.6, '#a89a78', 0.35, -0.045], [6.2, 90, 0.5, '#f5e61b', 0.28, 0.03], [8.4, 44, 0.65, '#a89a78', 0.22, -0.02]]
  .forEach(([r, n, f, col, op, sp]) => { const s = dashedRing(r, n, f, col, op); s.position.y = FLOOR_Y + 0.01; s.userData.sp = sp; hall.add(s); strips.push(s); });
{
  const pos = []; for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; pos.push(Math.cos(a) * 1.5, 0, Math.sin(a) * 1.5, Math.cos(a) * 26, 0, Math.sin(a) * 26); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#2a271f', transparent: true, opacity: 0.8 })); l.position.y = FLOOR_Y + 0.008; hall.add(l);
  const ribG = new THREE.BoxGeometry(0.9, 22, 0.5), ledG = new THREE.BoxGeometry(0.05, 22, 0.02);
  const ribM = new THREE.MeshStandardMaterial({ color: '#11100d', metalness: 0.9, roughness: 0.5 });
  const mk = (count, radius, ledCol, ledOp) => {
    const ribs = new THREE.InstancedMesh(ribG, ribM, count), leds = new THREE.InstancedMesh(ledG, new THREE.MeshBasicMaterial({ color: ledCol, transparent: true, opacity: ledOp }), count), d = new THREE.Object3D();
    for (let i = 0; i < count; i++) {
      const a = (i + 0.5) / count * Math.PI * 2;
      d.position.set(Math.cos(a) * radius, FLOOR_Y + 11, Math.sin(a) * radius); d.rotation.y = -a + Math.PI / 2; d.updateMatrix(); ribs.setMatrixAt(i, d.matrix);
      d.position.set(Math.cos(a) * (radius - 0.27), FLOOR_Y + 11, Math.sin(a) * (radius - 0.27)); d.updateMatrix(); leds.setMatrixAt(i, d.matrix);
    }
    hall.add(ribs, leds);
  };
  mk(26, 11, '#f5e61b', 0.55); mk(40, 17, '#a89a78', 0.35);
  [1.2, 4.4, 7.6].forEach((y, k) => { const t = new THREE.Mesh(new THREE.TorusGeometry(11.2, 0.06, 6, 120), new THREE.MeshBasicMaterial({ color: k === 1 ? '#a89a78' : '#f5e61b', transparent: true, opacity: 0.22 })); t.rotation.x = Math.PI / 2; t.position.y = FLOOR_Y + y; hall.add(t); });
  const pedestal = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.7, 0.34, 48), new THREE.MeshStandardMaterial({ color: '#151410', metalness: 0.9, roughness: 0.35 })); pedestal.position.y = FLOOR_Y + 0.17; hall.add(pedestal);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.36, 48), new THREE.MeshBasicMaterial({ color: '#cdbb8e' })); lens.rotation.x = -Math.PI / 2; lens.position.y = FLOOR_Y + 0.345; hall.add(lens); hall.userData.lens = lens;
}
const coneMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: { uTime: { value: 0 }, uAmt: { value: 1 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `varying vec2 vUv; uniform float uTime,uAmt; void main(){ float h=vUv.y; float streak=0.55+0.45*sin(vUv.x*140.0+sin(uTime*0.7+vUv.x*9.0)*2.0);
    float a=(1.0-h)*(1.0-h)*0.16*streak+0.02*(1.0-h); gl_FragColor=vec4(0.45,0.92,0.85,a*uAmt); }`,
});
const cone = new THREE.Mesh(new THREE.CylinderGeometry(1.02, 0.34, 1.4, 64, 1, true), coneMat); cone.position.y = FLOOR_Y + 1.05; hall.add(cone);
scene.add(new THREE.HemisphereLight('#8c8468', '#070706', 0.55));
const glow = new THREE.PointLight('#7fb6e6', 12, 30, 1.8); glow.position.set(0, 0.2, 0); scene.add(glow);
const warm = new THREE.PointLight('#f5e61b', 40, 40, 1.6); warm.position.set(0, 9, 0); scene.add(warm);

/* ================= The Earth ================= */
const globe = new THREE.Group(); scene.add(globe);
const ll = (lat, lon, r = 1) => { const phi = (90 - lat) * Math.PI / 180, th = (lon + 180) * Math.PI / 180; return V3(-r * Math.sin(phi) * Math.cos(th), r * Math.cos(phi), r * Math.sin(phi) * Math.sin(th)); };
const toLL = v => { const n = v.clone().normalize(); return [Math.atan2(-n.z, n.x) * 180 / Math.PI, Math.asin(n.y) * 180 / Math.PI]; };
const NC = GEO.countries.length;
const TYPES = {
  war: { label: 'War', color: '#ff2b4e' }, riots: { label: 'Riots', color: '#e4631b' }, prosperity: { label: 'Prosperity', color: '#ffd166' },
  advancement: { label: 'Advancement', color: '#29f08a' }, poverty: { label: 'Poverty', color: '#8fa3b8' }, accord: { label: 'Accord', color: '#b0a4ff' },
  trade: { label: 'Trade', color: '#7fd0ff' }, migration: { label: 'Migration', color: '#e6edf5' }, epidemic: { label: 'Epidemic', color: '#b6e05a' },
  disaster: { label: 'Disaster', color: '#d9a066' }, coup: { label: 'Coup', color: '#ff5fa2' }, institution: { label: 'New institution', color: '#c9b8ff' },
  decision: { label: 'Decision', color: '#f5e61b', hidden: true, dur: 6 }, recession: { label: 'World recession', color: '#8fa3b8', hidden: true, dur: 13 }, warming: { label: 'Warming', color: '#ff6a3d', hidden: true, dur: 13 },
  peace: { label: 'Fighting ends', color: '#dfe6ff', hidden: true, dur: 13 }, default: { label: 'Default', color: '#c3ccd8', hidden: true, dur: 13 },
};
Object.values(TYPES).forEach(t => { t.c = new THREE.Color(t.color); });
const AMBER = new THREE.Color('#e6d3a8');
const sunDir = V3(-0.64, 0.46, 0.6).normalize();
// The Mediterranean has its own layer at 60 pixels per degree: u0, v0, u1, v1 of its box on the globe's map.
const MEDBOX = new THREE.Vector4((-13 + 180) / 360, (24 + 90) / 180, (45 + 180) / 360, (50 + 90) / 180);
const NOISE3 = `float h3(vec3 p){ p=fract(p*0.3183099+0.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
    return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float seen(float f,float px){ return 1.0-smoothstep(0.15/f,0.5/f,px); }`;
const earthU = {
  uLand: { value: null }, uSea: { value: null }, uPack: { value: null }, uNrm: { value: null }, uCloud: { value: null }, uMedA: { value: null }, uMedB: { value: null }, uMed: { value: MEDBOX },
  uDisp: { value: 0.001 }, uSun: { value: sunDir }, uAmbient: { value: 0.1 }, uDim: { value: 1 }, uReady: { value: 0 }, uTime: { value: 0 }, uCloudAmt: { value: 0 }, uCloudU: { value: 0 },
  uStain: { value: new THREE.Vector4(0, 1, 0, 1) }, uStainCol: { value: new THREE.Vector4(0, 0, 0, 0) }, uHeat: { value: new THREE.Vector2(-1, 0) }, uSweep: { value: new THREE.Vector2(0, 0) },
  uC: { value: GEO.countries.map(() => new THREE.Vector4()) }, uL: { value: GEO.countries.map(() => 1) }, uT: { value: GEO.countries.map(() => new THREE.Vector4()) },
};
const earth = new THREE.Mesh(new THREE.SphereGeometry(1, 320, 200), new THREE.ShaderMaterial({
  uniforms: earthU,
  vertexShader: `uniform sampler2D uPack; uniform float uDisp; varying vec2 vUv; varying vec3 vN; varying vec3 vO; varying vec3 vW; varying vec3 vE; varying vec3 vNo;
    void main(){ vUv=uv; vec3 O=normalize(position); vO=O; float h=texture2D(uPack,uv).b; vec3 pos=position*(1.0+h*uDisp); mat3 R=mat3(modelMatrix); vN=normalize(R*O);
      vec3 E=normalize(vec3(O.z,0.0001,-O.x)); vE=normalize(R*E); vNo=normalize(R*cross(O,E)); vec4 w=modelMatrix*vec4(pos,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `#define NC ${NC}
    uniform sampler2D uLand,uSea,uPack,uNrm,uCloud,uMedA,uMedB; uniform vec4 uMed; uniform vec3 uSun; uniform float uAmbient,uReady,uDim,uTime,uCloudAmt,uCloudU; uniform vec4 uStain,uStainCol; uniform vec2 uHeat,uSweep; uniform vec4 uC[NC]; uniform float uL[NC]; uniform vec4 uT[NC];
    varying vec2 vUv; varying vec3 vN; varying vec3 vO; varying vec3 vW; varying vec3 vE; varying vec3 vNo;
    const vec2 GS=vec2(4096.0,2048.0), MS=vec2(3480.0,1560.0);
    ${NOISE3}
    vec4 cubicW(float v){ vec4 n=vec4(1.0,2.0,3.0,4.0)-v; vec4 s=n*n*n; float x=s.x; float y=s.y-4.0*s.x; float z=s.z-4.0*s.y+6.0*s.x; float w=6.0-x-y-z; return vec4(x,y,z,w)/6.0; }
    // smooth (bicubic) sampling: a distance field read this way gives a coast that stays a clean curve at any zoom
    vec4 texBi(sampler2D t,vec2 uv,vec2 sz,vec2 dx,vec2 dy){ vec2 st=uv*sz-0.5; vec2 f=fract(st); st-=f; vec4 xc=cubicW(f.x),yc=cubicW(f.y); vec4 c=st.xxyy+vec2(-0.5,1.5).xyxy; vec4 s=vec4(xc.xz+xc.yw,yc.xz+yc.yw); vec4 off=(c+vec4(xc.yw,yc.yw)/s)/sz.xxyy;
      float sx=s.x/(s.x+s.y), sy=s.z/(s.z+s.w); return mix(mix(textureGrad(t,off.yw,dx,dy),textureGrad(t,off.xw,dx,dy),sx),mix(textureGrad(t,off.yz,dx,dy),textureGrad(t,off.xz,dx,dy),sx),sy); }
    float aa(float x){ return clamp(x/max(fwidth(x),1e-6)+0.5,0.0,1.0); }
    void main(){ vec3 Ns=normalize(vN); vec3 V=normalize(cameraPosition-vW); vec3 O=normalize(vO); float px=length(fwidth(O));
      vec2 dx=dFdx(vUv), dy=dFdy(vUv); vec2 mk=1.0/(uMed.zw-uMed.xy); vec2 muv=(vUv-uMed.xy)*mk; vec2 me=min(muv,1.0-muv); float wM=smoothstep(0.0,0.04,min(me.x,me.y));
      vec4 pk=texBi(uPack,vUv,GS,dx,dy); vec4 mb=texBi(uMedB,clamp(muv,0.0,1.0),MS,dx*mk,dy*mk);
      float sd=mix((pk.r-0.5)*16.0/11.378,(mb.r-0.5)*24.0/60.0,wM);                      // degrees from the coast, positive on land
      float land=aa(sd), water=1.0-land;
      // land: the satellite picture, with the regional layer where the match is played, and grain that appears as the camera nears
      vec3 alb=mix(texture2D(uLand,vUv).rgb,texture2D(uMedA,clamp(muv,0.0,1.0)).rgb,wM);
      float grain=(n3(O*400.0)-0.5)*0.5*seen(400.0,px)+(n3(O*1100.0+7.0)-0.5)*0.3*seen(1100.0,px)+(n3(O*3000.0+3.0)-0.5)*0.2*seen(3000.0,px);
      alb*=1.0+grain*0.3; alb=mix(vec3(dot(alb,vec3(0.3,0.59,0.11))),alb,1.12)*vec3(1.04,1.0,0.94);
      vec2 n2=mix((texture2D(uNrm,vUv).xy*2.0-1.0)*0.9,mb.gb*2.0-1.0,wM); vec3 nm=vec3(n2,sqrt(max(1.0-dot(n2,n2),0.04)));
      vec3 Nl=normalize(nm.x*normalize(vE)+nm.y*normalize(vNo)+nm.z*Ns);
      // sea: the broad colour of the real sea, lighter shallows, moving ripples
      float shal=smoothstep(-0.18,0.0,sd); vec3 sea=texture2D(uSea,vUv).rgb; sea=mix(vec3(dot(sea,vec3(0.3,0.59,0.11))),sea,0.9)*0.72+vec3(0.0,0.035,0.04)*shal*shal;
      vec3 wv=vec3(n3(O*260.0+vec3(uTime*0.05,0.0,0.0)),n3(O*260.0+vec3(5.0,uTime*0.04,2.0)),n3(O*260.0+vec3(1.0,7.0,uTime*0.05)))-0.5; vec3 Nw=normalize(Ns+wv*0.05*seen(260.0,px));
      vec3 N=normalize(mix(Nl,Nw,water)); float lum=dot(alb,vec3(0.3,0.59,0.11));
      float lightMul=1.0; vec3 tint=vec3(0.0); float inf=0.0;
      for(int i=0;i<NC;i++){ float d=dot(O,uC[i].xyz); float w=smoothstep(uC[i].w,mix(uC[i].w,1.0,0.55),d)*(1.0-water*0.85);
        lightMul=mix(lightMul,uL[i],w); tint+=uT[i].rgb*uT[i].a*w; inf=max(inf,w*abs(1.0-min(uL[i],1.0))); }
      float ndl=dot(Ns,uSun), day=smoothstep(-0.10,0.24,ndl), diff=max(dot(N,uSun),0.0)*smoothstep(-0.05,0.12,ndl);
      float cl=texture2D(uCloud,vUv+vec2(uCloudU,0.0)).r*uCloudAmt; float sunAmt=diff*(1.0-0.5*smoothstep(0.25,0.8,cl));
      vec3 sunC=mix(vec3(1.0,0.55,0.3),vec3(1.0,0.95,0.86),smoothstep(0.0,0.13,ndl))*2.5; vec3 sky=vec3(0.36,0.52,0.86);
      vec3 base=mix(alb,sea,water);
      vec3 lit=base*(sunC*sunAmt+sky*(uAmbient*0.35+0.22*day))*uDim*mix(1.0,clamp(lightMul,0.45,1.35),1.0-water); lit=mix(lit,vec3(dot(lit,vec3(0.3,0.59,0.11)))*0.6,inf*0.8);
      float sn=fract(sin(dot(floor(O*260.0),vec3(12.9,78.2,37.7)))*43758.5); float sr=1.0-uStain.w;
      float sw=smoothstep(uStain.w,uStain.w+sr*0.3+0.0000005,dot(O,uStain.xyz)+(sn-0.5)*sr*0.5)*(1.0-water)*uStainCol.a;
      lit=mix(lit,uStainCol.rgb*(0.3+lum),sw*0.8);
      float hw=(1.0-smoothstep(uHeat.x-0.1,uHeat.x+0.1,O.y))*uHeat.y*(1.0-water*0.6);
      lit=mix(lit,lit*vec3(1.55,0.72,0.42)+vec3(0.10,0.02,0.0),hw*0.6);
      float dk=smoothstep(uSweep.x,uSweep.x-0.03,vUv.x)*smoothstep(0.40,0.44,vUv.x)*uSweep.y; float sb=exp(-pow((vUv.x-uSweep.x)/0.006,2.0))*uSweep.y;
      lit=lit*(1.0-0.5*dk)+vec3(0.55,0.65,0.8)*sb*0.5;
      // the sun on the water, and the sky it mirrors towards the edge of the disc
      vec3 Hh=normalize(uSun+V); float nh=max(dot(Nw,Hh),0.0); float ndv=max(dot(Ns,V),0.0); float fres=0.02+0.98*pow(1.0-ndv,5.0);
      vec3 spec=(vec3(1.0,0.93,0.8)*(pow(nh,600.0)*0.8+pow(nh,60.0)*0.015)*smoothstep(0.0,0.2,ndl)+sky*fres*0.5*day)*water*uDim*(1.0-0.6*cl);
      // cities at night, in the shade of the planet
      float nl=texture2D(uPack,vUv).g; vec3 lights=vec3(1.0,0.74,0.42)*pow(nl,1.5)*3.2*(1.0-day)*(0.3+0.7*land)*clamp(lightMul,0.2,1.4);
      // air: a blue veil that thickens towards the limb, warm where day turns to night
      float fr=pow(1.0-ndv,2.6); vec3 air=vec3(0.30,0.52,1.0)*smoothstep(-0.12,0.22,ndl)+vec3(1.0,0.42,0.16)*exp(-pow((ndl-0.01)/0.06,2.0))*0.35;
      vec3 col=lit+spec+lights+tint*(0.10+0.4*lum); col=mix(col,air*1.3,fr*0.4)+air*fr*0.16;
      gl_FragColor=vec4(mix(vec3(0.01,0.02,0.03),col,uReady),1.0); }`,
}));
globe.add(earth);
const fx = new THREE.Group(); fx.scale.setScalar(1.003); globe.add(fx);
const cloudU = { uMap: { value: null }, uSun: { value: sunDir }, uAmt: { value: 0 }, uOff: { value: 0 } };
const clouds = new THREE.Mesh(new THREE.SphereGeometry(1.009, 128, 96), new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, uniforms: cloudU,
  vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vO; varying vec3 vW; void main(){ vUv=uv; vO=normalize(position); vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform sampler2D uMap; uniform vec3 uSun; uniform float uAmt,uOff; varying vec2 vUv; varying vec3 vN; varying vec3 vO; varying vec3 vW;
    ${NOISE3}
    void main(){ vec3 N=normalize(vN); float px=length(fwidth(vO)); float c=texture2D(uMap,vUv+vec2(uOff,0.0)).r;
      float n=(n3(vO*150.0)-0.5)*seen(150.0,px)+(n3(vO*480.0)-0.5)*0.6*seen(480.0,px); float a=smoothstep(0.10,0.86,c+n*0.22*smoothstep(0.05,0.5,c));
      float ndl=dot(N,uSun); vec3 sunC=mix(vec3(1.0,0.5,0.26),vec3(1.0,0.97,0.93),smoothstep(0.0,0.3,ndl));
      vec3 col=sunC*(1.5*max(ndl,0.0)*(0.72+0.28*c))+vec3(0.36,0.5,0.8)*0.2*smoothstep(-0.1,0.2,ndl);
      gl_FragColor=vec4(col,a*0.82*uAmt); }`,
}));
globe.add(clouds);
const rim = new THREE.Mesh(new THREE.SphereGeometry(1.13, 64, 48), new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.BackSide, uniforms: { uSun: { value: sunDir } },
  vertexShader: `varying vec3 vN; varying vec3 vV; varying vec3 vWN; void main(){ vec4 mv=modelViewMatrix*vec4(position,1.0); vN=normalize(normalMatrix*normal); vWN=normalize(mat3(modelMatrix)*normal); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform vec3 uSun; varying vec3 vN; varying vec3 vV; varying vec3 vWN; void main(){ float d=abs(dot(vN,vV)); float a=pow(clamp(d/0.47,0.0,1.0),4.0);
    float s=0.12+0.88*smoothstep(-0.35,0.45,dot(vWN,uSun)); gl_FragColor=vec4(0.28,0.55,1.0,a*0.6*s); }`,
}));
scene.add(rim);

// borders: lines on the surface. Where a border runs along a coast the line is dropped, because the globe draws its own coast.
function borderMat(color, opacity) {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uColor: { value: new THREE.Color(color) }, uOpacity: { value: opacity }, uPack: earthU.uPack, uMedB: earthU.uMedB, uMed: earthU.uMed },
    vertexShader: `varying vec3 vO; void main(){ vO=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform sampler2D uPack,uMedB; uniform vec4 uMed; uniform vec3 uColor; uniform float uOpacity; varying vec3 vO;
      void main(){ vec3 O=normalize(vO); vec2 uv=vec2(atan(O.z,-O.x)/6.2831853,asin(clamp(O.y,-1.0,1.0))/3.14159265+0.5); uv.x=fract(uv.x);
        vec2 muv=(uv-uMed.xy)/(uMed.zw-uMed.xy); vec2 me=min(muv,1.0-muv); float wM=smoothstep(0.0,0.04,min(me.x,me.y));
        float sd=mix((textureLod(uPack,uv,0.0).r-0.5)*16.0/11.378,(textureLod(uMedB,clamp(muv,0.0,1.0),0.0).r-0.5)*24.0/60.0,wM);
        gl_FragColor=vec4(uColor,uOpacity*smoothstep(0.09,0.2,sd)); }` });
  m.color = m.uniforms.uColor.value; m.opacity = opacity; return m;
}
function borderLines(g, color, opacity) { const m = borderMat(color, opacity), l = new THREE.LineSegments(g, m); l.onBeforeRender = () => { m.uniforms.uOpacity.value = m.opacity; }; return l; }
function ringsToSegments(rings, r) { const out = []; rings.forEach(ring => { for (let i = 0; i < ring.length - 1; i++) { const a = ll(ring[i][1], ring[i][0], r), b = ll(ring[i + 1][1], ring[i + 1][0], r); out.push(a.x, a.y, a.z, b.x, b.y, b.z); } }); return out; }
const worldBorders = (() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(ringsToSegments(GEO.world, 1.0015), 3)); return borderLines(g, '#f1e6c8', 0.15); })();
fx.add(worldBorders);
const countries = GEO.countries.map((c, i) => {
  const geom = { type: 'MultiPolygon', coordinates: c.polys };
  const dir = ll(c.c[1], c.c[0]).normalize();
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(ringsToSegments(c.polys.flat(), 1.0025), 3));
  const line = borderLines(g, AMBER, 0.85); fx.add(line);
  const pts = []; for (let k = 0; k < c.pts.length; k += 2) pts.push(ll(c.pts[k], c.pts[k + 1]).normalize());
  let guard = 0; const span = c.rad * 180 / Math.PI;
  while (pts.length < 40 && guard++ < 4000) { const lon = c.c[0] + rnd(-span, span) / Math.cos(c.c[1] * Math.PI / 180), lat = c.c[1] + rnd(-span, span); if (geoContains(geom, [lon, lat])) pts.push(ll(lat, lon).normalize()); }
  if (!pts.length) pts.push(dir.clone());
  const big = c.polys.map(p => p[0]).sort((a, b) => b.length - a.length)[0]; const stepB = Math.max(1, Math.floor(big.length / 160)); const edge = []; for (let k = 0; k < big.length; k += stepB) edge.push(ll(big[k][1], big[k][0]).normalize());
  earthU.uC.value[i].set(dir.x, dir.y, dir.z, Math.cos(Math.max(c.rad, 0.02) * 1.25));
  return { i, edge, iso: null, id: c.id, name: c.name, lon: c.c[0], lat: c.c[1], rad: c.rad, dir, geom, line, pts, nbIds: c.nb, light: 1, lightT: 1, tint: new THREE.Color(0, 0, 0), tintA: 0, tintAT: 0, col: AMBER.clone(), colT: AMBER.clone(), pulse: 0, flick: 0, last: null, log: [], base: 1 };
});
countries.forEach(c => { c.nb = c.nbIds.map(id => countries.find(x => x.id === id)).filter(Boolean); if (!c.nb.length) c.nb = [countries.filter(x => x !== c).sort((a, b) => a.dir.angleTo(c.dir) - b.dir.angleTo(c.dir))[0]]; });
countries.sort((a, b) => a.name.localeCompare(b.name));

// skyline: bars whose height follows each country's good life-years
const BAR_N = 22, UPZ = V3(0, 0, 1), UPY = V3(0, 1, 0);
const barGeo = new THREE.BoxGeometry(1, 1, 1); barGeo.translate(0, 0, 0.5);
const bars = new THREE.InstancedMesh(barGeo, new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.95 }), countries.length * BAR_N); bars.frustumCulled = false; bars.visible = false; fx.add(bars);   // hidden on the realistic Earth: from above the bars read as stray dashes
countries.forEach((c, ci) => {
  c.barAt = ci * BAR_N; c.unit = THREE.MathUtils.clamp(c.rad * 0.17, 0.003, 0.02); c.level = 0.8; c.barK = 1; c.barC = AMBER.clone(); c.barCT = AMBER.clone();
  const w = THREE.MathUtils.clamp(c.rad * 0.028, 0.0006, 0.004), n = Math.min(BAR_N, c.pts.length), order = c.pts.slice().sort(() => Math.random() - 0.5);
  c.bars = Array.from({ length: BAR_N }, (_, j) => { const p = order[j % n]; return { p, q: new THREE.Quaternion().setFromUnitVectors(UPZ, p), k: rnd(0.4, 1.25), h: 0, m: 1, mT: 1, w: j < n ? w : 0, d: p.angleTo(c.dir), dark: 0, darkT: 0 }; });
});
const _m4 = new THREE.Matrix4(), _sc = V3(), _ps = V3(), _bc = new THREE.Color();
function updateBars(dt) {
  for (const c of countries) { c.barC.lerp(c.barCT, 1 - Math.exp(-3 * dt)); const ev = S.ev; c.focus = ease(c.focus ?? 1, ev && !ev.global && ev.A !== c && ev.B !== c && !(ev.m && ev.m.includes(c)) ? 0.22 : 1, 3, dt);
    for (let j = 0; j < BAR_N; j++) { const b = c.bars[j]; b.m = ease(b.m, b.mT, 5, dt); b.dark = ease(b.dark, b.darkT, 4, dt); b.h = ease(b.h, c.unit * b.k * c.level * c.barK * b.m * S.boot * (0.35 + 0.65 * c.focus), 4, dt);
      _m4.compose(_ps.copy(b.p).multiplyScalar(1.002), b.q, _sc.set(b.w, b.w, Math.max(b.h, 1e-6))); bars.setMatrixAt(c.barAt + j, _m4);
      bars.setColorAt(c.barAt + j, _bc.copy(c.barC).multiplyScalar((0.5 + 0.4 * b.k) * (1 - b.dark * 0.8) * (0.25 + 0.75 * c.focus))); } }
  bars.instanceMatrix.needsUpdate = true; if (bars.instanceColor) bars.instanceColor.needsUpdate = true;
}
const barTop = b => b.p.clone().multiplyScalar(1.003 + b.h);

/* ================= Effects ================= */
const MAXP = 7000; const pPos = new Float32Array(MAXP * 3), pCol = new Float32Array(MAXP * 3), pSize = new Float32Array(MAXP);
const pGeo = new THREE.BufferGeometry(); pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3)); pGeo.setAttribute('aColor', new THREE.BufferAttribute(pCol, 3)); pGeo.setAttribute('aSize', new THREE.BufferAttribute(pSize, 1));
const pMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uPx: { value: 3 } },
  vertexShader: `attribute vec3 aColor; attribute float aSize; uniform float uPx; varying vec3 vC; void main(){ vC=aColor; gl_PointSize=aSize*uPx; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `varying vec3 vC; void main(){ float r=length(gl_PointCoord-0.5); float a=smoothstep(0.5,0.0,r); gl_FragColor=vec4(vC*a*a*1.8,1.0); }`,
});
const pMesh = new THREE.Points(pGeo, pMat); pMesh.frustumCulled = false; fx.add(pMesh);
let parts = [], shots = [];
function emit(pos, vel, life, color, size, o = {}) { if (parts.length >= MAXP) return; parts.push({ p: pos.clone(), v: vel ? vel.clone() : V3(0, 0, 0), age: 0, life, c: color, s: size, drag: o.drag || 0, s1: o.s1 ?? size, c1: o.c1 || color, tw: o.tw || 0, inn: o.inn ?? 0.08 }); }
function tangent(n) { const t = V3(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)); t.addScaledVector(n, -t.dot(n)); return t.normalize(); }
const slerp = (a, b, u) => { const ang = a.angleTo(b); if (ang < 1e-4) return a.clone(); const s = Math.sin(ang); return a.clone().multiplyScalar(Math.sin((1 - u) * ang) / s).addScaledVector(b, Math.sin(u * ang) / s); };
function shoot(a, b, o) { shots.push({ a, b, t: 0, dur: o.dur, h: o.h, color: o.color, trail: o.trail ?? 0.6, size: o.size ?? 1.6, head: o.head ?? 3, onHit: o.onHit, rise: o.rise || 0 }); }
const ringPool = Array.from({ length: 14 }, () => { const m = new THREE.Mesh(new THREE.RingGeometry(0.93, 1, 72), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false })); m.visible = false; fx.add(m); return { m, t: 0, life: 0 }; });
const UP = V3(0, 0, 1);
function ring(dir, size, life, color, alt = 1.004) { const r = ringPool.find(x => !x.m.visible) || ringPool[0]; r.m.visible = true; r.t = 0; r.life = life; r.size = size; r.m.material.color.copy(color); r.m.quaternion.setFromUnitVectors(UP, dir); r.m.position.copy(dir).multiplyScalar(alt); }
const WHITE = new THREE.Color(1, 0.95, 0.8);
function burst(dir, color, n, speed, size = 1.6) { for (let i = 0; i < n; i++) { const v = tangent(dir).multiplyScalar(rnd(0.3, 1) * speed).addScaledVector(dir, rnd(0, speed * 0.8)); emit(dir.clone().multiplyScalar(1.006), v, rnd(0.35, 0.8), color, size, { drag: 2.5, s1: 0.4 }); } }
function flash(dir, color, size = 7) { emit(dir.clone().multiplyScalar(1.008), null, 0.32, WHITE, size, { s1: size * 1.8, c1: color, inn: 0.02 }); }

// smoke: dark, normal-blended, grows as it rises
const MAXS = 2500, sPos = new Float32Array(MAXS * 3), sCol = new Float32Array(MAXS * 4), sSize = new Float32Array(MAXS); let smokes = [];
const sGeo = new THREE.BufferGeometry(); sGeo.setAttribute('position', new THREE.BufferAttribute(sPos, 3)); sGeo.setAttribute('aColor', new THREE.BufferAttribute(sCol, 4)); sGeo.setAttribute('aSize', new THREE.BufferAttribute(sSize, 1));
const sMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uPx: { value: 3 } },
  vertexShader: `attribute vec4 aColor; attribute float aSize; uniform float uPx; varying vec4 vC; void main(){ vC=aColor; gl_PointSize=aSize*uPx; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `varying vec4 vC; void main(){ float r=length(gl_PointCoord-0.5); gl_FragColor=vec4(vC.rgb,smoothstep(0.5,0.12,r)*vC.a); }` });
const sMesh = new THREE.Points(sGeo, sMat); sMesh.frustumCulled = false; fx.add(sMesh);
function smoke(pos, vel, life, size, shade = 0.07, alpha = 0.5) { if (smokes.length < MAXS) smokes.push({ p: pos.clone(), v: vel.clone(), age: 0, life, s: size, shade, alpha }); }
function plume(p, scale, wind, dust) { smoke(p.clone().multiplyScalar(1.004).addScaledVector(tangent(p), rnd(scale * 0.1)), p.clone().multiplyScalar(scale * rnd(0.25, 0.5)).addScaledVector(wind, scale * 0.18), rnd(1.6, 2.8), rnd(2.2, 3.6), dust ? 0.32 : rnd(0.04, 0.1), dust ? 0.3 : 0.5); }
// blast domes
const domePool = Array.from({ length: 10 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); m.visible = false; fx.add(m); return { m, t: 0, life: 1, size: 1 }; });
function dome(dir, size, life, color) { const d = domePool.find(x => !x.m.visible) || domePool[0]; d.m.visible = true; d.t = 0; d.life = life; d.size = size; d.m.material.color.copy(color); d.m.quaternion.setFromUnitVectors(UPY, dir); d.m.position.copy(dir).multiplyScalar(1.002); }
// lines that draw themselves: cracks and fronts
const LN = 48; const linePool = Array.from({ length: 14 }, () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(LN * 3), 3)); const m = new THREE.Line(g, new THREE.LineBasicMaterial({ transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); m.visible = false; m.frustumCulled = false; fx.add(m); return { m, t: 0, life: 0, grow: 1, n: 0, held: false }; });
function setLine(l, pts) { const a = l.m.geometry.attributes.position.array; l.n = Math.min(LN, pts.length); for (let i = 0; i < l.n; i++) { a[i * 3] = pts[i].x; a[i * 3 + 1] = pts[i].y; a[i * 3 + 2] = pts[i].z; } l.m.geometry.attributes.position.needsUpdate = true; }
function line(pts, life, color, grow = 0.6, held = false) { const l = linePool.find(x => !x.m.visible) || linePool[0]; l.m.visible = true; l.t = 0; l.life = life; l.grow = grow; l.held = held; l.m.material.color.copy(color); setLine(l, pts); return l; }
function crack(from, len, color, life, depth = 0) { const pts = [from.clone().multiplyScalar(1.004)]; let p = from.clone(), d = tangent(from); const n = depth ? 14 : 26;
  for (let i = 1; i < n; i++) { d.addScaledVector(tangent(p), 0.55).normalize(); p = p.clone().addScaledVector(d, len / n).normalize(); pts.push(p.clone().multiplyScalar(1.004)); if (!depth && (i === 8 || i === 16)) crack(p, len * 0.5, color, life, 1); }
  line(pts, life, color, depth ? 1.4 : 2.2); return pts; }
// the beam of a decision
const beamM = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 12, 1, true), new THREE.MeshBasicMaterial({ color: '#ffd08a', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); beamM.geometry.translate(0, 0.5, 0); beamM.visible = false; fx.add(beamM);
function setStain(dir, radius, color, amt) { earthU.uStain.value.set(dir.x, dir.y, dir.z, Math.cos(Math.max(radius, 0.0002))); earthU.uStainCol.value.set(color.r, color.g, color.b, amt); stainT = amt; }
let stainT = 0;
const SCORCH = new THREE.Color(0.22, 0.03, 0.02), SICK = new THREE.Color(0.35, 0.5, 0.1), ORANGE = new THREE.Color('#ff8a3c');
const wave = (ev, c, speed) => ev.t * c.rad / speed;   // how far a change has spread from the centre

const FX = {
  war(ev, dt) {
    const { A, B } = ev, R = A.rad;
    if (A !== B) {   // two states: fire across the border
      ev.acc = (ev.acc || 0) + dt; ev.fires = ev.fires || [];
      while (ev.acc > 0.16) { ev.acc -= 0.16; ev.n = (ev.n || 0) + 1; const from = ev.n % 2 ? A : B, to = ev.n % 2 ? B : A, a = pickOf(from.pts), b = pickOf(to.pts), ang = a.angleTo(b);
        shoot(a, b, { dur: 0.6 + ang * 3.5, h: 0.012 + ang * 0.28, color: TYPES.war.c, trail: 0.5, size: 1.5, head: 3.2, onHit: d => { flash(d, TYPES.war.c, 5); dome(d, 0.01 + to.rad * 0.12, 0.8, ORANGE); burst(d, ORANGE, 8, 0.03 + ang * 0.04); if (ev.fires.length < 14) ev.fires.push({ p: d, r: to.rad }); S.shake = Math.min(1, S.shake + 0.25); } }); }
      ev.fires.forEach(f => { if (Math.random() < 0.5) plume(f.p, f.r * 0.5, A.dir.clone().cross(B.dir).normalize()); });
      [A, B].forEach(c => { c.lightT = 0.45; c.flick = 0.5; c.barK = 0.6; }); return;
    }
    if (!ev.init) { ev.init = 1; ev.fires = []; ev.axis = tangent(A.dir); ev.adv = V3().crossVectors(A.dir, ev.axis).normalize(); ev.front = line([A.dir], ev.dur, TYPES.war.c, 0.01, true); }
    const off = (-0.85 + 1.5 * Math.min(1, ev.t / (ev.dur * 0.85))) * R, fpts = [];
    for (let j = 0; j < 40; j++) { const sgm = (j / 39 - 0.5) * 2 * R; const o = off + Math.sin(j * 1.7 + ev.t * 1.3) * R * 0.05 + Math.sin(j * 0.55 + 2) * R * 0.1;
      if (sgm * sgm + o * o < R * R * 0.92) fpts.push(A.dir.clone().addScaledVector(ev.axis, sgm).addScaledVector(ev.adv, o).normalize().multiplyScalar(1.004)); }
    if (fpts.length > 1) { setLine(ev.front, fpts); ev.front.n = fpts.length; for (let k = 0; k < 4; k++) { const p = pickOf(fpts); emit(p, p.clone().multiplyScalar(R * rnd(0.05, 0.2)), rnd(0.25, 0.6), ORANGE, rnd(1, 2), { s1: 0.3 }); } }
    ev.acc = (ev.acc || 0) + dt;
    while (ev.acc > 0.2 && fpts.length > 1) { ev.acc -= 0.2; ev.n = (ev.n || 0) + 1; const f = pickOf(fpts).clone().normalize(), fw = ev.n % 3 !== 0;
      const a = f.clone().addScaledVector(ev.adv, (fw ? -1 : 1) * R * rnd(0.25, 0.55)).addScaledVector(ev.axis, R * rnd(-0.2, 0.2)).normalize(), b = f.clone().addScaledVector(ev.adv, (fw ? 1 : -1) * R * rnd(0.12, 0.45)).addScaledVector(ev.axis, R * rnd(-0.2, 0.2)).normalize();
      shoot(a, b, { dur: 0.7, h: R * 0.35, color: TYPES.war.c, trail: 0.45, size: 1.3, head: 3, onHit: d => { flash(d, ORANGE, 5); dome(d, R * rnd(0.08, 0.16), 0.8, ORANGE); burst(d, ORANGE, 8, R * 0.3); if (ev.fires.length < 16) ev.fires.push({ p: d, r: R }); S.shake = Math.min(1, S.shake + 0.3); } }); }
    ev.fires.forEach(f => { if (Math.random() < 0.55) plume(f.p, R * 0.5, ev.axis); if (Math.random() < 0.3) emit(f.p.clone().multiplyScalar(1.004), f.p.clone().multiplyScalar(R * rnd(0.1, 0.3)), rnd(0.3, 0.7), ORANGE, rnd(1.2, 2.2), { s1: 0.3, c1: TYPES.war.c }); });
    A.bars.forEach(b => { if (b.p.clone().sub(A.dir).dot(ev.adv) < off) { if (b.mT === 1) plume(b.p, R * 0.4, ev.axis, true); b.mT = 0.3; b.darkT = 1; } });
    setStain(A.dir.clone().addScaledVector(ev.adv, -R * 0.4).normalize(), R * 1.1 * Math.min(1, ev.t / (ev.dur * 0.8)), SCORCH, 0.85);
    A.lightT = 0.4; A.flick = 0.5;
  },
  peace(ev, dt) {
    const A = ev.A, R = A.rad; if (!ev.init) { ev.init = 1; ev.sites = Array.from({ length: 6 }, () => pickOf(A.pts)); ev.wind = tangent(A.dir); setStain(A.dir, R * 1.1, SCORCH, 0.7); A.bars.forEach(b => { b.m = 0.3; b.mT = 0.3; b.dark = b.darkT = 1; }); }
    const thin = Math.max(0, 1 - ev.t / 4.5); ev.sites.forEach(p => { if (Math.random() < 0.5 * thin) plume(p, R * 0.5, ev.wind); });
    if (ev.t > 2 && !ev.did) { ev.did = 1; dome(A.dir, R * 1.25, 5, TYPES.peace.c); ring(A.dir, R * 1.3, 5, TYPES.peace.c); }
    const reach = Math.max(0, ev.t - 2.5) * R / 2.2; A.bars.forEach(b => { if (b.d < reach && b.mT < 1) { b.mT = 1; b.darkT = 0; emit(barTop(b), b.p.clone().multiplyScalar(R * 0.05), 1.4, WHITE, 2.2, { tw: 8, s1: 0.4 }); } });
    ev.acc = (ev.acc || 0) + dt; while (ev.acc > 0.05) { ev.acc -= 0.05; if (ev.t < 2.5) break; const p = pickOf(A.pts); emit(p.clone().multiplyScalar(1 + R * rnd(0.3, 0.6)), p.clone().multiplyScalar(-R * 0.07), rnd(2, 3.2), TYPES.peace.c, rnd(0.8, 1.5), { inn: 0.3, s1: 0.4 }); }
    earthU.uStainCol.value.w = stainT = 0.7 * Math.max(0, 1 - Math.max(0, ev.t - 2.5) / 6); A.lightT = 0.5 + Math.min(0.7, ev.t / 9);
  },
  default(ev, dt) {
    const A = ev.A, R = A.rad;
    if (!ev.init && ev.t > 0.5) { ev.init = 1; flash(A.dir, WHITE, 8); dome(A.dir, R * 0.3, 1, TYPES.default.c); S.shake = 1; for (let i = 0; i < 4; i++) crack(A.dir, R * 1.15, TYPES.default.c, ev.dur - 1); }
    const reach = wave(ev, A, 3.2) - R * 0.15; A.bars.forEach(b => { if (b.d < reach && b.mT === 1) { b.mT = 0.1; b.darkT = 0.7; for (let i = 0; i < 3; i++) plume(b.p, R * 0.35, A.dir, true); burst(b.p, TYPES.default.c, 4, R * 0.12, 1.2); S.shake = Math.min(1, S.shake + 0.12); } });
    ev.acc = (ev.acc || 0) + dt; while (ev.acc > 0.06) { ev.acc -= 0.06; const p = pickOf(A.pts); emit(p.clone().multiplyScalar(1 + R * rnd(0.2, 0.5)), p.clone().multiplyScalar(-R * 0.1), rnd(1.6, 2.6), TYPES.poverty.c, rnd(0.8, 1.4), { inn: 0.3, s1: 0.4 }); }
    A.lightT = Math.max(0.08, 1 - ev.t / 4); A.flick = ev.t < 5 ? 0.6 : 0;
  },
  riots(ev, dt) {
    const A = ev.A, R = A.rad;
    if (!ev.hot) { ev.hot = Array.from({ length: 5 }, () => pickOf(A.pts)); ev.wind = tangent(A.dir); ev.crowd = Array.from({ length: 90 }, () => ({ p: pickOf(A.pts).clone(), to: pickOf(ev.hot), sp: rnd(0.12, 0.3) })); }
    ev.crowd.forEach(a => { const d = a.to.clone().sub(a.p); const L = d.length(); if (L < R * 0.04) { a.to = pickOf(ev.hot); return; } a.p.addScaledVector(d.multiplyScalar(1 / L), R * a.sp * dt).addScaledVector(tangent(a.p), R * 0.02 * rnd()).normalize(); emit(a.p.clone().multiplyScalar(1.004), null, 0.16, WHITE, 1.1, { inn: 0.01, s1: 0.9 }); });
    ev.hot.forEach((h, i) => { if (ev.t < 0.8 + i * 0.9) return; if (Math.random() < 0.6) emit(h.clone().multiplyScalar(1.004).addScaledVector(tangent(h), rnd(R * 0.03)), h.clone().multiplyScalar(R * rnd(0.12, 0.35)), rnd(0.3, 0.7), Math.random() < 0.5 ? ORANGE : TYPES.war.c, rnd(1.4, 2.6), { drag: 1.5, s1: 0.3, c1: TYPES.war.c }); if (Math.random() < 0.4) plume(h, R * 0.45, ev.wind); });
    ev.racc = (ev.racc || 0) + dt; if (ev.racc > 0.6) { ev.racc = 0; ring(pickOf(ev.hot), Math.max(0.006, R * 0.2), 0.6, ORANGE); }
    A.flick = 1; A.lightT = 0.75;
  },
  prosperity(ev, dt) {
    const A = ev.A, R = A.rad; if (!ev.did) { ev.did = 1; ring(A.dir, Math.max(0.03, R * 1.3), 3, TYPES.prosperity.c); }
    const reach = wave(ev, A, 4); A.bars.forEach(b => { if (b.d < reach && b.mT < 1.9) { b.mT = 1.9; emit(barTop(b), null, 0.5, WHITE, 5, { s1: 1, c1: TYPES.prosperity.c }); } if (b.mT > 1 && Math.random() < 0.05) emit(barTop(b), b.p.clone().multiplyScalar(R * rnd(0.05, 0.14)), rnd(1, 2), TYPES.prosperity.c, rnd(0.9, 1.6), { s1: 0.2, inn: 0.3 }); });
    A.lightT = 1 + Math.min(1, ev.t / 4) * 2.2;
  },
  advancement(ev, dt) {
    const A = ev.A; if (!ev.nodes) { ev.nodes = Array.from({ length: 11 }, () => pickOf(A.pts)); ev.k = 0; }
    while (ev.k < 22 && ev.t > ev.k * 0.22) { const a = ev.nodes[ev.k % 11], b = ev.nodes[(ev.k * 4 + 3) % 11]; ev.k++; if (a !== b) shoot(a, b, { dur: 0.5, h: 0.004 + a.angleTo(b) * 0.12, color: TYPES.advancement.c, trail: 3.2, size: 1.2, head: 2.6, onHit: d => { flash(d, TYPES.advancement.c, 4); ring(d, Math.max(0.006, A.rad * 0.12), 0.9, TYPES.advancement.c); } }); }
    if (ev.t > 3.4 && !ev.launched) { ev.launched = 1; const rise = Math.max(0.12, A.rad * 2.2);
      [0, 0.5, 1.0].forEach((d, j) => setTimeout(() => { const p = j ? pickOf(ev.nodes) : A.dir; shoot(p, p, { dur: 1.9, h: 0, rise, color: WHITE, trail: 1.6, size: 1.5, head: 4, onHit: () => { const top = p.clone().multiplyScalar(1 + rise); for (let i = 0; i < 46; i++) emit(top, tangent(p).multiplyScalar(rise * rnd(0.25, 0.5)), rnd(1.2, 2.2), TYPES.advancement.c, rnd(1.2, 2.2), { drag: 1.2, s1: 0.2, tw: 7 }); ring(p, rise * 0.9, 1.8, TYPES.advancement.c, 1 + rise); } }); }, d * 1000 / OPT.speed)); }
    A.lightT = 1.7; A.barCT.copy(TYPES.advancement.c); A.bars.forEach(b => { if (b.d < wave(ev, A, 5)) b.mT = 1.35; });
  },
  poverty(ev, dt) {
    const A = ev.A, R = A.rad, grey = TYPES.poverty.c; ev.acc = (ev.acc || 0) + dt;
    while (ev.acc > 0.04) { ev.acc -= 0.04; const p = pickOf(A.pts); emit(p.clone().multiplyScalar(1 + R * rnd(0.25, 0.6)), p.clone().multiplyScalar(-R * rnd(0.06, 0.12)), rnd(2.0, 3.2), grey, rnd(0.8, 1.6), { s1: 0.5, inn: 0.3 }); }
    A.bars.forEach(b => { b.mT = Math.max(0.25, 1 - ev.t / 5 * b.k); b.darkT = Math.min(0.6, ev.t / 6); });
    A.lightT = Math.max(0.06, 1 - ev.t / 3.5);
  },
  accord(ev, dt) {
    const { A, B } = ev; ev.k = ev.k || 0;
    while (ev.k < 12 && ev.t > ev.k * 0.45) { const fw = ev.k % 2 === 0; const a = pickOf((fw ? A : B).pts), b = pickOf((fw ? B : A).pts), ang = a.angleTo(b); ev.k++;
      shoot(a, b, { dur: 1.7, h: 0.02 + ang * 0.18 + (ev.k % 3) * 0.012, color: TYPES.accord.c, trail: 4.2, size: 1.3, head: 3.4, onHit: d => { flash(d, TYPES.accord.c, 4.5); ring(d, 0.012 + ang * 0.05, 1.2, TYPES.accord.c); } }); }
    if (!ev.did && ev.t > 1.7) { ev.did = 1; const mid = A.dir.clone().add(B.dir).normalize(); ring(mid, A.dir.angleTo(B.dir) * 0.75 + 0.03, 3.5, TYPES.accord.c); }
    A.lightT = B.lightT = 1.35;
  },
  trade(ev, dt) {
    const { A, B } = ev; if (!ev.lanes) ev.lanes = Array.from({ length: 4 }, () => [pickOf(A.pts), pickOf(B.pts)]);
    ev.acc = (ev.acc || 0) + dt; while (ev.acc > 0.16) { ev.acc -= 0.16; ev.n = (ev.n || 0) + 1; const [a, b] = ev.lanes[ev.n % 4], fw = (ev.n >> 2) % 2 === 0, ang = a.angleTo(b);
      shoot(fw ? a : b, fw ? b : a, { dur: 1.5, h: 0.006 + ang * 0.05, color: fw ? TYPES.trade.c : TYPES.prosperity.c, trail: 0.9, size: 1.3, head: 2.4, onHit: d => { emit(d.clone().multiplyScalar(1.006), null, 0.7, TYPES.prosperity.c, 3, { s1: 5, tw: 6 }); } }); }
    if (!ev.did) { ev.did = 1; ev.lanes.forEach(([a, b]) => { ring(a, 0.012, 2.5, TYPES.trade.c); ring(b, 0.012, 2.5, TYPES.trade.c); }); }
    A.lightT = B.lightT = 1.5;
  },
  migration(ev, dt) {
    const { A, B } = ev; ev.acc = (ev.acc || 0) + dt; const ramp = Math.min(1, ev.t / 2);
    while (ev.acc > 0.035) { ev.acc -= 0.035; if (Math.random() > 0.35 + ramp * 0.65) continue; const a = pickOf(A.pts), b = pickOf(B.pts), ang = a.angleTo(b);
      shoot(a, b, { dur: 2.2 + rnd(0.8), h: 0.003 + ang * 0.03 * rnd(0.3, 1), color: TYPES.migration.c, trail: 0.35, size: 0.9, head: 1.5, onHit: d => emit(d.clone().multiplyScalar(1.005), null, 1.6, TYPES.migration.c, 1.4, { tw: 5, inn: 0.3 }) }); }
    A.lightT = 0.7; B.lightT = 1.25;
  },
  epidemic(ev, dt) {
    const A = ev.A; if (!ev.o) { ev.o = pickOf(A.pts); ring(ev.o, Math.max(0.03, A.rad * 1.1), 5, TYPES.epidemic.c); }
    const reach = (ev.t / 5) * A.rad * 2.2 + 0.004; ev.acc = (ev.acc || 0) + dt; setStain(ev.o, reach, SICK, 0.75); A.bars.forEach(b => { if (b.p.angleTo(ev.o) < reach) { b.mT = 0.7; b.darkT = 0.4; } });
    while (ev.acc > 0.06) { ev.acc -= 0.06; const p = pickOf(A.pts); if (p.angleTo(ev.o) > reach) continue; emit(p.clone().multiplyScalar(1.004), p.clone().multiplyScalar(A.rad * 0.01), rnd(0.9, 1.8), TYPES.epidemic.c, rnd(1.2, 2.6), { tw: 11, inn: 0.3, s1: 0.6 }); }
    if (ev.t > 5 && !ev.sp) { ev.sp = 1; A.nb.forEach(n => { const b = pickOf(n.pts); shoot(ev.o, b, { dur: 1.4, h: 0.02, color: TYPES.epidemic.c, trail: 1.2, size: 1.1, head: 2.2, onHit: d => { ring(d, Math.max(0.01, n.rad * 0.4), 1.6, TYPES.epidemic.c); } }); }); }
    A.lightT = 0.7; A.flick = 0.25;
  },
  disaster(ev, dt) {
    const A = ev.A; if (!ev.o) { ev.o = pickOf(A.pts); ev.k = 0; }
    while (ev.k < 6 && ev.t > ev.k * 0.55) { ev.k++; ring(ev.o, Math.max(0.02, A.rad * (0.5 + ev.k * 0.22)), 1.3, TYPES.disaster.c); S.shake = 1; flash(ev.o, TYPES.disaster.c, 5); dome(ev.o, A.rad * 0.12 * ev.k, 0.9, TYPES.disaster.c); if (ev.k < 4) crack(ev.o, A.rad * 0.9, TYPES.disaster.c, 6);
      A.bars.forEach(b => { if (b.mT === 1 && b.p.angleTo(ev.o) < A.rad * 0.3 * ev.k) { b.mT = 0.12; b.darkT = 0.6; plume(b.p, A.rad * 0.4, A.dir, true); plume(b.p, A.rad * 0.4, A.dir, true); } });
      for (let i = 0; i < 26; i++) { const p = pickOf(A.pts); if (p.angleTo(ev.o) < A.rad * (0.3 + ev.k * 0.3)) emit(p.clone().multiplyScalar(1.004), p.clone().multiplyScalar(A.rad * rnd(0.02, 0.07)).add(tangent(p).multiplyScalar(A.rad * 0.02)), rnd(1.2, 2.4), TYPES.disaster.c, rnd(1.2, 2.4), { drag: 0.8, s1: 3, inn: 0.2 }); } }
    A.lightT = Math.max(0.3, 1 - ev.t / 4); A.flick = ev.t < 3.5 ? 0.8 : 0.2;
  },
  coup(ev, dt) {
    const A = ev.A; if (!ev.did) { ev.did = 1; flash(A.dir, TYPES.coup.c, 9); burst(A.dir, TYPES.coup.c, 40, Math.max(0.02, A.rad * 0.5), 1.8); ring(A.dir, Math.max(0.03, A.rad * 1.2), 1.2, TYPES.coup.c); S.shake = 0.6; ev.k = 0; }
    const total = A.edge.length * 2, upto = Math.min(total, Math.floor((ev.t - 0.6) / 4.5 * total));
    while (ev.k < upto) { const p = A.edge[ev.k % A.edge.length]; ev.k++; emit(p.clone().multiplyScalar(1.005), p.clone().multiplyScalar(A.rad * 0.03), rnd(0.8, 1.5), ev.k > A.edge.length ? WHITE : TYPES.coup.c, 2.2, { s1: 0.3, inn: 0.03 }); }
    A.flick = ev.t < 4 ? 1 : 0; A.lightT = ev.t < 4 ? 0.5 : 1.1;
  },
  institution(ev, dt) {
    const A = ev.A; if (!ev.m) { ev.m = [A, ...countries.filter(c => c !== A).sort((a, b) => a.dir.angleTo(A.dir) - b.dir.angleTo(A.dir)).slice(0, 4)]; ev.hub = ev.m.reduce((v, c) => v.add(c.dir), V3(0, 0, 0)).normalize(); ev.k = 0;
      ev.m.forEach(c => { if (c !== A) { c.colT.copy(TYPES.institution.c); c.tint.copy(TYPES.institution.c); c.tintAT = 0.4; } }); }
    while (ev.k < 25 && ev.t > ev.k * 0.2) { const c = ev.m[ev.k % ev.m.length]; ev.k++; const a = ev.k % 2 ? c.dir : pickOf(c.pts); shoot(a, ev.hub, { dur: 1.3, h: 0.1, rise: 0.0, color: TYPES.institution.c, trail: 3.4, size: 1.2, head: 3, onHit: d => emit(d.clone().multiplyScalar(1.01), null, 0.6, WHITE, 5, { s1: 9, c1: TYPES.institution.c }) }); }
    if (!ev.did && ev.t > 1.6) { ev.did = 1; const r = Math.max(...ev.m.map(c => c.dir.angleTo(ev.hub))) + 0.02; ring(ev.hub, r, 4.5, TYPES.institution.c); ring(ev.hub, r * 0.5, 4.5, WHITE); }
    ev.m.forEach(c => { c.lightT = 1.4; });
  },
  decision(ev, dt) {
    const A = ev.A, R = A.rad; if (!ev.did) { ev.did = 1; ev.k = 0; beamM.visible = true; beamM.quaternion.setFromUnitVectors(UPY, A.dir); beamM.position.copy(A.dir).multiplyScalar(1.002); }
    const land = Math.min(1, ev.t / 0.7), H = Math.max(0.12, R * 2.2), w = Math.max(0.0012, R * 0.035) * (1 + Math.max(0, 1 - ev.t) * 2);
    beamM.scale.set(w, H, w); beamM.position.copy(A.dir).multiplyScalar(1.002 + H * 1.2 * (1 - land)); beamM.material.opacity = 0.75 * Math.max(0, 1 - Math.max(0, ev.t - 2.2) / 1.6);
    if (land >= 1 && !ev.hit) { ev.hit = 1; flash(A.dir, TYPES.decision.c, 6); dome(A.dir, R * 0.22, 0.9, TYPES.decision.c); ring(A.dir, Math.max(0.02, R * 1.05), 1.8, TYPES.decision.c); }
    const upto = ev.hit ? Math.min(A.edge.length, Math.floor((ev.t - 0.7) / 2.8 * A.edge.length)) : 0;
    while (ev.k < upto) { const p = A.edge[ev.k++]; emit(p.clone().multiplyScalar(1.005), p.clone().multiplyScalar(R * 0.02), rnd(0.7, 1.3), WHITE, 2, { s1: 0.3, c1: TYPES.decision.c, inn: 0.03 }); }
    A.lightT = 1.25;
  },
  recession(ev, dt) {
    const x = 0.44 + 0.24 * THREE.MathUtils.clamp((ev.t - 1.2) / 6.5, 0, 1); earthU.uSweep.value.set(x, Math.min(1, ev.t / 1.2) * Math.min(1, (ev.dur - ev.t) / 2));
    countries.forEach(c => { const u = (c.lon + 180) / 360; if (u < x && !c.hitR) { c.hitR = 1; c.barK = 0.55; c.barCT.copy(TYPES.recession.c); c.colT.copy(TYPES.recession.c); c.lightT = c.base * 0.45; for (let i = 0; i < 6; i++) { const b = pickOf(c.bars); emit(barTop(b), b.p.clone().multiplyScalar(-c.rad * 0.1), rnd(1, 1.8), TYPES.recession.c, 1.5, { s1: 0.4 }); } }
      if (ev.t > 9.5 && c.hitR === 1) { c.hitR = 2; c.barK = 0.85; c.barCT.copy(AMBER); c.colT.copy(AMBER); c.lightT = c.base * 0.8; } });
  },
  warming(ev, dt) {
    if (ev.h0 == null) ev.h0 = Math.max(0.2, earthU.uHeat.value.x); const h = ev.h0 + 0.09 * Math.min(1, ev.t / 8); earthU.uHeat.value.set(h, ease(earthU.uHeat.value.y, 0.95, 2, dt));
    ev.acc = (ev.acc || 0) + dt; const lat = Math.asin(Math.min(0.99, h)) * 180 / Math.PI;
    while (ev.acc > 0.02) { ev.acc -= 0.02; const p = ll(lat + rnd(-3, 1), rnd(-12, 44)).normalize(); emit(p.clone().multiplyScalar(1.004), p.clone().multiplyScalar(rnd(0.01, 0.03)), rnd(1.2, 2.4), TYPES.warming.c, rnd(0.9, 1.8), { s1: 0.3, inn: 0.3, c1: TYPES.prosperity.c }); }
    countries.forEach(c => { if (Math.sin(c.lat * Math.PI / 180) < h + 0.05) { c.flick = 0.3; c.colT.copy(TYPES.warming.c); } });
  },
};
const MED = ll(36, 17).normalize();
const PAIR = { war: true, accord: true, trade: true, migration: true };
const AFTER = { war: [0.4, 0.3], riots: [0.85, 0.2], prosperity: [2.4, 0.22], advancement: [1.6, 0.2], poverty: [0.1, 0.2], accord: [1.3, 0.2], trade: [1.5, 0.15], migration: [1, 0.12], epidemic: [0.7, 0.2], disaster: [0.4, 0.22], coup: [0.9, 0.25], institution: [1.4, 0.2], decision: [1.1, 0.06], recession: [1, 0], warming: [1, 0], peace: [1.1, 0.05], default: [0.2, 0.15] };

/* ================= Menu bodies ================= */
const ITEMS = [
  { id: 'watch', label: 'Watch the world', color: '#f5e61b' }, { id: 'data', label: 'Countries', color: '#29f08a' }, { id: 'constitution', label: 'Constitution', color: '#e6d3a8' },
  { id: 'archive', label: 'Archive', color: '#e4631b' }, { id: 'research', label: 'Research', color: '#ff2b4e' }, { id: 'options', label: 'Options', color: '#a89a78' },
];
const orbit = new THREE.Group(); scene.add(orbit); const ORBIT_R = 1.95;
{
  const pts = []; for (let i = 0; i <= 256; i++) { const a = i / 256 * Math.PI * 2; pts.push(V3(Math.cos(a) * ORBIT_R, 0, Math.sin(a) * ORBIT_R)); }
  orbit.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: '#8c8468', transparent: true, opacity: 0.35 })));
  orbit.add(dashedRing(ORBIT_R + 0.06, 120, 0.12, new THREE.Color('#8c8468'), 0.5));
}
function labelSprite(text, color) {
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 192; const x = cv.getContext('2d');
  x.font = '700 92px "Saira Condensed", "Arial Narrow", sans-serif'; x.textBaseline = 'middle'; if ('letterSpacing' in x) x.letterSpacing = '10px';
  const t = text.toUpperCase(); let w = x.measureText(t).width; if (w > 940) { x.font = `700 ${Math.floor(92 * 940 / w)}px "Saira Condensed", "Arial Narrow", sans-serif`; w = x.measureText(t).width; }
  x.fillStyle = color; x.fillRect(512 - 35, 150, 70, 8); x.fillStyle = '#e6d3a8'; x.fillText(t, (1024 - w) / 2, 84);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false })); sp.center.set(0.5, 0); return sp;
}
const sats = [];
function buildMenu() {
  ITEMS.forEach((it, i) => {
    const g = new THREE.Group(), c = new THREE.Color(it.color);
    const body = new THREE.Mesh(new THREE.OctahedronGeometry(0.075, 0), new THREE.MeshStandardMaterial({ color: '#1a1813', metalness: 0.9, roughness: 0.3, emissive: c, emissiveIntensity: 0.35, flatShading: true }));
    const cage = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.OctahedronGeometry(0.11, 0)), new THREE.LineBasicMaterial({ color: c }));
    const hoop = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.006, 6, 48), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.8 }));
    const hit = new THREE.Mesh(new THREE.SphereGeometry(0.34, 12, 12), new THREE.MeshBasicMaterial({ visible: false })); hit.userData.i = i;
    const label = labelSprite(it.label, it.color); label.position.set(0, 0.2, 0);
    g.add(body, cage, hoop, hit, label); g.userData = { body, cage, hoop, label, hit, hov: 0, vis: 0 }; orbit.add(g); sats.push(g);
  });
}

/* ================= State and interface ================= */
const S = { t: 0, orbitA: 0.6, orbitSp: 0.11, hover: -1, mode: 'home', country: null, hoverC: null, yaw: -Math.PI / 2 - 0.3, pitch: 0.3, tYaw: null, tPitch: 0.3, dist: 14, tDist: 5.6,
  dragging: false, vel: 0, boot: 0, ev: null, nextEv: 2, year: 2026, px: 0, py: 0, shake: 0, sun: 0.5, feed: [], mi: 0, tilt: 0, tTilt: 0 };
const el = { year: $('year'), bar: $('bar-fill'), tag: $('tag'), tagName: $('tag-name'), tagSub: $('tag-sub'), back: $('back'), panel: $('panel'), toast: $('toast'), part: $('part'), toastT: $('toast-type'), toastW: $('toast-who'), story: $('story'), reel: $('reel'), nav: $('nav') };
const YEARS = 48, START = 2026, END = START + YEARS - 1, REVISE = [2038, 2050, 2062];
const HOME_DIST = () => portrait ? 7.6 : 5.6;
function aim(dir, dist, tilt = 0) { const [lon, lat] = toLL(dir); let ty = -Math.PI / 2 - lon * Math.PI / 180; const tw = Math.PI * 2; ty += Math.round((S.yaw - ty) / tw) * tw; S.tYaw = ty; S.tPitch = lat * Math.PI / 180; S.tDist = dist; S.tTilt = tilt; }
function fitDist(rad) { return 1 + THREE.MathUtils.clamp(rad * (portrait ? 9 : 5.2), 0.3, 2.6); }
function home() { S.tYaw = null; S.tTilt = 0; S.tPitch = 0.3; S.tDist = S.mode === 'watch' ? HOME_DIST() * 0.72 : HOME_DIST(); }
function esc(s) { return s.replace(/[&<>"]/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m])); }

function renderPanel() {
  const m = S.mode, p = el.panel; let h = '';
  if (m === 'country') {
    const c = S.country, st = stats(c), g = MATCH && MATCH.gov[c.iso];
    const row = (k, v) => `<div><dt>${k}</dt><dd>${v}</dd></div>`;
    h = `<h2>${esc(c.name)}</h2><p class="k">${S.year}${st && st.war ? ' · at war' : ''}</p>
      <dl>${st ? row('Good life-years', fmt(st.good, 1)) + row('Life expectancy', fmt(st.le, 1)) + row('Life satisfaction, 0 to 10', fmt(st.sat, 2)) + row('Population, millions', fmt(st.pop, st.pop < 10 ? 2 : 1)) + row('Income per person, $', fmt(st.gdp)) + row('Public debt, % of income', fmt(st.debt)) + row('Democracy, 0 to 1', fmt(st.poly, 2))
        : row('Good life-years', '—') + row('Life expectancy', '—') + row('Life satisfaction', '—')}</dl>
      ${MATCH ? `<h3>Government</h3><p class="t">${g ? `<b>${esc(g.label)}</b> ${esc(g.does)}` : 'Changes nothing in this run.'}</p>` : ''}
      ${c.name === 'Italy' ? '<p><a class="go" href="../italy-model/">Open the Italy model</a></p>' : ''}
      <h3>Neighbours</h3><div class="chips">${c.nb.map(n => `<button data-c="${n.i}">${esc(n.name)}</button>`).join('')}</div>
      <h3>So far</h3>${c.log.length ? `<ul class="log">${c.log.slice(-6).reverse().map(l => `<li><i style="background:${TYPES[l.type].color}"></i><b>${l.year}</b> ${esc(l.label)}${l.other ? ' · ' + esc(l.other) : ''}</li>`).join('')}</ul>` : '<p class="k">Nothing yet</p>'}`;
  } else if (m === 'data') {
    h = `<h2>Countries</h2><p class="k">${S.year} · good life-years</p><ul class="roster">${countries.map(c => { const st = stats(c); return `<li><button data-c="${c.i}"><i style="background:${c.last ? TYPES[c.last].color : '#f5e61b'}"></i><span>${esc(c.name)}</span><em>${st ? fmt(st.good, 1) : ''}</em></button></li>`; }).join('')}</ul>`;
  } else if (m === 'options') {
    const tg = (k, label) => `<div class="opt"><span>${label}</span><button data-o="${k}" aria-pressed="${OPT[k]}">${OPT[k] ? 'On' : 'Off'}</button></div>`;
    h = `<h2>Options</h2>${tg('glow', 'Glow')}${tg('motion', 'Motion')}${tg('borders', 'World borders')}
      <div class="opt"><span>Event speed</span><button data-o="speed">${OPT.speed}×</button></div>`;
  } else if (m === 'watch') {
    h = `<h2>World</h2>${MATCH ? `<p class="k">Engine ${esc(MATCH.engine)} · seed ${MATCH.seed}</p><p class="t">${START} to ${END}, in four parts. Eight scripted governments. No AI has played yet.</p>` : ''}${S.feed.length ? `<ul class="log tall">${S.feed.slice(-10).reverse().map(l => `<li><i style="background:${TYPES[l.type].color}"></i><span><b>${l.year}</b> ${esc(l.label)}${l.who ? ' · ' + esc(l.who) : ''}${l.line ? `<small>${esc(l.line)}</small>` : ''}</span></li>`).join('')}</ul>` : ''}`;
  } else if (m !== 'home') { h = `<h2>${esc(ITEMS.find(i => i.id === m).label)}</h2><p class="k">Not built yet</p>`; }
  p.innerHTML = h; p.hidden = !h; document.body.dataset.mode = m; el.back.hidden = m === 'home';
}
function setMode(mode, country = null) {
  S.mode = mode; S.country = country; S.hover = -1;
  if (S.ev) finish();
  if (mode === 'country') aim(country.dir, fitDist(country.rad)); else if (!S.ev) home();
  if (mode === 'watch') S.nextEv = 1.2;
  renderPanel();
}
el.back.addEventListener('click', () => setMode('home'));
addEventListener('keydown', e => { if (e.key === 'Escape' && S.mode !== 'home') setMode('home'); });
el.panel.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.c) setMode('country', countries.find(c => c.i === +b.dataset.c));
  if (b.dataset.o) { const k = b.dataset.o; if (k === 'speed') OPT.speed = OPT.speed === 1 ? 2 : OPT.speed === 2 ? 0.5 : 1; else OPT[k] = !OPT[k]; applyOptions(); renderPanel(); }
});
function applyOptions() { bloom.enabled = OPT.glow; worldBorders.visible = OPT.borders; }
Object.entries(TYPES).forEach(([k, t]) => { if (t.hidden) return; const b = document.createElement('button'); b.innerHTML = `<i style="background:${t.color}"></i>${t.label}`; b.addEventListener('click', () => play(k)); el.reel.appendChild(b); });
ITEMS.forEach((it, i) => { const b = document.createElement('button'); b.textContent = it.label; b.className = 'sr'; b.addEventListener('focus', () => { S.hover = i; }); b.addEventListener('blur', () => { S.hover = -1; }); b.addEventListener('click', () => setMode(it.id)); el.nav.appendChild(b); });

function play(type, A, B, o = {}) {
  if (S.ev) finish();
  const T = TYPES[type], global = type === 'recession' || type === 'warming';
  if (!global) { A = A || S.country || pickOf(countries); if (PAIR[type] && !o.solo) B = B || pickOf(A.nb); if (o.solo) B = A; } else { A = B = null; }
  if (o.year) S.year = o.year;
  const big = !!o.big || !o.story; const story = o.story || null;
  S.ev = { type, A, B, t: 0, dur: T.dur || (type === 'advancement' ? 9 : big ? 11 : 8), label: o.label || T.label, line: o.line || '', story, global };
  if (story && story.then) S.ev.dur = Math.max(S.ev.dur, 13); if (story && !story.then) S.ev.dur = Math.min(S.ev.dur, 6.5);
  const who = global ? [] : [...new Set([A, B].filter(Boolean))];
  who.forEach(c => { c.colT.copy(T.c); c.barCT.copy(T.c); c.tint.copy(T.c); c.tintAT = type === 'decision' ? 0.12 : 0.22; c.pulse = 1; });
  const tl = portrait ? 0.2 : 0.26;
  if (global) aim(MED, portrait ? 4.2 : 2.7, 0.2);
  else if (type === 'institution') aim(A.dir, fitDist(A.rad + 0.16), 0.25);
  else if (who.length > 1) { const mid = A.dir.clone().add(B.dir).normalize(); aim(mid, fitDist(A.dir.angleTo(B.dir) / 2 + Math.max(A.rad, B.rad) * 0.7), tl * 0.8); } else aim(A.dir, fitDist(A.rad * (type === 'decision' ? 0.95 : 0.72)), type === 'decision' ? tl * 0.7 : tl);
  if (!['war', 'peace', 'epidemic'].includes(type)) { earthU.uStainCol.value.w = 0; stainT = 0; }
  showYear();
  el.toastT.textContent = S.ev.label; el.toastT.style.color = T.color; el.toastW.textContent = [...who.map(c => c.name), S.year].join(' · ');
  el.story.innerHTML = story ? [['what', 'What happened'], ['why', 'Why'], ['then', 'What followed']].filter(([k]) => story[k]).map(([k, h]) => `<div class="row" data-k="${k}"><b>${h}</b><p>${esc(story[k])}</p></div>`).join('') : '';
  el.toast.classList.add('on'); document.body.classList.add('ev');
  if (S.mode === 'country') renderPanel();
}
function showYear() { el.year.textContent = S.year; el.bar.style.width = ((Math.min(S.year, END) - START) / (YEARS - 1) * 100) + '%'; const part = 1 + REVISE.filter(y => S.year >= y).length; el.part.textContent = `Part ${part} of 4` + (part < 4 ? ` · revision in ${REVISE[part - 1]}` : ` · ends ${END}`); countries.forEach(c => { const st = stats(c); c.level = st ? THREE.MathUtils.clamp(st.good / 42, 0.2, 1.7) : 0.8; }); }
function finish() {
  const { type, A, B, label, line } = S.ev, who = [...new Set([A, B].filter(Boolean))];
  who.forEach(c => { c.base = AFTER[type][0]; c.lightT = c.base; c.tintAT = AFTER[type][1]; c.flick = 0; c.last = type; c.lastLabel = label; if (type === 'decision' || type === 'peace') c.colT.copy(AMBER); c.barCT.copy(AMBER); c.barK = 1; c.bars.forEach(b => { b.mT = 1; b.darkT = 0; });
    c.log.push({ type, label, year: S.year, other: who.length > 1 ? who.find(x => x !== c).name : '' }); });
  if (!who.length) countries.forEach(c => { c.lightT = c.base; c.flick = 0; c.hitR = 0; c.barK = 1; c.barCT.copy(AMBER); c.colT.copy(AMBER); });
  if (S.ev.front) S.ev.front.held = false; beamM.visible = false; stainT = 0; earthU.uSweep.value.y = 0; document.body.classList.remove('ev');
  S.feed.push({ type, label, year: S.year, who: who.map(c => c.name).join(' · '), line });
  S.ev = null; el.toast.classList.remove('on'); S.nextEv = 1.4;
  if (S.mode === 'country') aim(S.country.dir, fitDist(S.country.rad)); else home();
  renderPanel();
}
// the engine's own match, played back in order
let MATCH = null;
function nextMatchEvent() {
  if (!MATCH) return play(pickOf(Object.keys(TYPES).filter(k => !TYPES[k].hidden)), pickOf(countries));
  if (S.mi >= MATCH.events.length) { S.mi = 0; S.feed = []; countries.forEach(c => { c.base = c.lightT = 1; c.tintAT = 0; c.colT.copy(AMBER); c.last = null; c.log = []; }); earthU.uHeat.value.set(-1, 0); }
  const e = MATCH.events[S.mi++], c = e.c && countries.find(x => x.iso === e.c);
  if (e.c && !c) return; play(e.fx, c, null, { year: e.y, label: e.label, line: e.line, solo: true, big: e.big, story: { what: e.what, why: e.why, then: e.then } });
}
const fmt = (v, d = 0) => v == null ? '—' : v.toLocaleString('en', { maximumFractionDigits: d, minimumFractionDigits: d });
function stats(c) { const s = MATCH && MATCH.series[c.iso]; if (!s) return null; const i = Math.max(0, Math.min(s.le.length - 1, S.year - MATCH.start)); return { le: s.le[i], sat: s.sat[i], good: s.le[i] * s.sat[i] / 10, pop: s.pop[i] / 1e6, gdp: s.gdp[i], debt: s.debt[i], poly: s.poly[i], war: s.war[i] }; }

/* ================= Pointer ================= */
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(); let down = null;
function pick(e) {
  const r = canvas.getBoundingClientRect(); mouse.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(mouse, camera);
  const eh = ray.intersectObject(earth)[0]; const hits = S.mode === 'home' ? ray.intersectObjects(sats.map(s => s.userData.hit)) : [];
  if (hits.length && (!eh || hits[0].distance < eh.distance)) return { sat: hits[0].object.userData.i };
  if (!eh) return {};
  const local = earth.worldToLocal(eh.point.clone()).normalize(); const [lon, lat] = toLL(local); let found = null, near = null, nd = 0.04;
  for (const c of countries) { const d = c.dir.angleTo(local); if (d < c.rad * 1.2 + 0.01 && geoContains(c.geom, [lon, lat])) { found = c; break; } if (d < nd) { nd = d; near = c; } }
  return { globe: true, country: found || near };
}
canvas.addEventListener('pointermove', e => {
  S.px = e.clientX / innerWidth * 2 - 1; S.py = e.clientY / innerHeight * 2 - 1;
  if (down && down.globe) { const dx = e.clientX - down.x, dy = e.clientY - down.y; down.x = e.clientX; down.y = e.clientY; down.moved += Math.abs(dx) + Math.abs(dy);
    if (down.moved > 6) { const k = 0.0045 * Math.min(1, (S.dist - 1) / 2.5 + 0.08); S.yaw += dx * k; S.vel = dx * k * 60; S.tYaw = null; S.tPitch = THREE.MathUtils.clamp(S.tPitch + dy * k, -1.2, 1.2); } return; }
  if (e.pointerType !== 'touch') { const p = pick(e); S.hover = p.sat ?? -1; S.hoverC = p.country || null; canvas.style.cursor = (p.sat != null || p.country) ? 'pointer' : p.globe ? 'grab' : ''; }
});
canvas.addEventListener('pointerdown', e => { const p = pick(e); down = { x: e.clientX, y: e.clientY, moved: 0, globe: p.globe && p.sat == null, sat: p.sat, country: p.country }; S.dragging = !!down.globe; if (down.globe) canvas.setPointerCapture(e.pointerId); });
addEventListener('pointerup', () => {
  if (!down) return; const d = down; down = null; S.dragging = false;
  if (d.moved > 6) return;
  if (d.sat != null) setMode(ITEMS[d.sat].id); else if (d.country) setMode('country', d.country);
});
canvas.addEventListener('wheel', e => { e.preventDefault(); S.tDist = THREE.MathUtils.clamp(S.tDist * (1 + Math.sign(e.deltaY) * 0.12), 1.3, 9); }, { passive: false });
canvas.addEventListener('pointerleave', () => { S.hover = -1; S.hoverC = null; });

/* ================= Loop ================= */
const composer = new EffectComposer(renderer); composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.5, 0.6, 0.92); composer.addPass(bloom); composer.addPass(new OutputPass());
let portrait = false;
function resize() {
  const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); composer.setSize(w, h); camera.aspect = w / h; portrait = w / h < 0.9; camera.fov = portrait ? 52 : 38; camera.updateProjectionMatrix();
  orbit.rotation.set(portrait ? 0.95 : 0.2, 0, portrait ? 0.5 : 0.16); orbit.scale.setScalar(portrait ? 0.68 : 1);
  if (!S.ev && S.mode !== 'country') S.tDist = S.mode === 'watch' ? HOME_DIST() * 0.72 : HOME_DIST();
}
addEventListener('resize', resize);
let cloudDim = 1; const camLook = V3(0, 0.4, 0), wp = V3(), tmpC = new THREE.Color(), clock = new THREE.Clock();
function frame() {
  const raw = Math.min(clock.getDelta(), 0.05), dt = raw; S.t += dt; const t = S.t, mo = OPT.motion ? 1 : 0.25;
  S.boot = Math.min(1, S.boot + dt / 2.4); coneMat.uniforms.uTime.value = t; strips.forEach(s => { s.rotation.y += s.userData.sp * dt * mo; });
  

  // events
  if (S.mode === 'watch' && !S.ev && S.boot >= 1) { S.nextEv -= dt; if (S.nextEv <= 0 && !S.dragging) nextMatchEvent(); }
  if (S.ev) { const edt = dt * OPT.speed; S.ev.t += edt; FX[S.ev.type](S.ev, edt); const ev = S.ev, n = el.story.children.length, at = n === 3 ? [0.6, 4.6, 8.8] : [0.6, 2.6];
    for (let i = 0; i < n; i++) el.story.children[i].classList.toggle('on', ev.t > at[i]); if (S.tYaw != null && !S.dragging) S.tYaw += dt * 0.022 * mo; if (ev.t > ev.dur) finish(); }

  // shots and particles
  for (let i = shots.length - 1; i >= 0; i--) { const s = shots[i]; s.t += dt * OPT.speed; const u = Math.min(1, s.t / s.dur); const e = s.rise ? 1 - (1 - u) * (1 - u) : u;
    const p = slerp(s.a, s.b, u).multiplyScalar(1.004 + s.h * Math.sin(Math.PI * u) + s.rise * e);
    emit(p, null, s.trail, s.color, s.size, { s1: 0.3, inn: 0.02 }); emit(p, null, 0.08, WHITE, s.head, { inn: 0.01 }); if (s.rise && Math.random() < 0.5) smoke(p, tangent(p).multiplyScalar(0.004), 1.8, 2.2, 0.5, 0.25);
    if (u >= 1) { shots.splice(i, 1); s.onHit && s.onHit(s.b); } }
  let n = 0;
  for (let i = parts.length - 1; i >= 0; i--) { const p = parts[i]; p.age += dt * OPT.speed; if (p.age >= p.life) { parts[i] = parts[parts.length - 1]; parts.pop(); continue; }
    p.p.addScaledVector(p.v, dt * OPT.speed); if (p.drag) p.v.multiplyScalar(Math.max(0, 1 - p.drag * dt)); }
  for (const p of parts) { const u = p.age / p.life; let a = Math.min(1, u / p.inn) * (1 - u) * (1 - u * 0.3) * 1.6; if (p.tw) a *= 0.6 + 0.4 * Math.sin(p.age * p.tw + p.life * 40);
    tmpC.copy(p.c).lerp(p.c1, u); pPos[n * 3] = p.p.x; pPos[n * 3 + 1] = p.p.y; pPos[n * 3 + 2] = p.p.z; pCol[n * 3] = tmpC.r * a; pCol[n * 3 + 1] = tmpC.g * a; pCol[n * 3 + 2] = tmpC.b * a; pSize[n] = p.s + (p.s1 - p.s) * u; n++; }
  pGeo.setDrawRange(0, n); pGeo.attributes.position.needsUpdate = true; pGeo.attributes.aColor.needsUpdate = true; pGeo.attributes.aSize.needsUpdate = true;
  let sn = 0;
  for (let i = smokes.length - 1; i >= 0; i--) { const p = smokes[i]; p.age += dt * OPT.speed; if (p.age >= p.life) { smokes[i] = smokes[smokes.length - 1]; smokes.pop(); continue; } p.p.addScaledVector(p.v, dt * OPT.speed); p.v.multiplyScalar(Math.max(0, 1 - 0.6 * dt)); }
  for (const p of smokes) { const u = p.age / p.life; sPos[sn * 3] = p.p.x; sPos[sn * 3 + 1] = p.p.y; sPos[sn * 3 + 2] = p.p.z; sCol[sn * 4] = p.shade; sCol[sn * 4 + 1] = p.shade * 0.95; sCol[sn * 4 + 2] = p.shade * 0.9; sCol[sn * 4 + 3] = p.alpha * Math.min(1, u / 0.15) * (1 - u); sSize[sn] = p.s * (0.5 + 1.6 * u); sn++; }
  sGeo.setDrawRange(0, sn); sGeo.attributes.position.needsUpdate = true; sGeo.attributes.aColor.needsUpdate = true; sGeo.attributes.aSize.needsUpdate = true;
  domePool.forEach(d => { if (!d.m.visible) return; d.t += dt * OPT.speed; const u = d.t / d.life; if (u >= 1) { d.m.visible = false; return; } d.m.scale.setScalar(Math.max(0.0003, d.size * (1 - Math.pow(1 - u, 3)))); d.m.material.opacity = (1 - u) * 0.5; });
  linePool.forEach(l => { if (!l.m.visible) return; l.t += dt * OPT.speed; if (!l.held && l.t >= l.life) { l.m.visible = false; return; } l.m.geometry.setDrawRange(0, Math.max(2, Math.ceil(l.n * Math.min(1, l.t / l.grow)))); l.m.material.opacity = l.held ? 1 : Math.min(1, (l.life - l.t) / 1.2); if (!l.held && l.life - l.t < 0) l.m.visible = false; });
  if (!S.ev) { earthU.uStainCol.value.w = ease(earthU.uStainCol.value.w, stainT, 1.2, dt); earthU.uHeat.value.y = ease(earthU.uHeat.value.y, earthU.uHeat.value.x > 0 ? 0.3 : 0, 1.5, dt); }
  updateBars(dt);
  ringPool.forEach(r => { if (!r.m.visible) return; r.t += dt * OPT.speed; const u = r.t / r.life; if (u >= 1) { r.m.visible = false; return; } const e = 1 - Math.pow(1 - u, 3); r.m.scale.setScalar(Math.max(0.0005, r.size * e)); r.m.material.opacity = (1 - u) * 0.85; });

  // countries: light, tint, borders
  countries.forEach(c => {
    c.light = ease(c.light, c.lightT, 1.6, dt); c.tintA = ease(c.tintA, c.tintAT, 2, dt); c.pulse = ease(c.pulse, 0, 0.5, dt); c.col.lerp(c.colT, 1 - Math.exp(-3 * dt));
    const fl = c.flick ? 1 - c.flick * 0.45 * (0.5 + 0.5 * Math.sin(t * 31 + c.i) * Math.sin(t * 17.3)) : 1;
    earthU.uL.value[c.i] = c.light * fl; earthU.uT.value[c.i].set(c.tint.r, c.tint.g, c.tint.b, c.tintA * fl);
    const active = S.ev && (S.ev.A === c || S.ev.B === c), hot = S.country === c || S.hoverC === c;
    c.line.material.color.copy(c.col).multiplyScalar((active ? 1.5 + 0.5 * Math.sin(t * 6) : hot ? 1.5 : 0.85) * fl); c.line.material.opacity = active || hot ? 1 : 0.7;
  });

  // globe orientation
  if (!S.dragging) { if (S.tYaw != null) S.yaw = ease(S.yaw, S.tYaw, 2.6, dt); else { S.vel = ease(S.vel, 0, 2.5, dt); S.yaw += (S.vel + (S.mode === 'home' || S.mode === 'watch' ? 0.04 * mo : 0)) * dt; } }
  S.pitch = ease(S.pitch, S.tPitch, 2.6, dt); S.tilt = ease(S.tilt, S.tTilt, 1.8, dt); globe.rotation.set(S.pitch - S.tilt, S.yaw, 0);

  // menu bodies
  const slow = S.hover >= 0 ? 0.04 : 1; S.orbitSp = ease(S.orbitSp, 0.11 * slow * mo, 3.5, dt); S.orbitA += S.orbitSp * dt;
  const showMenu = S.mode === 'home' && !S.ev && S.tDist > 4 ? 1 : 0;
  sats.forEach((g, i) => { const a = S.orbitA + i / sats.length * Math.PI * 2; g.position.set(Math.cos(a) * ORBIT_R, 0, Math.sin(a) * ORBIT_R); const u = g.userData;
    u.hov = ease(u.hov, S.hover === i ? 1 : 0, 9, dt); u.vis = ease(u.vis, showMenu * S.boot, 5, dt); g.scale.setScalar((0.9 + u.hov * 0.55) * (0.3 + 0.7 * u.vis)); g.visible = u.vis > 0.02;
    u.body.rotation.y = t * 0.8 + i; u.body.rotation.x = t * 0.5; u.cage.rotation.copy(u.body.rotation); u.hoop.rotation.set(Math.PI / 2 + Math.sin(t * 0.6 + i) * 0.5, t * (0.5 + u.hov * 2.5), 0);
    u.body.material.emissiveIntensity = 0.35 + u.hov * 0.7; u.label.material.opacity = (0.82 + u.hov * 0.18) * u.vis; const ls = portrait ? 1.5 : 1.05; u.label.scale.set(ls, ls * 192 / 1024, 1); u.hit.scale.setScalar(showMenu ? 1 : 0.001); });
  orbit.children[0].material.opacity = 0.35 * sats[0].userData.vis; orbit.children[1].material.opacity = 0.5 * sats[0].userData.vis;

  // camera
  S.dist = ease(S.dist, S.tDist, S.boot < 1 ? 1.4 : 2.4, dt); const zoom = THREE.MathUtils.clamp((HOME_DIST() - S.dist) / (HOME_DIST() - 1.4), 0, 1); const far = 1 - zoom;
  const evOn = !!S.ev, panelOn = !el.panel.hidden && !(evOn && S.mode === 'watch');
  const side = portrait ? 0 : evOn ? -0.2 * (S.dist - 1) : panelOn ? 0.2 * (S.dist - 1) : 0, low = evOn ? (portrait ? -0.34 * (S.dist - 1) : 0.05 * (S.dist - 1)) : (portrait && panelOn) ? -0.24 * (S.dist - 1) : 0;
  S.shake = ease(S.shake, 0, 5, dt); const sh = S.shake * 0.006 * (S.dist - 0.9) * mo;
  camera.position.set(S.px * 0.35 * far + side * 0.3 + rnd(-sh, sh), (0.55 - S.py * 0.2) * far + (S.boot < 1 ? (1 - S.boot) * 5 : 0) + rnd(-sh, sh), S.dist);
  camLook.set(ease(camLook.x, side, 3, dt), ease(camLook.y, (portrait ? -0.1 : 0.02) * far + low + Math.sin(S.tilt) * 0.95, 3, dt), ease(camLook.z, Math.cos(S.tilt) * Math.min(1, S.tilt * 4), 3, dt)); camera.lookAt(camLook);
  earthU.uAmbient.value = 0.25 + zoom * 0.2; earthU.uTime.value = S.t; cloudU.uOff.value = earthU.uCloudU.value = S.t * 0.00035; earthU.uCloudAmt.value = cloudU.uAmt.value; earthU.uDim.value = ease(earthU.uDim.value, S.ev ? 0.62 : 1, 2, dt); cloudDim = ease(cloudDim, S.ev ? 0.25 : 1, 2, dt); cloudU.uAmt.value = ease(cloudU.uAmt.value, OPT.clouds ? earthU.uReady.value * THREE.MathUtils.clamp(1 - zoom * 1.7, 0, 1) * cloudDim : 0, 3, dt);
  coneMat.uniforms.uAmt.value = far; hall.userData.lens.visible = far > 0.35; pMat.uniforms.uPx.value = renderer.getPixelRatio() * innerHeight / 800 * (4.2 + 4.4 / (S.dist - 0.55)); sMat.uniforms.uPx.value = pMat.uniforms.uPx.value * 2.2;
  bloom.strength = 0.5 + zoom * 0.15;

  // world-anchored name tag on hover
  const tc = !S.ev && S.hoverC && S.hoverC !== S.country ? S.hoverC : null;
  if (tc) { wp.copy(tc.dir).multiplyScalar(1.01).applyEuler(globe.rotation).project(camera); el.tagName.textContent = tc.name; el.tagSub.textContent = tc.last ? TYPES[tc.last].label : '';
    el.tag.style.transform = `translate(${Math.round(Math.max(12, Math.min((wp.x * 0.5 + 0.5) * innerWidth + 18, innerWidth - 200)))}px, ${Math.round(Math.max(96, (-wp.y * 0.5 + 0.5) * innerHeight - 56))}px)`; }
  el.tag.classList.toggle('on', !!tc);
  composer.render(); requestAnimationFrame(frame);
}

async function tex(url, srgb) { let src = url; try { const r = await fetch(url); src = URL.createObjectURL(await r.blob()); } catch (e) {} const t = await new THREE.TextureLoader().loadAsync(src); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t; }
resize();
(document.fonts && document.fonts.load ? document.fonts.load('700 92px "Saira Condensed"').catch(() => {}) : Promise.resolve()).then(() => { buildMenu(); applyOptions(); renderPanel(); document.body.classList.add('ready'); frame(); });
Promise.all([tex('tex/land.jpg', true), tex('tex/sea.jpg', true), tex('tex/pack.jpg'), tex('tex/nrm.jpg'), tex('tex/clouds.jpg'), tex('tex/med-a.jpg', true), tex('tex/med-b.jpg')]).then(([a, s, p, n, c, ma, mb]) => {
  [a, s, p, n, c].forEach(t => { t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; });
  earthU.uLand.value = a; earthU.uSea.value = s; earthU.uPack.value = p; earthU.uNrm.value = n; earthU.uCloud.value = cloudU.uMap.value = c; earthU.uMedA.value = ma; earthU.uMedB.value = mb;
  const t0 = performance.now(); (function fade() { earthU.uReady.value = Math.min(1, (performance.now() - t0) / 1200); if (earthU.uReady.value < 1) requestAnimationFrame(fade); })();
});
const byKey = k => countries.find(c => c.id === String(k) || c.name.toLowerCase() === String(k).toLowerCase());
function playEvent(e) { if (!TYPES[e.type]) return false; const a = (e.actors || []).map(byKey).filter(Boolean); play(e.type, a[0], a[1], { year: e.year, label: e.label, line: e.line, solo: a.length === 1 && !!e.solo }); return true; }
fetch('match.json').then(r => r.json()).then(m => { m.events = m.events.filter(e => e.y <= END); MATCH = m; countries.forEach(c => { c.iso = m.ids[c.id] || null; }); showYear(); renderPanel(); }).catch(() => {});
window.__ai = { ready: () => earthU.uReady.value >= 1, earthU, play, playEvent, setMode, countries, S, TYPES, OPT, playMatch(i) { S.mi = i; nextMatchEvent(); }, match: () => MATCH };
