"""python3 validate.py <lecture-id> ...  (no args = all in out/)"""
import json,sys,glob,re,os
R='/home/claude/work/ailec'; LEC={x['id']:x for x in json.load(open(R+'/lectures.json'))}
PAST=open(R+'/past/ALL.txt').read()+''.join(open(f).read() for f in glob.glob(R+'/past/*.txt'))
STOP=set('with from that this which than most into over under have been without after before patient more less high left right pain acute chronic disease syndrome both only'.split())
tok=lambda s:{w for w in re.findall(r'[a-z]{5,}',s.lower())}-STOP
ids=sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(R+'/out/*.json'))
bad=0
for i in ids:
    E=[];W=[]
    try: d=json.load(open(f'{R}/out/{i}.json'))
    except Exception as e: print(i,'CANNOT LOAD',e); bad+=1; continue
    if i not in LEC: E.append('unknown lecture id')
    q=d.get('questions',[])
    if not 8<=len(q)<=26: E.append(f'{len(q)} questions (want 10-20, max 26 with pictures)')
    ns=[x.get('n') for x in q]
    if None in ns or len(set(ns))!=len(ns): E.append('every question needs its own number n')
    elif max(ns)>d.get('max_n',0): E.append('update max_n')
    longest=0; seen=set()
    for n,x in enumerate(q,1):
        t=f'Q{n}'
        P=x.get('pics') or []; PA=x.get('pics_after') or []
        if len(P)>3: E.append(f'{t}: more than 3 pictures')
        for p in P+PA:
            fp=f"{R}/pics/{i}/{p.get('f')}.jpg"
            if not os.path.exists(fp): E.append(f'{t}: picture file missing {fp}')
            if not p.get('cap'): E.append(f'{t}: picture needs a neutral caption')
        for p in P:
            c=tok(p.get('cap','')) & tok(x.get('correct',''))
            if c: W.append(f'{t}: caption shares words with the answer {sorted(c)}')
        if not P and re.search(r'\b(is|are|as) shown\b|(image|picture|photo\w*|film) (below|above)',x.get('stem','')): W.append(f'{t}: stem says "shown" but has no picture')
        for k in ('stem','correct','wrong','why','slides','key','tag'):
            if not x.get(k): E.append(f'{t}: missing {k}')
        if any(not x.get(k) for k in ('stem','correct','wrong')): continue
        w=x['wrong']
        if len(w)!=3 or any(not y.get('t') or not y.get('why') for y in w): E.append(f'{t}: need exactly 3 wrong options, each with t and why'); continue
        o=[x['correct']]+[y['t'] for y in w]; L=[len(s) for s in o]
        if len({s.lower().strip() for s in o})<4: E.append(f'{t}: repeated option')
        mx,mn=max(L),min(L)
        if L[0]>max(L[1:]): longest+=1
        if L[0]>max(L[1:])*1.15 and L[0]-max(L[1:])>4: E.append(f'{t}: correct option clearly longest {L}')
        if L[0]<min(L[1:])*0.7 and min(L[1:])-L[0]>6: E.append(f'{t}: correct option clearly shortest {L}')
        if mx>mn*1.7 and mx-mn>12: E.append(f'{t}: option lengths too uneven {L}')
        if any(re.search(r'all of|none of|both a|a and b|option [a-d]\b',s,re.I) for s in o): E.append(f'{t}: all/none/combined option')
        leak=(tok(x['correct'])&tok(x['stem']))-set().union(*(tok(y['t']) for y in w))
        if leak: W.append(f'{t}: correct option repeats stem words {sorted(leak)}')
        if x['tag'] not in ('asked','similar','high-yield'): E.append(f'{t}: bad tag')
        if x['tag']=='asked' and not x.get('past'): E.append(f'{t}: tag asked needs past ids')
        for p in x.get('past') or []:
            if f'[{p}]' not in PAST: E.append(f'{t}: unknown past id {p}')
        if not all(isinstance(s,int) for s in x['slides']): E.append(f'{t}: slides must be numbers')
        if re.search(r'according to the (lecture|slide)|in the lecture',x['stem'],re.I): E.append(f'{t}: stem mentions the lecture')
        if len(x['stem'].split())<(7 if x.get('pics') else 12): W.append(f'{t}: stem very short')
        if x['stem'] in seen: E.append(f'{t}: repeated stem')
        seen.add(x['stem'])
        if re.search(r'\b[Oo]ption [A-D]\b|\b\([A-D]\)',x['why']): E.append(f'{t}: why refers to letters')
    if q and longest/len(q)>0.35: E.append(f'correct option is the longest in {longest}/{len(q)} questions (max 35%)')
    c=sum(1 for x in q if len(x.get('stem','').split())>=(13 if x.get('pics') else 22))
    if q and c/len(q)<0.6: E.append(f'only {c}/{len(q)} stems are case-like length (>=22 words); want 60%+')
    print(i,len(q),'OK' if not E else 'FAIL',*['\n   E '+e for e in E],*['\n   w '+e for e in W]); bad+=bool(E)
sys.exit(1 if bad else 0)
