"""ailec/out/*.json -> out/site/data/lecture_questions.js  (lectures without a file are listed as coming soon)"""
import json,os,hashlib,sys
from collections import Counter
R='/home/claude/work/ailec'; L=json.load(open(R+'/lectures.json')); H=lambda x:int(hashlib.md5(x.encode()).hexdigest(),16)
OV=json.load(open(R+'/overrides.json')) if os.path.exists(R+'/overrides.json') else {}
SKIP=set(filter(None,os.environ.get('SKIP','').split(',')))
Q=[];LEC=[];LC=Counter()
OR=json.load(open(R+'/order.json')) if os.path.exists(R+'/order.json') else {}   # option order already live: saved answers use the letters
import shutil; from PIL import Image; SITE='/home/claude/work/out/site'; shutil.rmtree(SITE+'/assets/lec',ignore_errors=True)
def pic(lid,p,before):
    d=f'{SITE}/assets/lec/{lid}'; os.makedirs(d,exist_ok=True); g=f"{R}/pics/{lid}/{p['f']}.jpg"; shutil.copy(g,d); W,H_=Image.open(g).size; return dict(wh=[W,H_],src=f"assets/lec/{lid}/{p['f']}.jpg",c=p['cap'],alt='Picture for this question' if before else p['cap'])
for x in L:
    f=f"{os.environ.get('LECSRC',R+'/out')}/{x['id']}.json"; n=0
    if os.path.exists(f) and x['id'] not in SKIP:
        for k,q in enumerate(json.load(open(f))['questions'],1):
            iid=f"lec-{x['id']}-{q.get('n',k):02d}"; o=OV.get(iid,{})
            if o.get('drop'): continue
            q={**q,**{a:b for a,b in o.items() if a!='drop'}}
            wr=sorted(q['wrong'],key=lambda w:H(iid+w['t'])); old=OR.get(iid); keep=old and old[0][old[1]]==q['correct'] and sorted(old[0])==sorted([q['correct']]+[w['t'] for w in q['wrong']])
            pos=old[1] if keep else min(range(4),key=lambda j:(LC[j],H(iid+str(j)))); LC[pos]+=1
            if keep: wr=[next(w for w in q['wrong'] if w['t']==o) for j,o in enumerate(old[0]) if j!=pos]
            op=[w['t'] for w in wr]; wy=[w['why'] for w in wr]; op.insert(pos,q['correct']); wy.insert(pos,'')
            d=dict(i=iid,b=x['b'],r=x['r'],l=x['l'],lid=x['id'],t='MCQ',lc=1,s=q['stem'],o=op,a=pos,w=q['why'],wo=wy,k=q['key'],sl=q['slides'],tg=q['tag'])
            if q.get('file',1)!=1: d['fl']=q['file']
            if q.get('past'): d['pa']=q['past'][:3]
            if q.get('note'): d['gn']=q['note']
            if q.get('pics'): d['fig']=[pic(x['id'],p,1) for p in q['pics']]
            if q.get('pics_after'): d['fa']=[pic(x['id'],p,0) for p in q['pics_after']]
            Q.append(d); n+=1
    LEC.append(dict(nw=int(x['r'][:9] in('Pathology','Radiology')),id=x['id'],b=x['b'],r=x['r'],l=x['l'],n=n,np=sum(1 for z in Q if z['lid']==x['id'] and z.get('fig')),tr=int(any(z['kind']=='transcript' for z in x['files']))))
open('/home/claude/work/out/site/data/lecture_questions.js','w').write('window.RQC_LEC='+json.dumps(dict(l=LEC,q=Q),ensure_ascii=False,separators=(',',':'))+';\n')
print(len(Q),'questions in',sum(1 for x in LEC if x['n']),'of',len(LEC),'lectures; letters',dict(LC),'tags',dict(Counter(q['tg'] for q in Q)))
print('with pictures:',sum(1 for q in Q if q.get('fig')),'| same option order as live:',sum(1 for q in Q if OR.get(q['i'],[0])[0]==q['o']))
