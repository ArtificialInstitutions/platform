# Cuts a match-6 record down to what the page reads and writes data.js: the events, the governed countries' series,
# every country's course (`countries`), the news from elsewhere, and the outline of every country the map has.
# Run: python3 prepare.py <match.json> <out folder>     (needs ../../world-1/src/geo.py with its map files, and pycountry)
import sys, json, math
sys.path.insert(0, '../../world-1/src')
import geo, pycountry

d = json.load(open(sys.argv[1]))
seats = set(d['names'])
codes = d['countries']['codes']


def thin(ring, tol):
    out = [ring[0]]
    for p in ring[1:-1]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= tol: out.append(p)
    out.append(ring[-1]); return out


def area(r):
    return abs(sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1))) / 2


shapes, centre = {}, {}
for name, cid, polys in geo.countries():
    try: code = pycountry.countries.get(numeric=str(cid).zfill(3)).alpha_3
    except Exception: continue
    if code not in codes: continue
    rings = []
    for p in polys:
        ring = p[0] if isinstance(p[0][0], (list, tuple)) else p
        lons = [q[0] for q in ring]
        if code == 'FRA' and (min(lons) < -20 or max(lons) > 20): continue      # overseas parts
        if code == 'ESP' and min(lons) < -12: continue                            # the Canaries
        if max(lons) - min(lons) > 180: continue                                  # pieces that cross the date line
        ring = thin([[round(x, 2), round(y, 2)] for x, y in ring], 0.05 if code in seats else 0.22)
        if len(ring) >= (8 if code in seats else 5): rings.append(ring)
    if not rings: continue
    rings.sort(key=area, reverse=True)
    rings = rings[:40 if code in seats else 4]
    big = rings[0]
    shapes[code] = rings
    centre[code] = [round(sum(p[0] for p in big) / len(big), 2), round(sum(p[1] for p in big) / len(big), 2)]
centre.update(dict(EGY=[30.0, 27.0], ESP=[-3.6, 40.2], FRA=[2.5, 46.6], GRC=[22.3, 39.3], ITA=[12.6, 42.6], MAR=[-6.3, 32.0], TUN=[9.4, 34.6], TUR=[34.5, 39.0]))

ev = []
for e in d['events']:
    if e['type'] == 'decision': continue
    da = e.get('data') or {}
    ev.append(dict(id=e['id'], y=e['year'], t=e['type'], c=e['country'], k=da.get('kind'), line=e['line'], causes=e['causes'],
                   m=da.get('below_peak_percent') or da.get('times'), measure=da.get('measure') if e['type'] == 'threshold' else None,
                   dealt=da.get('dealt'), say=da.get('measure') if e['type'] == 'policy_change' else None,
                   block=da.get('block'), target=da.get('target'), to=da.get('to') or da.get('with'), act=da.get('act'), pact=da.get('pact'),
                   because=da.get('because'), by=da.get('by'), on=da.get('on'), between=da.get('between')))
ev = [{k: v for k, v in e.items() if v is not None or k in ('c', 'k')} for e in ev]
W = d['countries']
out = dict(format=d['format'], seed=d['seed'], engine=d['engine'].split('[')[0], first_year=d['first_year'], rules=d['rules'], names=d['names'],
           seats={c: dict(government=s['government'], kind=s['declared']['kind'], constitutions=s['constitutions']) for c, s in d['seats'].items()},
           events=ev, decisions=[dict(id=e['id'], y=e['year'], c=e['country']) for e in d['events'] if e['type'] == 'decision'],
           turns=[dict(y=t['year'], c=t['country'], kind=t['kind'], why=t['why'], status=t['status']) for t in d['turns']],
           series={c: {k: [int(v) if k == 'gdp' else round(v, 3) for v in s[k]] for k in ('gdp', 'sat', 'debt', 'le')} for c, s in d['series'].items()},
           world=dict(codes=W['codes'], names=W['names'], gdp=[[int(v) for v in r] for r in W['gdp']], le=W['le'], sat=W['sat'], war=W['war']),
           elsewhere=d['elsewhere'], result=d['result'], shapes=shapes, centre=centre)
js = 'window.MATCH = ' + json.dumps(out, separators=(',', ':'), ensure_ascii=False) + ';\n'
open(sys.argv[2] + '/data.js', 'w').write(js)
print(len(shapes), 'countries with an outline;', sum(len(r) for s in shapes.values() for r in s), 'points;', len(js) // 1024, 'KB')
