"""python3 fetch.py <lecture-id> ...   download the slides again (public Drive links) and prepare src/<id>/ (or src/<id>-1, -2)"""
import json,subprocess,sys,os
R='/home/claude/work/ailec'; L={x['id']:x for x in json.load(open(R+'/lectures.json'))}; os.makedirs(R+'/blob',exist_ok=True)
for i in sys.argv[1:]:
    fs=L[i]['files']
    for k,f in enumerate(fs,1):
        b=f'{R}/blob/{i}-{k}.bin'
        subprocess.run(['curl','-sL','-m','280','-o',b,f"https://drive.usercontent.google.com/download?id={f['id']}&export=download&confirm=t"])
        if open(b,'rb').read(4)!=b'%PDF': print(i,k,'NOT A PDF: use the Google Drive connector with file id',f['id']); continue
        subprocess.run(['python3','-I',R+'/prep.py',b,i]+([str(k)] if len(fs)>1 else []))
