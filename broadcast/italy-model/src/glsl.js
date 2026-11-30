// Shaders for the realistic look. Land and sea are computed per screen pixel from smooth fields
// (height, distance to coast, border and water), so nothing is a stretched picture and nothing pixelates.
export const NOISE = `
float hash21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
vec2 hash22(vec2 p){ float n=hash21(p); return vec2(n,hash21(p+n+17.17)); }
float vnoise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(hash21(i),hash21(i+vec2(1,0)),f.x),mix(hash21(i+vec2(0,1)),hash21(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return vnoise(p)*0.55+vnoise(p*2.13+3.7)*0.3+vnoise(p*4.31+9.1)*0.15; }
float hexD(vec2 p){ p=abs(p); return max(dot(p,vec2(0.5,0.8660254)),p.x); }
vec4 cubicW(float v){ vec4 n=vec4(1.0,2.0,3.0,4.0)-v; vec4 s=n*n*n; float x=s.x; float y=s.y-4.0*s.x; float z=s.z-4.0*s.y+6.0*s.x; float w=6.0-x-y-z; return vec4(x,y,z,w)/6.0; }
vec4 texBi(sampler2D t,vec2 uv,vec2 sz){ vec2 st=uv*sz-0.5; vec2 f=fract(st); st-=f; vec4 xc=cubicW(f.x),yc=cubicW(f.y); vec4 c=st.xxyy+vec2(-0.5,1.5).xyxy; vec4 s=vec4(xc.xz+xc.yw,yc.xz+yc.yw); vec4 off=(c+vec4(xc.yw,yc.yw)/s)/sz.xxyy;
  float sx=s.x/(s.x+s.y), sy=s.z/(s.z+s.w); return mix(mix(texture2D(t,off.yw),texture2D(t,off.xw),sx),mix(texture2D(t,off.yz),texture2D(t,off.xz),sx),sy); }
float aa(float x){ return clamp(x/max(fwidth(x),1e-6)+0.5,0.0,1.0); }
float lineAt(float x,float fw,float wpx){ return clamp(wpx*0.5+0.5-abs(x)/max(fw,1e-6),0.0,1.0); }
float stripes(float c,float px,float wpx){ float lod=log2(max(px,1e-7)*400.0); float l=floor(lod),f=lod-l; float b=exp2(l)/400.0; float p0=6.0*b,p1=12.0*b; float w=wpx*px;
  float a0=abs(fract(c/p0)-0.5)*p0, a1=abs(fract(c/p1)-0.5)*p1; return mix(1.0-smoothstep(w*0.5,w*0.5+px,a0),1.0-smoothstep(w*0.5,w*0.5+px,a1),f); }
`;

// One sky and one sun for everything, so land, water and buildings sit in the same light.
export const SKY = `
vec3 skyCol(vec3 d){ float t=clamp(d.y,0.0,1.0); return mix(vec3(0.62,0.74,0.88),vec3(0.16,0.36,0.78),pow(t,0.55))*0.9; }
vec3 shade(vec3 alb,vec3 N,vec3 sun,float sh,float ao){ float ndl=max(dot(N,sun),0.0); vec3 amb=mix(vec3(0.30,0.27,0.24),vec3(0.42,0.56,0.86),N.y*0.5+0.5)*0.50;
  return alb*(vec3(1.0,0.93,0.80)*1.55*ndl*sh+amb*ao); }
`;

export const LAND_V = `
attribute float aDelay; uniform float uBuild; varying vec2 vUv2; varying vec3 vPosM,vW; varying float vDelay;
void main(){ vUv2=uv; vDelay=aDelay; vPosM=position; vec3 t=position; float rise=smoothstep(0.0,1.0,(uBuild*1.7-aDelay)/0.7);
  t.y=max(t.y,0.0)*rise*(1.0+0.22*sin(rise*3.14159)); vec4 w=modelMatrix*vec4(t,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`;

