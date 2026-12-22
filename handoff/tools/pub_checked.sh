#!/bin/bash
cd /home/claude/work/ailec
export SKIP=$(python3 - <<'P'
import json,os,subprocess
L=[x['id'] for x in json.load(open('lectures.json'))]
ok=[i for i in L if os.path.exists(f'check/{i}.json') and os.path.exists(f'out/{i}.json') and subprocess.run(['python3','validate.py',i],capture_output=True).returncode==0]
print(','.join(i for i in L if i not in ok))
P
)
echo "held back: $SKIP"; python3 ../tools/build_lectures.py
