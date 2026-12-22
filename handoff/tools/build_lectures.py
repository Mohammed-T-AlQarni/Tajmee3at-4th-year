"""ailec/out/*.json -> out/site/data/lecture_questions.js  (lectures without a file are listed as coming soon)"""
import json,os,hashlib,sys
from collections import Counter
R='/home/claude/work/ailec'; L=json.load(open(R+'/lectures.json')); H=lambda x:int(hashlib.md5(x.encode()).hexdigest(),16)
OV=json.load(open(R+'/overrides.json')) if os.path.exists(R+'/overrides.json') else {}
SKIP=set(filter(None,os.environ.get('SKIP','').split(',')))
Q=[];LEC=[];LC=Counter()
for x in L:
    f=f"{R}/out/{x['id']}.json"; n=0
    if os.path.exists(f) and x['id'] not in SKIP:
        for k,q in enumerate(json.load(open(f))['questions'],1):
            iid=f"lec-{x['id']}-{k:02d}"; o=OV.get(iid,{})
            if o.get('drop'): continue
            q={**q,**{a:b for a,b in o.items() if a!='drop'}}
            wr=sorted(q['wrong'],key=lambda w:H(iid+w['t'])); pos=min(range(4),key=lambda j:(LC[j],H(iid+str(j)))); LC[pos]+=1
            op=[w['t'] for w in wr]; wy=[w['why'] for w in wr]; op.insert(pos,q['correct']); wy.insert(pos,'')
            d=dict(i=iid,b=x['b'],r=x['r'],l=x['l'],lid=x['id'],t='MCQ',lc=1,s=q['stem'],o=op,a=pos,w=q['why'],wo=wy,k=q['key'],sl=q['slides'],tg=q['tag'])
            if q.get('file',1)!=1: d['fl']=q['file']
            if q.get('past'): d['pa']=q['past'][:3]
            if q.get('note'): d['gn']=q['note']
            Q.append(d); n+=1
    LEC.append(dict(nw=int(x['r'][:9] in('Pathology','Radiology')),id=x['id'],b=x['b'],r=x['r'],l=x['l'],n=n,tr=int(any(z['kind']=='transcript' for z in x['files']))))
open('/home/claude/work/out/site/data/lecture_questions.js','w').write('window.RQC_LEC='+json.dumps(dict(l=LEC,q=Q),ensure_ascii=False,separators=(',',':'))+';\n')
print(len(Q),'questions in',sum(1 for x in LEC if x['n']),'of',len(LEC),'lectures; letters',dict(LC),'tags',dict(Counter(q['tg'] for q in Q)))
