# Cuts a match record down to what the page reads and writes it, with the outlines of the countries in the match, to data.js.
# Run: python3 prepare.py <match.json> <out folder>      (needs ../../world-1/src/geo.py and its map files for the outlines)
import sys, json, math
sys.path.insert(0, '../../world-1/src')
import geo

want = {'Egypt': 'EGY', 'Spain': 'ESP', 'France': 'FRA', 'Greece': 'GRC', 'Italy': 'ITA', 'Morocco': 'MAR', 'Tunisia': 'TUN', 'Turkey': 'TUR'}
centre = dict(EGY=[30.0, 27.0], ESP=[-3.6, 40.2], FRA=[2.5, 46.6], GRC=[22.3, 39.3], ITA=[12.6, 42.6], MAR=[-6.3, 32.0], TUN=[9.4, 34.6], TUR=[34.5, 39.0])


def thin(ring, tol=0.05):
    out = [ring[0]]
    for p in ring[1:-1]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= tol: out.append(p)
    out.append(ring[-1]); return out


shapes = {}
for name, cid, polys in geo.countries():
    if name not in want: continue
    rings = []
    for p in polys:
        ring = p[0] if isinstance(p[0][0], (list, tuple)) else p
        lons = [q[0] for q in ring]
        if name == 'France' and (min(lons) < -20 or max(lons) > 20): continue      # overseas parts
        if name == 'Spain' and min(lons) < -12: continue                            # the Canaries
        ring = thin([[round(x, 2), round(y, 2)] for x, y in ring])
        if len(ring) >= 8: rings.append(ring)
    shapes[want[name]] = rings

d = json.load(open(sys.argv[1]))
ev = []
for e in d['events']:
    if e['type'] == 'decision': continue
    da = e.get('data') or {}
    ev.append(dict(id=e['id'], y=e['year'], t=e['type'], c=e['country'], k=da.get('kind'), line=e['line'], causes=e['causes'],
                   m=da.get('below_peak_percent') or da.get('times'), measure=da.get('measure')))
out = dict(format=d['format'], seed=d['seed'], engine=d['engine'].split('[')[0], first_year=d['first_year'], rules=d['rules'], names=d['names'],
           seats={c: dict(government=s['government'], kind=s['declared']['kind'], constitutions=s['constitutions']) for c, s in d['seats'].items()},
           events=ev, decisions=[dict(id=e['id'], y=e['year'], c=e['country']) for e in d['events'] if e['type'] == 'decision'],
           turns=[dict(y=t['year'], c=t['country'], kind=t['kind'], why=t['why'], status=t['status']) for t in d['turns']],
           series={c: {k: [int(v) if k == 'gdp' else round(v, 3) for v in s[k]] for k in ('gdp', 'sat', 'debt', 'le', 'good', 'usual')} for c, s in d['series'].items()},
           result=d['result'], shapes=shapes, centre=centre)
open(sys.argv[2] + '/data.js', 'w').write('window.MATCH = ' + json.dumps(out, separators=(',', ':'), ensure_ascii=False) + ';\n')
