import json,re,glob,os,collections,pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from nv import find
W='/home/claude/work'; D=json.load(open(W+'/exam_sim/all.json'))
L={x['id']:x for x in json.load(open(W+'/ailec/lectures.json'))}
SL=[]
for f in sorted(glob.glob(W+'/ailec/src/*/text.txt')):
    s=f.split('/')[-2]; lid=s if s in L else s.rsplit('-',1)[0]
    for m in re.finditer(r'=== SLIDE (\d+) ===\n(.*?)(?==== SLIDE|\Z)',open(f).read(),re.S):
        t=re.sub(r'\s+',' ',m[2]).strip()
        if len(t)>25: SL.append(dict(l=lid,f=s,n=int(m[1]),t=t,r=L[lid]['r']))
v=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,stop_words='english'); M=v.fit_transform([x['t']+' '+L[x['l']]['title'] if 'title' in L[x['l']] else x['t'] for x in SL]); pickle.dump((v,M,SL),open('slides.pkl','wb'))
import numpy as np
def near(q,rot,k=3):
    s=(M@v.transform([q]).T).toarray().ravel(); s=s*np.array([1.25 if x['r']==rot else 1 for x in SL]); return [SL[i] for i in np.argsort(-s)[:k] if s[i]>.09]
norm=lambda s:re.sub(r'\W+',' ',s.lower()).strip()
def block(q,ai):
    o='\n'.join(f"  {'✔' if j==q['a'] else ' '} {chr(65+j)}. {x}" for j,x in enumerate(q['o']))
    t=f"\n@{q['i']}\n{q['s']}\n{o}\nSHORT: {q.get('w') or ''}"
    if q.get('m'): t+=' '+q['m']
    if q.get('pt'): t+=f"\nSHAIKAH: {q['pt']}"
    if q.get('v'): t+='\nVARIATIONS: '+' / '.join(q['v'])
    if ai: t+='\nWHY WRONG: '+' / '.join(f"{chr(65+j)}: {x}" for j,x in enumerate(q['wo']) if x)+f"\nREMEMBER: {q['k']}\nSLIDES: {q['sl']}"
    if q.get('gn'): t+=f"\nGUIDELINE NOTE: {q['gn']}"
    n=find(q['s']); 
    if n: t+='\nNV: '+'; '.join(f"{d['t']} {d['v']} ({d['s'] or 'by age'})" for d in n)
    return t
os.system('rm -f in/*'); B={}; G={}
# AI: whole lectures, about 90 questions per batch
by=collections.OrderedDict(); 
for q in D['ai']: by.setdefault(q['lid'],[]).append(q)
order=sorted(by,key=lambda l:(by[l][0]['r'],l)); cur=[]; n=0; k=1
def flush():
    global cur,n,k
    if not cur: return
    t=''
    for l in cur:
        fs=[f for f in ([W+f'/ailec/src/{l}/text.txt'] if os.path.exists(W+f'/ailec/src/{l}/text.txt') else sorted(glob.glob(W+f'/ailec/src/{l}-[0-9]/text.txt')))]
        t+=f"\n\n######## LECTURE {l}: {by[l][0]['l']} ({by[l][0]['r']})\nSLIDE TEXT: {' '.join(fs) or 'none'}\n"+'\n'.join(block(q,1) for q in by[l])
    b=f'ai{k:02d}'; open(f'in/{b}.txt','w').write(t); B[b]=[q['i'] for l in cur for q in by[l]]; k+=1; cur=[]; n=0
for l in order:
    if n+len(by[l])>102: flush()
    cur.append(l); n+=len(by[l])
flush()
def plain(name,Q,size):
    seen={}; U=[]
    for q in Q:
        key=(norm(q['s']),norm(q['o'][q['a']]),tuple(sorted(norm(x) for x in q['o'])))
        if key in seen: G.setdefault(seen[key],[]).append(q['i'])
        else: seen[key]=q['i']; U.append(q)
    U.sort(key=lambda q:(q.get('pr') or q['r'],q.get('l') or '',q['s'][:40])); m=max(1,round(len(U)/size)); s=len(U)/m
    for j in range(m):
        part=U[round(j*s):round((j+1)*s)]; b=f'{name}{j+1:02d}'; B[b]=[q['i'] for q in part]
        open(f'in/{b}.txt','w').write('\n'.join(block(q,0)+''.join(f"\n  SLIDE [{x['l']} | {x['n']}] {x['t'][:330]}" for x in near(q['s']+' '+q['o'][q['a']]+' '+(q.get('w') or ''),q.get('pr') or q['r'])) for q in part))
    return len(U)
print('shaikah',plain('sh',D['sh'],90),'past',plain('pa',D['past'],90),'path/rad',plain('pr',D['pr'],90))
json.dump(B,open('batches.json','w')); json.dump(G,open('same.json','w'))
tot=0
for b in B: tot+=os.path.getsize(f'in/{b}.txt')
print(len(B),'batches',{p:sum(1 for b in B if b.startswith(p)) for p in('ai','sh','pa','pr')},'questions',sum(map(len,B.values())),'input tokens',tot//4)
