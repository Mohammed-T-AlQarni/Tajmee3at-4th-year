#!/bin/bash
# build the site data. A lecture that was changed but not yet checked keeps its last published version (ailec/live).
cd /home/claude/work/ailec
python3 - <<'P'
import json,os,subprocess,shutil
L=[x['id'] for x in json.load(open('lectures.json'))]; wait=[]; pub='/tmp/lec_pub'; shutil.rmtree(pub,ignore_errors=True); os.makedirs(pub)
strip=lambda f:[{k:v for k,v in q.items() if k!='n'} for q in json.load(open(f))['questions']]
for i in L:
    o,l=f'out/{i}.json',f'live/{i}.json'
    same=os.path.exists(l) and strip(o)==strip(l)
    ok=os.path.exists(f'check/{i}.json') and (same or os.path.exists(f'piccheck/{i}.json')) and subprocess.run(['python3','validate.py',i],capture_output=True).returncode==0
    if ok: shutil.copy(o,pub)
    else:
        wait.append(i)
        if os.path.exists(l): shutil.copy(l,pub)
print('not checked yet, old version kept:',len(wait),' '.join(wait))
P
LECSRC=/tmp/lec_pub python3 ../tools/build_lectures.py && cp /tmp/lec_pub/*.json live/
