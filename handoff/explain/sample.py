"""random 15% of each group -> sample/<name>.txt (question, key, short explanation, written block) for the checkers"""
import sys,random; sys.path.insert(0,'/home/claude/work/explain'); import check as C
random.seed(2026)
def blocks(b):
    o={}; cur=None
    for l in open(f'{C.R}/out/{b}.txt'):
        if l[0]=='@': cur=l[1:].strip(); o[cur]=[]
        elif cur and l.strip(): o[cur].append(l.rstrip())
    return o
def make(name,groups,share=.15):
    n=0; f=open(f'{C.R}/sample/{name}.txt','w')
    for b in groups:
        o=blocks(b); ids=[i for i in C.B[b] if i in o]; f.write(f'\n######## GROUP {b} (file /home/claude/work/explain/out/{b}.txt)\n')
        for i in sorted(random.sample(ids,round(len(ids)*share))):
            q=C.Q[i]; n+=1
            f.write(f"\n=== {i}\nQ: {q['s']}\n"+'\n'.join(('  * ' if j==q['a'] else '    ')+chr(65+j)+'. '+t for j,t in enumerate(q['o']))+f"\nSHORT: {q.get('w') or ''}\n"+('(has a picture)\n' if q.get('fig') else '')+'\n'.join(l for l in o[i] if l[0]!='R')+'\n')
    print(name,len(groups),'groups',n,'questions')
if __name__=='__main__':
    g=lambda p,a,z:[f'{p}{i:02d}' for i in range(a,z+1)]
    for name,gr in (('s1',g('ai',1,17)),('s2',g('ai',18,33)),('s3',g('sh',1,5)+g('pr',1,17)),('s4',g('pa',1,24)),('s5',g('he',1,5))):
        if not sys.argv[1:] or name in sys.argv[1:]: make(name,gr)
