"""explain/out/*.txt + normal values -> data/normals.js (all questions) and data/more-<rotation>.js (loaded when a rotation or lecture opens)"""
import json,sys,os,re,collections,glob
W='/home/claude/work'; sys.path.insert(0,W+'/explain'); S=W+'/out/site/data/'
from nv import find
import check as C
def load(f,): t=open(S+f+'.js').read(); return json.loads(t[t.index('=')+1:].strip().rstrip(';'))['q']
Q={k:load(f) for k,f in (('past','questions'),('pr','pathrad_questions'),('h','health_questions'),('sh','shaikah_questions'),('ai','lecture_questions'))}
allq=[q for v in Q.values() for q in v]; same=json.load(open(W+'/explain/same.json')); rep={d:k for k,v in same.items() for d in v}
norm=lambda s:re.sub(r'\W+',' ',s.lower()).strip()
X={}; old={q['i']:q for v in json.load(open(W+'/exam_sim/all.json')).values() for q in v}; K=[]; skip=[]
for b in C.B:
    x,E,miss=C.check(b); bad={e.split(':')[0] for e in E}
    for i,e in x.items():
        if i in old and i not in bad: X[i]=e
        for k in e['K']: K.append((i,k))
base=lambda i:re.sub(r'r\d+$','',i) if i.startswith('lec-') else i
NV={}; out=collections.defaultdict(dict); n=0
slug=lambda r:re.sub(r'[^a-z0-9]+','-',r.lower().replace('shaikah mcqs · ','').replace('&','and')).strip('-')
for q in allq:
    i=q['i']; src=rep.get(i,i); e=X.get(src); o=old.get(src)
    nv=find(q['s'])
    if e:
        bad=[re.split(r'\s*\|\s*',x)[0].lower() for x in e['X']]; nv=[d for d in nv if not any(b and (b in d['t'].lower() or d['t'].lower() in b) for b in bad)]
        for v in e['V']:
            if len(v)==4 and not any(d['t'].lower()[:5]==v[0].lower()[:5] and d['v'][:3]==v[1][:3] for d in nv): nv.append(dict(t=v[0],v=v[1],n=v[2],s=v[3]))
    if nv: NV[i]=[[d['t'],d['v'],d['n'],d['s']] for d in nv]
    if not e or not o or norm(o['s'])!=norm(q['s']) or norm(o['o'][o['a']])!=norm(q['o'][q['a']]): continue   # the question changed since
    byt={norm(o['o'][ord(c)-65]):t for c,t in e['D'].items() if ord(c)-65<len(o['o'])}
    d=[byt.get(norm(t),'') if j!=q['a'] else '' for j,t in enumerate(q['o'])]
    g=('ai-' if q.get('lc') else '')+slug(q.get('pr') or q['r'])
    out[g][i]={k:v for k,v in dict(c=e['C'],l=e['L'],d=d if any(d) else [],n=e['N'],r=[[r[0],r[1]] for r in e['R']]).items() if v}; n+=1
for f in glob.glob(S+'more-*.js'): os.remove(f)
D=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'))
for g,o in out.items(): open(S+f'more-{g}.js','w').write('window.RQC_X=Object.assign(window.RQC_X||{},'+D(o)+');\n')
LT={}
for q in Q['ai']: LT[q['lid']]=q['l']
open(S+'normals.js','w').write('window.RQC_NV='+D(NV)+';\nwindow.RQC_LT='+D(LT)+';\nwindow.RQC_MF='+D(sorted(out))+';\n')
json.dump(K,open(W+'/explain/doubts.json','w'),ensure_ascii=False,indent=0)
print('normal values:',len(NV),'questions | thorough explanations:',n,'of',len(allq),'|',len(out),'files, largest',max([os.path.getsize(f)//1024 for f in glob.glob(S+'more-*.js')] or [0]),'KB | doubts',len(K))
