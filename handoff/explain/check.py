import json,re,sys,os,collections
R='/home/claude/work/explain'; B=json.load(open(R+'/batches.json')); D=json.load(open('/home/claude/work/exam_sim/all.json')); Q={q['i']:q for v in D.values() for q in v}; LID={x['id'] for x in json.load(open('/home/claude/work/ailec/lectures.json'))}
def parse(b):
    X=collections.OrderedDict(); cur=None; f=f'{R}/out/{b}.txt'; E=[]
    if not os.path.exists(f): return X,['no file']
    for ln in open(f):
        ln=ln.rstrip()
        if not ln.strip(): continue
        if ln[0]=='@': cur=ln[1:].strip(); X[cur]=dict(C=[],L=[],D={},N=[],R=[],V=[],X=[],K=[]); continue
        m=re.match(r'([CLDNRVXK]) (.+)',ln)
        if not m or cur is None: E.append(f'{cur}: bad line "{ln[:70]}"'); continue
        k,t=m[1],m[2].strip()
        if k=='D':
            d=re.match(r'([A-Z])[.:)]?\s+(.+)',t)
            if not d: E.append(f'{cur}: D line needs a letter: {t[:60]}'); continue
            X[cur]['D'][d[1]]=d[2]
        elif k in 'CRV': X[cur][k].append([p.strip() for p in t.split('|')])
        else: X[cur][k].append(t)
    return X,E
def check(b):
    X,E=parse(b); ids=B[b]; miss=[i for i in ids if i not in X]; 
    for i in X:
        if i not in ids: E.append(f'{i}: not in this batch'); continue
        x=X[i]; q=Q[i]; n=len(q['o']); w=sum(len(t.split()) for t in x['L']); L='ABCDEFGHIJKLMNOPQRSTUVWXYZ'[:n]
        if not 1<=len(x['L'])<=5 or not 45<=w<=230: E.append(f'{i}: L has {w} words in {len(x["L"])} paragraphs (want 70-160 in 2-4)')
        if L[q['a']] in x['D']: E.append(f'{i}: D line for the right answer')
        bad=[c for c in x['D'] if c not in L]; need=[c for c in L if c!=L[q['a']]]
        if bad: E.append(f'{i}: no option {bad}')
        if n<=5 and set(need)-set(x['D']): E.append(f'{i}: D missing for {sorted(set(need)-set(x["D"]))}')
        if n>5 and len(x['D'])<2: E.append(f'{i}: at least 3 D lines')
        if not x['N']: E.append(f'{i}: N missing')
        for c in x['C']:
            if len(c)!=2: E.append(f'{i}: C needs one | : {c}')
        for r in x['R']:
            if len(r)!=2 or r[0] not in LID or not re.fullmatch(r'[\d, ]+',r[1]): E.append(f'{i}: R wrong: {r}')
        for r in x['V']:
            if len(r)!=4: E.append(f'{i}: V needs 4 parts: {r}')
        al=' '.join(x['L']+x['N']+list(x['D'].values())+[y for c in x['C'] for y in c])
        if re.search(r'\boptions? [A-J]\b|\b(this|the) question\b|\bthe slides? (says?|shows?)\b',al,re.I): E.append(f'{i}: do not write "option A", "the question" or "the slide says"')
    return X,E,miss
if __name__=='__main__':
    for b in sys.argv[1:] or sorted(B):
        X,E,miss=check(b)
        if len(sys.argv)==1 and not X: continue
        print(f'{b}: {len(X)}/{len(B[b])} written, {len(E)} problems, missing {len(miss)}'); [print('  ',e) for e in E[:60]]
        if 0<len(miss)<=len(B[b]): print('  still missing:',' '.join(miss[:12]),'...' if len(miss)>12 else '')
