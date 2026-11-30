// Record of how the data was made, as it ran in the design session. It reads and writes fixed paths on that machine.
// Not a build step. See the README of this prototype.
import fs from 'fs';
import {feature} from 'topojson-client';
import {geoContains, geoBounds} from 'd3-geo';
const topo = JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-110m.json'));
const fc = feature(topo, topo.objects.countries).features.map(f=>({f, id:f.id, name:f.properties.name, b:geoBounds(f)}));
const pilot = {'724':'Spain','250':'France','380':'Italy','705':'Slovenia','191':'Croatia','070':'Bosnia and Herzegovina','499':'Montenegro','008':'Albania','300':'Greece','792':'Türkiye','196':'Cyprus','760':'Syria','422':'Lebanon','376':'Israel','275':'Palestine','818':'Egypt','434':'Libya','788':'Tunisia','012':'Algeria','504':'Morocco'};
const ids = Object.keys(pilot);
function inB(b,lon,lat){const [[w,s],[e,n]]=b; if(lat<s||lat>n) return false; return w<=e ? (lon>=w&&lon<=e) : (lon>=w||lon<=e);}
function find(lon,lat){for(const c of fc){ if(inB(c.b,lon,lat) && geoContains(c.f,[lon,lat])) return c;} return null;}
const pts=[]; 
const N=52000, ga=Math.PI*(3-Math.sqrt(5));
for(let i=0;i<N;i++){const y=1-2*(i+.5)/N; const lat=Math.asin(y)*180/Math.PI; let lon=((i*ga)*180/Math.PI)%360; if(lon>180) lon-=360;
  const c=find(lon,lat); if(!c) continue; if(c.id==='010') continue; // skip Antarctica
  pts.push(Math.round(lat*50), Math.round(lon*50), ids.indexOf(c.id));}
// denser extra sampling over the Mediterranean box so small countries get dots
const seen=new Set();
for(let lat=18; lat<=52; lat+=0.55) for(let lon=-14; lon<=46; lon+=0.55/Math.cos(lat*Math.PI/180)){
  const c=find(lon,lat); if(!c) continue; const k=ids.indexOf(c.id); if(k<0) continue;
  pts.push(Math.round(lat*50), Math.round(lon*50), k);}
const counts={}; for(let i=2;i<pts.length;i+=3) counts[pts[i]]=(counts[pts[i]]||0)+1;
console.log('points',pts.length/3, ids.map((id,k)=>pilot[id]+':'+(counts[k]||0)).join(' '));
fs.writeFileSync('data.json', JSON.stringify({names:ids.map(i=>pilot[i]), pts}));
