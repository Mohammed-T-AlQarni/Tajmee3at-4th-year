"""src.py <rotation|all>: compact list of what the past papers and Shaikah ask, repeated ones first (xN)"""
import json,re,sys,collections as c
W=int(sys.argv[1]) if sys.argv[1:] else 170
R='/home/claude/tajmee3at-4th-year/data/'
def L(f):
    t=open(R+f+'.js').read(); return json.loads(t[t.index('=')+1:].strip().rstrip(';'))['q']
Q=[q for q in L('questions')+L('pathrad_questions') if q['b']=='1-2']; S=[q for q in L('shaikah_questions') if q['b']=='1-2']
def dump(r):
    X=[q for q in Q if q['r']==r]; n=c.Counter((q.get('au') or {}).get('dup') or q['i'] for q in X); out=[f'##### {r}: {len(X)} past, {sum(q["pr"]==r for q in S)} Shaikah']
    K=sorted({q['l'] for q in X}); seen=set()
    for l in K:
        out.append(f'## {l}')
        for q in sorted((q for q in X if q['l']==l and not (q.get('au') or {}).get('dup')),key=lambda q:-n[q['i']]):
            a=q['o'][q['a']]; k=re.sub(r'\W','',(q['s'][-60:]+a).lower())
            if k in seen: continue
            seen.add(k); st=re.sub(r'\s+',' ',q['s']); w=re.sub(r'\s+',' ',q.get('w') or '')
            st=st if len(st)<=130 else st[:62]+'…'+st[-66:]
            out.append((f'x{n[q["i"]]} ' if n[q['i']]>1 else '')+f'{st} => {a} | {w[:W]}')
    out.append('## SHAIKAH'); out+=[q['pt'] for q in S if q['pr']==r]
    return '\n'.join(out)
if __name__=='__main__':
    rs=sorted({q['r'] for q in Q}|{q['pr'] for q in S})
    for r in rs:
        t=dump(r); open('src-'+re.sub(r'[^a-z0-9]+','-',r.lower()).strip('-')+'.txt','w').write(t); print(r,len(t)//4)
