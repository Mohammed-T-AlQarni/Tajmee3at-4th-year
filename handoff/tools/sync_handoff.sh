#!/bin/bash
# copy the handoff into the public repo (no slides, no Drive ids, no source documents)
set -e; W=/home/claude/work; H=/home/claude/tajmee3at-4th-year/handoff
rm -rf $H; mkdir -p $H/ailec $H/sheikha $H/tools
cp $W/HANDOFF.md $H/; cp $W/tools/*.py $W/tools/*.sh $H/tools/; mv $H/tools/setup.sh $H/
cp $W/ailec/{SPEC,CHECK,PICS,PICCHECK}.md $W/ailec/*.py $W/ailec/{versions,stems_before_pics}.json $H/ailec/; cp -r $W/ailec/{out,check,past,live,picdone,piccheck} $H/ailec/
# pictures: checked ones are in the site (assets/lec); unchecked ones never go to the public repo, only their recipes
[ -d $W/ailec/recipes ] && cp -r $W/ailec/recipes $H/ailec/
[ -f $W/ailec/overrides.json ] && cp $W/ailec/overrides.json $H/ailec/
mkdir -p $H/explain/in; cp $W/explain/SPEC.md $W/explain/REVIEW.md $W/explain/*.py $W/explain/batches.json $W/explain/same.json $H/explain/; cp -r $W/explain/out $H/explain/
[ -f $W/explain/doubts.json ] && cp $W/explain/doubts.json $H/explain/; [ -f $W/tools/artifact_live.json ] && cp $W/tools/artifact_live.json $H/tools/
# question files for the groups that are left, WITHOUT slide text (this repo is public)
python3 -I - <<'P'
import sys,re,os; sys.path.insert(0,'/home/claude/work/explain'); import check as C
for b in C.B:
    if C.check(b)[2]:
        t=open(f'/home/claude/work/explain/in/{b}.txt').read(); open(f'/home/claude/tajmee3at-4th-year/handoff/explain/in/{b}.txt','w').write('\n'.join(l for l in t.split('\n') if not l.startswith('  SLIDE [')))
P
{ python3 $W/explain/next.py 100; echo; echo "--- older job: AI lecture questions and pictures ---"; python3 $W/ailec/status.py; } > $H/STATUS.txt
mkdir -p $H/study; cp -r $W/study/md $W/study/quiz $W/study/src.py $W/study/tbl_sort.json $H/study/
cp -r $W/sheikha/items $W/sheikha/shaikah.json $H/sheikha/
python3 -I -c "
import json;L=json.load(open('$W/ailec/lectures.json'))
for x in L: x['files']=[{k:v for k,v in f.items() if k!='id'} for f in x['files']]
json.dump(L,open('$H/ailec/lectures.json','w'),ensure_ascii=False,indent=0)"
ids=$(python3 -I -c "
import json
for x in json.load(open('$W/ailec/lectures.json')):
  for f in x['files']:
    if f.get('id'): print(f['id'])")
if [ -n "$ids" ] && grep -rqF -e "$ids" $H; then echo "STOP: a Drive id is in the handoff"; grep -rlF -e "$ids" $H | head -5; rm -rf $H; exit 1; fi
cat > /home/claude/tajmee3at-4th-year/CLAUDE.md <<'M'
# Tajme3at
To continue the work on this site, read `handoff/HANDOFF.md` and `handoff/STATUS.txt` first.
M
