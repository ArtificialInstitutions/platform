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

NM = d['countries']['names']
PACT = {'non_aggression': 'non-aggression', 'defence': 'defence'}


def relation(e):
    """one of the fifteen ways two countries can touch: (film, actor, other, private, plain sentence), or None"""
    da = e.get('data') or {}; a = e.get('country'); A = NM.get(a, a)
    def n(c): return NM.get(c, c)
    if da.get('message') is not None: return ('message', a, da['to'], True, f"{A} wrote to the government of {n(da['to'])}")
    if da.get('pact') and da.get('act') == 'offered': return ('pact_offered', a, da['with'], True, f"{A} offered {n(da['with'])} a {PACT.get(da['pact'], da['pact'])} pact")
    if da.get('pact') and da.get('act') == 'agreed': return ('pact_agreed', a, da['with'], False, e['line'])
    if da.get('pact') and da.get('act') == 'left': return ('pact_left', a, da['with'], False, e['line'])
    if da.get('kind') == 'pact_broken': return ('pact_broken', a, da['with'], False, e['line'])
    if da.get('kind') == 'ally_attacked': return ('ally_attacked', a, da['ally'], False, e['line'])
    if da.get('watch'): return ('reports', a, da['watch'][0], True, f"{A} asked its officials for reports on " + ' and '.join(n(c) for c in da['watch']))
    b = da.get('block'); t = da.get('target'); on = bool(da.get('setting'))
    if b == 'foreign_aid' and t: return ('aid', a, t, False, f"{A} sent aid to {n(t)}") if on else (None, a, t, False, f"{A} ended its aid to {n(t)}")
    if b == 'sanctions' and t: return ('sanctions_on' if on else 'sanctions_off', a, t, False, f"{A} imposed sanctions on {n(t)}" if on else f"{A} lifted its sanctions on {n(t)}")
    if b == 'declare_war' and t and on: return ('war_declared', a, t, False, f"{A} declared war on {n(t)}")
    if b == 'ceasefire' and t and on: return ('ceasefire', a, t, False, f"{A} offered {n(t)} a ceasefire")
    if b == 'nuclear_strike' and t and on: return ('nuclear', a, t, False, f"{A} struck {n(t)} with a nuclear weapon")
    if da.get('kind') == 'interstate_war_end': return ('war_ended', da['between'][0], da['between'][1], False, e['line'])
    return None


def answer(x):
    """an answer by a country nobody governs (record: elsewhere, with because)"""
    a, b, on = x['country'], x['answers'], bool(x.get('setting')); A, B = NM.get(a, a), NM.get(b, b)
    w = x['because']
    if w == 'arming': return ('arming', b, a, False, f"{A} armed in answer to {B}")
    if w == 'disarming': return (None, b, a, False, f"{A} cut its army as {B} disarmed")
    if w == 'calm': return ('sanctions_off', a, b, False, f"{A} lifted its sanctions on {B}")
    why = {'war': 'the war it began', 'nuclear_strike': 'its nuclear strike', 'repression': 'the way it treats its own people'}.get(w, w)
    return ('sanctions_on', a, b, False, f"{A} imposed sanctions on {B} over {why}")


ev = []
for e in d['events']:
    if e['type'] == 'decision': continue
    da = e.get('data') or {}
    rel = relation(e)
    if da.get('kind') == 'interstate_war_start': continue          # the declaration is the event; this is its echo
    if e.get('line') is None and not rel: continue
    ev.append(dict(id=e['id'], y=e['year'], t=e['type'], c=e['country'], k=da.get('kind'), line=rel[4] if rel else e['line'], causes=e['causes'],
                   rel=dict(f=rel[0], a=rel[1], b=rel[2], private=rel[3]) if rel else None,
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
           elsewhere=[dict(year=x['year'], country=x['country'], kind=x.get('kind'), line=(answer(x)[4] if x.get('because') else x['line']),
                           rel=(lambda r: dict(f=r[0], a=r[1], b=r[2], private=False))(answer(x)) if x.get('because') else None) for x in d['elsewhere']], result=d['result'], shapes=shapes, centre=centre)
js = 'window.MATCH = ' + json.dumps(out, separators=(',', ':'), ensure_ascii=False) + ';\n'
open(sys.argv[2] + '/data.js', 'w').write(js)
print(len(shapes), 'countries with an outline;', sum(len(r) for s in shapes.values() for r in s), 'points;', len(js) // 1024, 'KB')
