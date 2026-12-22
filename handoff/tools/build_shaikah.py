"""Shaikah MCQs: items/*.txt -> out/site/data/shaikah_questions.js"""
import json,re,glob,hashlib,os
from collections import Counter
R='/home/claude/work'; L='ABCD'
def load(f):
    t=open(f'{R}/out/site/data/{f}').read(); return json.loads(t[t.index('{'):t.rindex('}')+1])
sl=lambda s:re.sub(r'[^a-z0-9]+','-',s.lower().replace('&','and')).strip('-')
H=lambda x:int(hashlib.md5(x.encode()).hexdigest(),16)
site={(q['r'],q['b']) for q in load('questions.js')['q']}
src=open(f'{R}/sheikha/all.txt').read()
W=lambda s:set(re.findall(r'[a-z0-9.]+',s.lower().replace('β','b').replace('₂','2')))-set('a an the of and or in with to for is are by be from not on if'.split())
pages=[W(re.sub(r'-\s+','',p)) for p in src.split('\f')]
out=[];warn=[];LC=Counter();stems={}
for f in ['a1','a2','a3','b1','b2','c1']:
    rot=blk=pg=th=None
    for ln in open(f'{R}/sheikha/items/{f}.txt'):
        ln=ln.strip()
        if not ln: continue
        if ln.startswith('## '): rot,blk=[x.strip() for x in ln[3:].split(';')]; n=0; continue
        if ln.startswith('# '): pg,th=[x.strip() for x in ln[2:].split(';')]; continue
        k,v=ln[0],ln[3:].strip(); assert ln[1]==':',ln
        if k=='S':
            n+=1; it=dict(i=f'sh-{sl(rot)}-{n:02d}',b=blk,r=f'Shaikah MCQs · {rot}',pr=rot,l=th,t='MCQ',s=v,sh=1,src=dict(f='Shaikah MED222, End of Year Important Info',p=int(pg)))
            out.append(it)
            if v in stems: warn.append('dup stem '+v[:60])
            stems[v]=1
        elif k=='O':
            o=[x.strip() for x in v.split('|')]
            assert len(o)==4 and sum(x[0]=='*' for x in o)==1 and len({x.strip('*').lower() for x in o})==4,(it['i'],o)
            c=[x[1:] for x in o if x[0]=='*'][0]; oth=sorted([x for x in o if x[0]!='*'],key=lambda x:H(it['i']+x))
            pos=min(range(4),key=lambda j:(LC[j],H(it['i']+str(j)))); LC[pos]+=1
            it['o']=oth[:pos]+[c]+oth[pos:]; it['a']=pos
            m=max(map(len,oth))
            if len(c)>m*1.35 and len(c)-m>10: warn.append(f"long key {it['i']} {len(c)}/{m}: {c}")
        elif k=='W': it['w']=v
        elif k=='P':
            it['pt']=v; w=W(v); miss=w-pages[int(pg)-1]-(pages[int(pg)] if int(pg)<len(pages) else set())
            if len(miss)>max(1,len(w)*.25): warn.append(f"point words not on page {pg} {it['i']}: {sorted(miss)}")
        elif k=='N': it['gn']=v
for q in out:
    for k in 'sowa': assert k in q,q
    assert 'pt' in q,q
    if q['pr']!='Internal Medicine' and (q['pr'],q['b']) not in site: warn.append('no rotation '+q['pr'])
json.dump(out,open(f'{R}/sheikha/shaikah.json','w'),ensure_ascii=False,indent=1)
open(f'{R}/out/site/data/shaikah_questions.js','w').write('window.RQC_SH='+json.dumps({'q':out},ensure_ascii=False,separators=(',',':'))+';\n')
print(len(out),'questions',sum('gn' in q for q in out),'with guideline note',dict(LC))
print(dict(Counter(q['pr'] for q in out)))
missing={r for r,_ in site}-{q['pr'] for q in out}; print('site rotations without Shaikah:',missing)
for w in warn: print('W',w)
