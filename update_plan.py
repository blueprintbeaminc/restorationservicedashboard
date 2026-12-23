"""Rebuild every progress number in index.html from plan.json. Run: python3 update_plan.py
plan.json is the only source: status is done, todo or client. Never type the numbers by hand."""
import json,re,html,collections
T=json.load(open('plan.json'));h=open('index.html').read()
assert all(t['status'] in('done','todo','client') for t in T)
assert len({t['task'] for t in T})==len(T),'duplicate task'
# Finished work is permanent: stop if any task from the last commit is missing. Counts inside a name may change.
import subprocess,re as _r
old=json.loads(subprocess.run(['git','show','HEAD:plan.json'],capture_output=True,text=True,check=True).stdout)
key=lambda s:_r.sub(r'\d+','#',s)
missing={key(t['task']) for t in old}-{key(t['task']) for t in T}
assert not missing,f'These earlier tasks were removed, put them back: {missing}'
n=collections.Counter(t['status'] for t in T);D,O,W=n['done'],n['todo'],n['client'];N=len(T);pct=round(100*D/N)
def put(name,new):
    global h
    h,c=re.subn(rf'(<!-- {name} -->).*?(<!-- /{name} -->)',lambda m:m[1]+new+m[2],h,flags=re.S);assert c==1,name
c=402.1
put('PLAN-RING',f'''
        <svg width="150" height="150" viewBox="0 0 150 150">
          <circle cx="75" cy="75" r="64" fill="none" stroke="var(--soft)" stroke-width="14"/>
          <circle cx="75" cy="75" r="64" fill="none" stroke="var(--accent)" stroke-width="14" stroke-linecap="round" stroke-dasharray="{c}" stroke-dashoffset="{c*(1-D/N):.1f}"/>
        </svg>
        <div class="num"><b>{pct}%</b><span>done</span></div>
        ''')
put('PLAN-COUNTS',f'''
          <div class="count"><b>{D}</b><span>Done</span></div>
          <div class="count"><b>{O}</b><span>To do</span></div>
          <div class="count"><b>{W}</b><span>Waiting on you</span></div>
          ''')
L=289.03;off=0;s=''
for v,col in((D,'#2F6B45'),(O,'#B9B2A8'),(W,'#D9A441')):
    a=L*v/N;s+=f'\n            <circle cx="60" cy="60" r="46" fill="none" stroke="{col}" stroke-width="16" stroke-dasharray="{a:.1f} {L-a:.1f}" stroke-dashoffset="{-off:.1f}" transform="rotate(-90 60 60)"/>';off+=a
put('PLAN-DONUT',f'''
          <svg width="120" height="120" viewBox="0 0 120 120">
            <circle cx="60" cy="60" r="46" fill="none" stroke="var(--soft)" stroke-width="16"/>{s}
            <text x="60" y="66" text-anchor="middle" font-family="Lora,serif" font-size="22" font-weight="600" fill="var(--ink)">{pct}%</text>
          </svg>
          <div class="legend">
            <span><i style="background:#2F6B45"></i>Done: <b>{D}</b></span>
            <span><i style="background:#B9B2A8"></i>To do: <b>{O}</b></span>
            <span><i style="background:#D9A441"></i>Waiting on you: <b>{W}</b></span>
          </div>
          ''')
tag={'todo':('t-open','To do'),'client':('t-wait','Waiting on you'),'done':('t-done','Done')}
cards='';rows=''
for A in dict.fromkeys(t['area'] for t in T):
    X=sorted((t for t in T if t['area']==A),key=lambda t:list(tag).index(t['status']));d=sum(t['status']=='done' for t in X)
    left=[t['task'] for t in X if t['status']!='done']
    cards+=f'''
      <div class="card cat">
        <div class="row"><h3>{A}</h3><span class="pct">{d}/{len(X)}</span></div>
        <p>{len(left)} still open</p>
        <div class="bar"><i style="width:{100*d/len(X):.0f}%"></i></div>
      </div>'''
    rows+=''.join(f'\n          <tr><td>{html.escape(t["task"])}</td><td>{A}</td><td><span class="tag {tag[t["status"]][0]}">{tag[t["status"]][1]}</span></td></tr>' for t in X)
put('PLAN-AREAS',cards+'\n      ');put('PLAN-LIST',rows+'\n          ')
W_=[t['task'] for t in T if t['status']=='client']
put('PLAN-WAITING',''.join(f'''
      <div style="padding:11px 0;{'border-bottom:1px solid var(--line);' if i<len(W_)-1 else ''}font-size:14px;display:flex;justify-content:space-between;align-items:center;gap:12px">
        <span>{html.escape(w)}</span><span class="tag t-wait">Needed</span>
      </div>''' for i,w in enumerate(W_))+'\n    ')
open('index.html','w').write(h);print(f'{D} done, {O} to do, {W} waiting, {N} total = {pct}%')
