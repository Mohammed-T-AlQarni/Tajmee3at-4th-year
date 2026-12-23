"""pictures bundled per rotation for the claude.ai artifact -> out/packs/pics-<rotation>.js (GitHub uses the single files)"""
import json,os,base64,re,shutil,sys
S='/home/claude/work/out/site'; P='/home/claude/work/out/packs'; old={f:open(f'{P}/{f}').read() for f in os.listdir(P)} if os.path.isdir(P) else {}
os.makedirs(P,exist_ok=True); t=open(S+'/data/lecture_questions.js').read(); D=json.loads(t[t.index('=')+1:].rstrip().rstrip(';')); by={}
slug=lambda r:re.sub(r'[^a-z0-9]+','-',r.lower().replace('&','and')).strip('-')
for q in D['q']:
    for f in (q.get('fig') or [])+(q.get('fa') or []): by.setdefault(slug(q['r']),set()).add(f['src'])
ch=[]
for r,F in sorted(by.items()):
    s='window.RQC_PIC=Object.assign(window.RQC_PIC||{},'+json.dumps({f:'data:image/jpeg;base64,'+base64.b64encode(open(f'{S}/{f}','rb').read()).decode() for f in sorted(F)},separators=(',',':'))+');\n'
    n=f'pics-{r}.js'
    if old.get(n)!=s: open(f'{P}/{n}','w').write(s); ch.append(n)
    print(n,len(F),'pictures',len(s)//1024,'KB','CHANGED' if n in ch else '')
json.dump([{'as':'data/'+n,'path':f'{P}/{n}'} for n in ch],open('/home/claude/work/out/packs_changed.json','w'))