export const LAND_F = `
uniform sampler2D uHt,uFld,uMasks,uScar,uLight; uniform vec2 uHtSize,uFldSize,uMaskSize; uniform float uK,uPaint,uSea,uTime,uSplit,uFrontZ,uGold,uLeft; uniform vec3 uSun;
varying vec2 vUv2; varying vec3 vPosM,vW; varying float vDelay;
const float SX=2.079, SZ=2.6;
${NOISE}
${SKY}
float H(vec2 uv){ vec4 t=texBi(uHt,uv,uHtSize); return (t.r*65280.0+t.g*255.0)/65535.0*12000.0-6000.0; }
void main(){
  vec2 uv=vUv2, p=vPosM.xz; float px=max(length(dFdx(p)),length(dFdy(p)));
  vec3 F=texBi(uFld,uv,uFldSize).rgb; float sdC=(F.r-0.5)*24.0, sdI=(F.g-0.5)*24.0, wpx=(1.0-F.b)*12.0; float wu=SX/uFldSize.x;
  float h=H(uv); vec2 e=1.0/uHtSize;
  float hx=H(uv+vec2(e.x,0.0))-H(uv-vec2(e.x,0.0)), hz=H(uv-vec2(0.0,e.y))-H(uv+vec2(0.0,e.y));
  vec3 N=normalize(vec3(-hx*uK/(2.0*e.x*SX),1.0,-hz*uK/(2.0*e.y*SZ)));
  float lat=48.2-(p.y/SZ+0.5)*13.2; float land=aa(sdC), italy=aa(sdI);
  float n1=fbm(p*9.0), n2=fbm(p*38.0+7.3), n3=fbm(p*210.0+2.1), n4=vnoise(p*1300.0);
  float slope=1.0-N.y;

  // ---- ground cover, blended softly
  float arid=clamp(smoothstep(43.2,38.5,lat)*0.85+(n1-0.5)*0.6,0.0,1.0);
  float hb=h+(n2-0.5)*220.0, tl=(45.5-lat)*70.0;
  vec3 grass=mix(vec3(0.40,0.52,0.23),vec3(0.50,0.57,0.27),n3), dry=mix(vec3(0.69,0.62,0.39),vec3(0.60,0.57,0.34),n3);
  vec3 col=mix(grass,dry,arid*0.85);
  float wHill=smoothstep(120.0,330.0,hb), wWood=smoothstep(430.0,720.0,hb)*(1.0-arid*0.35), wRock=max(smoothstep(1500.0,2000.0,hb-tl),smoothstep(0.10,0.22,slope)*smoothstep(500.0,1100.0,h)), wSnow=smoothstep(-200.0,180.0,hb-(2600.0+(45.5-lat)*120.0))*(1.0-smoothstep(0.16,0.30,slope)*0.7);
  { // farmland: plots of slightly different crops, thin hedges, rows close up
    vec2 q=p*440.0, g0=floor(q); float d1=9.0,d2=9.0; vec2 idc=vec2(0.0);
    for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 g=g0+vec2(float(i),float(j)); vec2 o=g+0.5+0.84*(hash22(g)-0.5); float d=length(q-o); if(d<d1){ d2=d1; d1=d; idc=g; } else if(d<d2){ d2=d; } }
    float hs=hash21(idc+3.1), pq=px*440.0; float show=smoothstep(1.6,4.0,1.0/pq)*(1.0-wHill);
    vec3 pc=hs<0.3?col*vec3(0.84,0.98,0.80):hs<0.55?mix(col,vec3(0.76,0.70,0.36),0.6):hs<0.8?col*vec3(1.08,1.06,0.92):mix(col,vec3(0.52,0.42,0.30),0.6);
    float ang=hs*3.14159; float rows=0.5+0.5*sin(dot(q,vec2(cos(ang),sin(ang)))*17.0); float showR=smoothstep(4.0,9.0,(6.2832/17.0)/pq); pc*=1.0-0.07*rows*showR;
    float hedge=1.0-smoothstep(0.6*max(pq,0.02),1.6*max(pq,0.02),d2-d1);
    col=mix(col,pc,show*0.85); col=mix(col,vec3(0.20,0.30,0.14),hedge*show*0.55); }
  col=mix(col,mix(vec3(0.36,0.47,0.22),vec3(0.60,0.55,0.34),arid),wHill);
  vec3 wood=mix(vec3(0.16,0.28,0.14),vec3(0.27,0.33,0.16),arid*0.8)*(0.9+0.25*n3);
  float canopy=0.0, crown=0.0;
  { vec2 q=p*760.0, g=floor(q); vec2 o=g+0.5+0.5*(hash22(g)-0.5); float r=0.36+0.16*hash21(g+9.0), pq=px*760.0; float show=smoothstep(2.0,5.0,1.0/pq);
    float d=length(q-o)/r; crown=(1.0-smoothstep(0.75,1.05,d))*show; canopy=crown*(1.0-d*d*0.6); vec2 dir=normalize(q-o+1e-4);
    wood*=mix(1.0,0.62+0.55*canopy+0.22*dot(dir,vec2(-0.7,0.7))*crown,show);
    float sparse=wHill*(1.0-wWood)*step(0.66,hash21(g+1.7)); col=mix(col,wood,sparse*crown); }
  col=mix(col,wood,wWood);
  vec3 rock=mix(vec3(0.52,0.49,0.44),vec3(0.42,0.40,0.38),n3)*(0.92+0.16*n4);
  col=mix(col,rock,wRock); col=mix(col,vec3(0.93,0.95,0.98),wSnow);
  float beach=(1.0-smoothstep(0.6,1.7,sdC))*(1.0-smoothstep(40.0,110.0,h)); col=mix(col,vec3(0.86,0.80,0.63)*(0.95+0.1*n4),beach);
  col*=0.93+0.14*n4*(1.0-wSnow);
  col=pow(col,vec3(2.2));

  // ---- what happens to the country shows on the land
  { float line=(uFrontZ-0.08*p.x)-p.y; float sideN=smoothstep(-0.01,0.01,line); vec3 c0=col;
    col=mix(c0,mix(c0*vec3(1.16,0.86,0.70),c0*vec3(0.80,0.92,1.16),sideN),uSplit*italy*0.55);
    col=mix(col,vec3(0.02),uSplit*italy*(1.0-smoothstep(0.002,0.006,abs(line)))*0.7);
    float sc=texBi(uScar,uv,vec2(1024.0)).r+(n2-0.5)*0.25; col=mix(col,vec3(0.10,0.075,0.055)*(0.7+0.6*n4),smoothstep(0.25,0.6,sc)*0.9); col=mix(col,vec3(0.012,0.011,0.012),smoothstep(0.62,0.9,sc)*0.9);
    col=mix(col,col*vec3(1.10,1.12,0.70),uGold*italy*(1.0-wHill)*(1.0-smoothstep(0.2,0.42,p.y))*0.8);
    float l2=dot(col,vec3(0.3,0.59,0.11)); col=mix(col,vec3(l2)*vec3(1.0,0.97,0.92),smoothstep(0.28,0.46,p.y)*uLeft*italy*0.8); }

  // ---- light: a warm sun, a blue sky, soft shade in the valleys
  vec2 dq=vec2(vnoise(p*620.0+vec2(1.7,0.0))-vnoise(p*620.0-vec2(1.7,0.0)),vnoise(p*620.0+vec2(0.0,1.7))-vnoise(p*620.0-vec2(0.0,1.7)))*smoothstep(0.004,0.0006,px);
  vec3 Nd=normalize(N+vec3(-dq.x,0.0,-dq.y)*(0.10+0.5*wRock+0.25*wWood*(1.0-crown))*(1.0-wSnow*0.7)+vec3(0.0,0.0,0.0));
  vec4 L=texBi(uLight,uv,uHtSize); float shadow=L.r, ao=L.g*(1.0-0.22*wWood*(1.0-canopy));
  vec3 lit=shade(col,Nd,uSun,shadow,ao);

  // ---- rivers and lakes
  vec3 V=normalize(cameraPosition-vW); float fwW=fwidth(wpx); float riv=clamp((1.25-wpx)/max(fwW,1e-6)+0.5,0.0,1.0);
  { float fr=0.03+0.97*pow(1.0-max(V.y,0.0),5.0); vec3 rc=mix(vec3(0.035,0.14,0.17),skyCol(reflect(-V,vec3(0.0,1.0,0.0))),fr*0.9); lit=mix(lit,rc,riv); }

  // ---- the neighbours: the same land, bleached
  float lum=dot(lit,vec3(0.3,0.59,0.11)); lit=mix(mix(vec3(lum),vec3(0.40,0.40,0.39),0.4),lit,italy);
  float bl=(1.0-smoothstep(0.5,1.6,abs(sdI)))*aa(sdC-1.0); lit=mix(lit,lit*0.55,bl*0.5);

  // ---- sea: colour from depth, small moving ripples, sky and sun on the surface, foam at the shore
  float depth=max(-h,0.0);
  vec2 wp=p*520.0; float tt=uTime*0.5; float rip=smoothstep(0.0030,0.0007,px);
  float w0=vnoise(wp+vec2(tt,tt*0.6))+0.5*vnoise(wp*2.3-vec2(tt*0.8,-tt*0.5));
  float wx=vnoise(wp+vec2(0.4,0.0)+vec2(tt,tt*0.6))+0.5*vnoise((wp+vec2(0.4,0.0))*2.3-vec2(tt*0.8,-tt*0.5))-w0;
  float wz=vnoise(wp+vec2(0.0,0.4)+vec2(tt,tt*0.6))+0.5*vnoise((wp+vec2(0.0,0.4))*2.3-vec2(tt*0.8,-tt*0.5))-w0;
  vec3 Nw=normalize(vec3(-wx*0.42*rip,1.0,-wz*0.42*rip));
  float fres=0.02+0.98*pow(1.0-max(dot(Nw,V),0.0),5.0); vec3 R=reflect(-V,Nw); R.y=abs(R.y);
  vec3 body=mix(vec3(0.045,0.30,0.31),vec3(0.012,0.095,0.20),1.0-exp(-depth/55.0)); body=mix(body,vec3(0.004,0.035,0.11),1.0-exp(-depth/1100.0));
  vec3 sand=pow(vec3(0.86,0.80,0.63),vec3(2.2))*0.75; body=mix(sand,body,1.0-exp(-depth/7.0));
  body*=0.5+0.8*max(dot(Nw,uSun),0.0);
  vec3 sea=mix(body,skyCol(R),fres*0.8)+vec3(1.0,0.93,0.80)*pow(max(dot(R,uSun),0.0),300.0)*3.0*rip;
  float cdf=texBi(uMasks,uv,uMaskSize).b*0.0344; float dsea=mix(-sdC*wu,cdf,smoothstep(0.0045,0.0085,cdf));
  float foam=(1.0-smoothstep(0.0003,0.0011+0.0005*sin(uTime*0.9+n2*14.0),dsea))*(0.55+0.45*vnoise(p*2400.0+uTime*0.3)); sea=mix(sea,vec3(0.80,0.84,0.86),foam*0.85);

  vec3 outc=mix(sea,lit,land);

  // ---- before the paint: bare plaster
  float paint=mix(smoothstep(0.1,0.9,uSea),smoothstep(0.0,1.0,(uPaint*1.7-vDelay)/0.5),land);
  vec3 plaster=shade(vec3(0.55,0.54,0.51),N,uSun,shadow,ao); outc=mix(plaster,outc,paint);
  gl_FragColor=vec4(outc,1.0);
}`;

