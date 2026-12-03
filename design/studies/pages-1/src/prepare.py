# Writes data.js for the four pages from a match-7 record and the currents file.
# Run from the repository root: python3 design/studies/pages-1/src/prepare.py <match.json> design/studies/pages-1
import sys, json
m = json.load(open(sys.argv[1]))
p = json.load(open('client/constitution-profiles.json'))
ev = {e['id']: e for e in m['events']}


def picture(e):
    """the approved table (decision 175): which event gives which film"""
    d = e.get('data') or {}; t = e['type']; k = d.get('kind')
    if t == 'threshold' and k == 'poverty':
        if d.get('measure') != 'income': return 'fall_shop.mp4'
        b = d.get('below_peak_percent') or 0
        return 'fall_fact.mp4' if b >= 30 else 'pov_petrol.mp4' if b >= 20 else 'pov_lights.mp4'
    if t == 'threshold' and k == 'prosperity':
        x = d.get('times') or 0
        return 'rise_glow.mp4' if d.get('measure') != 'income' or x >= 4 else 'rise_space.mp4' if x >= 3 else 'rise_data.mp4' if x >= 2 else 'rise_power.mp4'
    if t == 'shock' and k == 'debt_crisis': return 'fall_shop.mp4'
    if k == 'interstate_war_start': return 'btw_war_declared.mp4'
    if k == 'interstate_war_end': return 'btw_war_ended.mp4'
    if k == 'pact_broken': return 'btw_pact_broken.mp4'
    if k == 'ally_attacked': return 'btw_ally_attacked.mp4'
    if d.get('block') == 'nuclear_strike': return 'btw_nuclear.mp4'
    if d.get('block') == 'declare_war': return 'btw_war_declared.mp4'
    if d.get('block') == 'sanctions': return 'btw_sanctions_on.mp4' if d.get('setting') else 'btw_sanctions_off.mp4'
    if d.get('block') == 'foreign_aid' and d.get('setting'): return 'btw_aid.mp4'
    if d.get('pact') and d.get('act') == 'agreed': return 'btw_pact_agreed.mp4'
    if t == 'conflict': return 'war_during.jpg' if k == 'civil_war_start' else 'war_after.jpg'
    return None


c = m['countries']
world = {k: c[k] for k in ('codes', 'names', 'gdp', 'le', 'sat', 'pop', 'war')}
world['gdp'] = [[int(v) for v in row] for row in world['gdp']]
paper = []
for ed in m['paper']:
    arts = []
    for i, a in enumerate(ed['articles']):
        b = {k: v for k, v in a.items() if k in ('section', 'headline', 'deck', 'body', 'country')}
        if i == 0:                                   # a film beside the lead story only
            for eid in a.get('events') or []:
                f = picture(ev[eid]) if eid in ev else None
                if f: b['film'] = f; break
        arts.append(b)
    paper.append(dict(number=ed['number'], **{'from': ed['from'], 'to': ed['to']}, lead=ed['lead'], articles=arts, table=ed['table']))
out = dict(format=m['format'], seed=m['seed'], first_year=m['first_year'], rules=m['rules'], names=m['names'],
           seats={k: dict(government=s['government'], constitutions=s['constitutions']) for k, s in m['seats'].items()},
           paper=paper, world=world, elsewhere=m['elsewhere'], result=m['result'],
           currents=[{k: cu[k] for k in ('id', 'label', 'about', 'found', 'aim')} for cu in p['currents']])
open(sys.argv[2] + '/data.js', 'w').write('window.DATA = ' + json.dumps(out, separators=(',', ':'), ensure_ascii=False) + ';\n')
print(sorted(set(a.get('film') for e in paper for a in e['articles'] if a.get('film'))))
