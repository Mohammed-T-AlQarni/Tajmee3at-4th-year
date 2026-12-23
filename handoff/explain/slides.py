import sys,pickle,numpy as np
v,M,SL=pickle.load(open('/home/claude/work/explain/slides.pkl','rb')); s=(M@v.transform([sys.argv[1]]).T).toarray().ravel()
for i in np.argsort(-s)[:int(sys.argv[2]) if len(sys.argv)>2 else 5]:
    if s[i]>0: print(f"[{SL[i]['l']} | {SL[i]['n']}] {SL[i]['t'][:600]}\n")
