"""files that differ from the last copy published on claude.ai. After publishing there, run: artifact_files.py done"""
import hashlib,json,os,sys,glob
W='/home/claude/work'; S=W+'/out/site/'; M=W+'/tools/artifact_live.json'
now={f[len(S):]:hashlib.md5(open(f,'rb').read()).hexdigest() for f in [S+'index.html']+sorted(glob.glob(S+'data/*.js'))}
old=json.load(open(M)) if os.path.exists(M) else {}
if sys.argv[1:]==['done']: json.dump(now,open(M,'w'),indent=0); print('noted'); sys.exit()
ch=[f for f in now if old.get(f)!=now[f]]; gone=[f for f in old if f not in now]
print('claude.ai copy:',len(ch),'files to publish'); print(json.dumps([{'as':f,'path':S+f} for f in ch]))
if gone: print('remove:',json.dumps(gone))
