# Writes data.js for the four pages from a match-6 record and the currents file.
# Run from the repository root: python3 design/studies/pages-1/src/prepare.py <match.json> design/studies/pages-1
import sys, json
m = json.load(open(sys.argv[1]))
p = json.load(open('client/constitution-profiles.json'))
c = m['countries']
world = {k: c[k] for k in ('codes', 'names', 'gdp', 'le', 'sat', 'pop', 'war')}
world['gdp'] = [[int(v) for v in row] for row in world['gdp']]
paper = [{k: (v if k != 'articles' else [{kk: vv for kk, vv in a.items() if kk in ('section', 'headline', 'deck', 'body', 'country')} for a in v]) for k, v in ed.items()} for ed in m['paper']]
out = dict(format=m['format'], seed=m['seed'], first_year=m['first_year'], rules=m['rules'], names=m['names'],
           seats={k: dict(government=s['government'], constitutions=s['constitutions']) for k, s in m['seats'].items()},
           paper=paper, world=world, elsewhere=m['elsewhere'], result=m['result'],
           currents=[{k: cu[k] for k in ('id', 'label', 'about', 'found', 'aim')} for cu in p['currents']])
open(sys.argv[2] + '/data.js', 'w').write('window.DATA = ' + json.dumps(out, separators=(',', ':'), ensure_ascii=False) + ';\n')