// Miniatures: clean shapes in the same sun and sky. Windows and arcades are drawn by rule, glass reflects the sky.
export const TOON_V = `
attribute float aPart; uniform float uSeed; uniform vec3 uSun;
varying vec3 vNw,vNL,vL,vCol,vIC,vWp; varying float vSeed,vPart;
void main(){ vec3 n=normal; vec3 sc=vec3(1.0); float sd=uSeed; vIC=vec3(1.0); vec4 p=vec4(position,1.0);
  #ifdef USE_INSTANCING
    sc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));
    sd=fract(sin(dot(instanceMatrix[3].xz,vec2(127.1,311.7)))*43758.5453); p=instanceMatrix*p; n=mat3(instanceMatrix)*(n/(sc*sc));
  #endif
  #ifdef USE_INSTANCING_COLOR
    vIC=instanceColor;
  #endif
  #ifdef USE_COLOR
    vCol=color.rgb;
  #else
    vCol=vec3(1.0);
  #endif
  vec4 w=modelMatrix*p; vWp=w.xyz; vNw=normalize(mat3(modelMatrix)*n); vNL=normal; vL=position*sc; vSeed=sd; vPart=aPart;
  gl_Position=projectionMatrix*viewMatrix*w; }`;

export const TOON_F = `
uniform vec3 uColor,uSun; uniform float uMode,uWinW,uWinH,uArc,uFlat,uAoH,uGloss;
varying vec3 vNw,vNL,vL,vCol,vIC,vWp; varying float vSeed,vPart;
${SKY}
float aaS(float x){ return clamp(x/max(fwidth(x),1e-6)+0.5,0.0,1.0); }
void main(){ vec3 N=normalize(vNw); if(!gl_FrontFacing) N=-N; float part=floor(vPart+0.5); vec3 V=normalize(cameraPosition-vWp);
  vec3 col=part<0.5?uColor*vCol*vIC:part<1.5?vCol:part<2.5?vCol*(0.86+0.28*vSeed):part<3.5?vCol:uColor*vCol*vIC;
  float burnt=step(dot(vIC,vec3(0.3333)),0.08); col=mix(col,col*vec3(0.20,0.17,0.16),burnt*step(0.5,part));
  float vert=step(abs(vNL.y),0.35); float glassK=0.0;
  if(uMode>0.5&&uMode<1.5){ // windows on walls, glass fronts
    float u=abs(vNL.x)>abs(vNL.z)?vL.z:vL.x; vec2 g=vec2(u/uWinW+0.5,vL.y/uWinH+0.15); vec2 f=fract(g)-0.5; float fw=fwidth(g.x)+fwidth(g.y); float show=1.0-smoothstep(0.22,0.55,fw);
    float win=aaS(0.21-abs(f.x))*aaS(0.27-abs(f.y))*show*vert*step(3.5,part); col=mix(col,vec3(0.035,0.045,0.07),win*0.92); col*=1.0-0.12*(1.0-show)*vert*step(3.5,part); glassK=win*0.6;
    float glass=step(2.5,part)*step(part,3.5)*vert; vec2 gg=vec2(u/(uWinW*0.8),vL.y/(uWinH*0.8)); vec2 gf=abs(fract(gg)-0.5); float mull=max(aaS(gf.x-0.42),aaS(gf.y-0.42))*(1.0-smoothstep(0.25,0.6,fwidth(gg.x)+fwidth(gg.y)));
    col=mix(col,mix(vec3(0.05,0.10,0.15),vec3(0.55,0.58,0.60),mull),glass); glassK=max(glassK,glass*(1.0-mull)); }
  if(uMode>1.5){ // arcades round a drum or along a wall
    float u=uMode>2.5?(abs(vNL.x)>abs(vNL.z)?vL.z:vL.x)*uArc:atan(vL.z,vL.x)*uArc; vec2 g=vec2(u,vL.y/uWinH); vec2 f=fract(g)-0.5; float fw=fwidth(g.x)+fwidth(g.y); float show=1.0-smoothstep(0.25,0.6,fw);
    float arch=max(aaS(0.28-abs(f.x))*aaS(0.05-f.y)*aaS(f.y+0.36),aaS(0.28-length(vec2(f.x,f.y-0.05))));
    col=mix(col,col*vec3(0.10,0.09,0.10),arch*show*vert*0.9); col*=1.0-0.12*(1.0-show)*vert; }
  float ao=uAoH>0.0?mix(0.62,1.0,smoothstep(0.0,uAoH,vL.y)):1.0;
  vec3 o=uFlat>0.5?col*1.3:shade(col,N,uSun,1.0,ao);
  float gl=max(glassK,uGloss); if(gl>0.0){ float fr=0.05+0.95*pow(1.0-max(dot(N,V),0.0),5.0); vec3 R=reflect(-V,N); R.y=abs(R.y); o=mix(o,skyCol(R),gl*(0.25+0.75*fr))+vec3(1.0,0.93,0.80)*pow(max(dot(R,uSun),0.0),90.0)*2.0*gl; }
  gl_FragColor=vec4(o,1.0); }`;

