# Record of how the data was made, as it ran in the design session. It reads and writes fixed paths on that machine.
# Not a build step. See the README of this prototype.
import json
r=json.load(open('/tmp/replay.json'))
num={'ESP':'724','FRA':'250','ITA':'380','SVN':'705','HRV':'191','BIH':'070','MNE':'499','ALB':'008','GRC':'300','TUR':'792','CYP':'196','SYR':'760','LBN':'422','ISR':'376','PSE':'275','EGY':'818','LBY':'434','TUN':'788','DZA':'012','MAR':'504','MLT':'470','MCO':'492'}
S=r['series']; N=r['names']; W=r['world']; Y0=r['meta']['start']
art={}
for ed in r['editions']:
    for a in ed['articles']:
        for i in a.get('events',[]): art.setdefault(i,a)
def at(c,k,y,off=0):
    v=S[c][k]; i=max(0,min(len(v)-1,y-Y0+off)); return v[i]
def good(c,y,off=0): return at(c,'le',y,off)*at(c,'sat',y,off)/10
def n0(x): return f"{x:,.0f}"
def plural(n,w): return f"{n} {w}" + ('' if n==1 else 's')
ev=[]
for e in r['events']:
    k=e['data'].get('kind'); c=e['country']; t=e['type']; y=e['year']; name=N.get(c,'')
    if t=='decision':
        pol=e['data']['turn'].get('policies') or []; ideas=e['data']['turn'].get('ideas') or []
        names=[r['blocks'].get(p['block'],{}).get('name',p['block']) for p in pol]
        if not names and not ideas: continue
        g=r['governments'].get(c,{})
        what=', '.join(names) + (('. New idea: '+ideas[0]['text']) if ideas else '')
        ev.append(dict(y=y,fx='decision',label='Decision',c=c,line=what,what=what+'.',why=(f"{g['label']}: {g['does']}" if g else ''),then='',big=0))
    elif k=='civil_war_start':
        a=art.get(e['id']); what=' '.join(a['body']) if a else e['line']
        prev=[yy for yy in range(max(Y0,y-8),y) if at(c,'war',yy,1)]
        why=f"The engine put this year's chance of war in {name} at {e['data']['chance']*100:.1f}%, and this world drew it. Income per person was ${n0(at(c,'gdp',y))} and democracy {at(c,'poly',y):.2f} on a scale of 0 to 1." + (f" Fighting had ended only {plural(y-max(prev),'year')} earlier." if prev else '')
        then=f"Good life-years went from {good(c,y):.1f} to {good(c,y,2):.1f} within two years."
        ev.append(dict(y=y,fx='war',label='Civil war',c=c,line=e['line'],what=what,why=why,then=then,big=1))
    elif k=='civil_war_end':
        yrs=int(e['data']['years']); dead=sum(at(c,'deaths',yy,1) for yy in range(y-yrs,y+1) if yy>=Y0)
        why=f"The fighting had lasted {plural(yrs,'year')}."
        then=f"About {n0(round(dead,-2))} people were killed in that time. Good life-years went from {good(c,y):.1f} to {good(c,y,3):.1f} three years on."
        ev.append(dict(y=y,fx='peace',label='Fighting ends',c=c,line=e['line'],what=e['line']+'.',why=why,then=then,big=1))
    elif k=='debt_crisis':
        y1=max(Y0,y-10); why=f"Public debt went from {at(c,'debt',y1):.0f}% of a year's income in {y1} to {e['data']['debt']:.0f}% in {y}."
        g0,g1=at(c,'gdp',y),at(c,'gdp',y,3); then=f"Income per person went from ${n0(g0)} to ${n0(g1)} three years on ({(g1/g0-1)*100:+.0f}%). Debt stood at {at(c,'debt',y,3):.0f}%."
        ev.append(dict(y=y,fx='default',label='Default',c=c,line=e['line'],what=e['line']+'.',why=why,then=then,big=1))
    elif k=='world_recession':
        med=list(S); ch=sum(at(m,'gdp',y,1)/at(m,'gdp',y)-1 for m in med)/len(med)*100
        why=f"A world shock drawn by the engine. In its worlds without governments one starts in about {r['rates']['world_recession']*100:.0f} years of every 100."
        then=f"Income per person in the 22 Mediterranean countries changed by {ch:+.1f}% on average that year."
        ev.append(dict(y=y,fx='recession',label='World recession',c=None,line=e['line'],what=e['line']+'.',why=why,then=then,big=1))
    elif k=='warming':
        i=y-Y0; why=f"The world emitted {W['co2_gt'][min(i,len(W['co2_gt'])-1)]:.0f} billion tonnes of CO2 in {y}."
        j=min(i+10,len(W['warming_c'])-1); then=f"Ten years later warming stood at {W['warming_c'][j]:.1f} degrees." if j>i else ''
        ev.append(dict(y=y,fx='warming',label='Warming',c=None,line=e['line'],what=e['line']+'.',why=why,then=then,big=1))
ser={c:{k:v[k] for k in ('le','sat','pop','gdp','debt','poly','war')} for c,v in S.items()}
out=dict(seed=r['meta']['seed'],start=Y0,engine=r['meta']['engine'].split('[')[0],ids={v:k for k,v in num.items()},gov=r['governments'],series=ser,events=ev)
json.dump(out,open('dist/match.json','w'),separators=(',',':'),ensure_ascii=False)
for e in ev:
    if e['big']: print(e['y'],e['label'],e['c'],'|',e['what'],'|',e['why'],'|',e['then']); 
print(len(ev), len(W['co2_gt']), len(S['ITA']['le']))
