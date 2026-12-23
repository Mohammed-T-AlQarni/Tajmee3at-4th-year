"""What is left of the explanation job, with ready prompts. python3 explain/next.py [how many prompts]"""
import sys,os,json; sys.path.insert(0,'/home/claude/work/explain')
import check as C
order={'ai':0,'sh':1,'pr':2,'pa':3,'he':4}; done=part=0; left=[]; tot=sum(map(len,C.B.values())); wr=0; bad=[]
for b in sorted(C.B,key=lambda b:(order[b[:2]],b)):
    X,E,miss=C.check(b); wr+=len(C.B[b])-len(miss)
    if X and E: bad.append(b)
    if miss: left.append((b,len(C.B[b])-len(miss),len(C.B[b])))
    else: done+=1
print(f'EXPLANATIONS: {wr} of {tot} different questions written; groups finished {done} of {len(C.B)}')
print('Order: ai = AI lectures, sh = Shaikah, pr = Pathology and Radiology past years, pa = other past years, he = Health')
if bad: print('Need repair (run check.py <group> and fix what it lists):',' '.join(bad))
print('Not finished:',' '.join(f'{b}({w}/{n})' for b,w,n in left) or 'none')
N=int(sys.argv[1]) if len(sys.argv)>1 else 6
if left: print(f'\nReady prompts for the next {min(N,len(left))} groups, one agent each (or do them yourself, one by one):')
for b,w,n in left[:N]: print(f'- Read /home/claude/work/explain/SPEC.md in full and follow it exactly. Your batch: {b} (input /home/claude/work/explain/in/{b}.txt, output /home/claude/work/explain/out/{b}.txt).'+(f' {w} questions are already in the output file: continue after them.' if w else ''))
if not left: print('\nAll written. Now: check a sample (HANDOFF.md section 3), then tools/publish.sh')
