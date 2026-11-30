// Record of how the data was made, as it ran in the design session. It reads and writes fixed paths on that machine.
// Not a build step. See the README of this prototype.
import fs from 'fs';
import {feature, mesh, neighbors} from 'topojson-client';
import {geoCentroid, geoDistance, geoArea} from 'd3-geo';
const t50 = JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json'));
const t110 = JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-110m.json'));
const pilot = {'724':'Spain','250':'France','380':'Italy','705':'Slovenia','191':'Croatia','070':'Bosnia and Herzegovina','499':'Montenegro','008':'Albania','300':'Greece','792':'Türkiye','196':'Cyprus','760':'Syria','422':'Lebanon','376':'Israel','275':'Palestine','818':'Egypt','434':'Libya','788':'Tunisia','012':'Algeria','504':'Morocco','470':'Malta','492':'Monaco'};
const geoms = t50.objects.countries.geometries; const nb = neighbors(geoms);
const r2 = v => Math.round(v*100)/100;
const old = JSON.parse(fs.readFileSync('data.json'));
const out = [];
const idxOf = {};
geoms.forEach((g,i)=>{ if(pilot[g.id]) idxOf[i]=g.id; });
for (const [i,id] of Object.entries(idxOf)) {
  const f = feature(t50, geoms[i]); let polys = f.geometry.type==='Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
  polys = polys.filter(p => { const c = geoCentroid({type:'Polygon',coordinates:p}); return c[0]>-11 && c[0]<50 && c[1]>18 && c[1]<54; });
  polys = polys.map(p => p.map(r => r.map(([x,y]) => [r2(x), r2(y)])));
  const g = {type:'MultiPolygon', coordinates: polys};
  const c = geoCentroid(g); let rad = 0; polys.forEach(p => p[0].forEach(pt => { rad = Math.max(rad, geoDistance(c, pt)); }));
  const oi = old.names.indexOf(pilot[id]); const pts = [];
  if (oi >= 0) for (let k=0;k<old.pts.length;k+=3) if (old.pts[k+2]===oi && !(pilot[id]==='France' && old.pts[k+1]/50 < -20)) pts.push(old.pts[k]/50, old.pts[k+1]/50);
  out.push({ id, name: pilot[id], c: [r2(c[0]), r2(c[1])], rad: Math.round(rad*1000)/1000, polys, pts,
    nb: nb[i].map(j => geoms[j].id).filter(x => pilot[x]) });
}
const wm = mesh(t110, t110.objects.countries); const world = wm.coordinates.map(l => l.map(([x,y]) => [Math.round(x*10)/10, Math.round(y*10)/10]));
fs.writeFileSync('geo.json', JSON.stringify({countries: out, world}));
console.log(out.map(c => `${c.name}(${c.pts.length/2},${c.rad},nb${c.nb.length})`).join(' '), fs.statSync('geo.json').size);
