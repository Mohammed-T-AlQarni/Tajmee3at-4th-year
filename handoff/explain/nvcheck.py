import json,re
from nv import find,SUB
D=json.load(open('/home/claude/work/exam_sim/all.json')); A=D['past']+D['pr']+D['sh']+D['ai']; seen=set(); L=[]
for q in A:
    for d in find(q['s']):
        s=q['s'].translate(SUB); v=re.sub(r'\s.*','',d['v']); 
        if re.search(r'[A-Za-z%°/]',d['v']): continue
        i=s.find(v); k=(d['t'],s[max(0,i-22):i+16])
        if k in seen: continue
        seen.add(k); L.append(f"{d['t'][:14]:14}|{d['s'][:6]:6}|{s[max(0,i-30):i+len(v)+18]}")
L.sort(); print(len(L)); print('\n'.join(L[:230]))