// Sun shadows drawn as exact flat shapes on the ground under each miniature.
export const SHADOW_V = `
uniform vec3 uSun; uniform float uBase;
void main(){ vec4 w; float base=uBase;
  #ifdef USE_INSTANCING
    w=modelMatrix*instanceMatrix*vec4(position,1.0); base=(modelMatrix*instanceMatrix*vec4(0.0,0.0,0.0,1.0)).y;
  #else
    w=modelMatrix*vec4(position,1.0);
  #endif
  float t=max(0.0,w.y-base)/uSun.y; w.xz-=uSun.xz*t; w.y=base+0.0005; gl_Position=projectionMatrix*viewMatrix*w; }`;
export const SHADOW_F = `uniform float uA; void main(){ gl_FragColor=vec4(0.004,0.008,0.03,uA); }`;

// Air between the eye and the model: far things go paler and bluer, measured against where the camera is looking.
export const HAZE_F = `
uniform sampler2D tDiffuse,tDepth; uniform float uNear,uFar,uFocus; uniform vec3 uTint; varying vec2 vUv;
float lin(float d){ float z=d*2.0-1.0; return 2.0*uNear*uFar/(uFar+uNear-z*(uFar-uNear)); }
void main(){ vec4 c=texture2D(tDiffuse,vUv); float d=lin(texture2D(tDepth,vUv).x); float k=clamp((d/uFocus-0.9)*0.13,0.0,0.30)*step(d,uFar*0.9);
  gl_FragColor=vec4(mix(c.rgb,vec3(0.52,0.62,0.78),k)*uTint,1.0); }`;

export const SOFT_F = (axis) => `uniform sampler2D tDiffuse; uniform float h,v,r; varying vec2 vUv; void main(){ float amt=max(0.0,abs(r-vUv.y)-0.30); vec2 d=${axis === 'h' ? 'vec2(h*amt,0.0)' : 'vec2(0.0,v*amt)'}; vec4 s=vec4(0.0);
  s+=texture2D(tDiffuse,vUv-4.0*d)*0.051; s+=texture2D(tDiffuse,vUv-3.0*d)*0.0918; s+=texture2D(tDiffuse,vUv-2.0*d)*0.12245; s+=texture2D(tDiffuse,vUv-d)*0.1531; s+=texture2D(tDiffuse,vUv)*0.1633;
  s+=texture2D(tDiffuse,vUv+d)*0.1531; s+=texture2D(tDiffuse,vUv+2.0*d)*0.12245; s+=texture2D(tDiffuse,vUv+3.0*d)*0.0918; s+=texture2D(tDiffuse,vUv+4.0*d)*0.051; gl_FragColor=vec4(s.rgb,1.0); }`;
export const PASS_V = 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }';
