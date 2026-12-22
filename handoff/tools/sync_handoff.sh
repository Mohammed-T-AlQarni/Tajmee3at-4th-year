#!/bin/bash
# copy the handoff into the public repo (no slides, no Drive ids, no source documents)
set -e; W=/home/claude/work; H=/home/claude/tajmee3at-4th-year/handoff
rm -rf $H; mkdir -p $H/ailec $H/sheikha $H/tools
python3 $W/ailec/status.py > $H/STATUS.txt
cp $W/HANDOFF.md $H/; cp $W/tools/*.py $W/tools/*.sh $H/tools/; mv $H/tools/setup.sh $H/
cp $W/ailec/{SPEC,CHECK,PICS,PICCHECK}.md $W/ailec/*.py $W/ailec/{order,stems_before_pics}.json $H/ailec/; cp -r $W/ailec/{out,check,past,live,picdone,piccheck,pics} $H/ailec/
# pictures already on the site are not stored twice
(cd $H/ailec/pics && find . -name '*.jpg' | while read f; do cmp -s $f $W/out/site/assets/lec/$f && rm $f; done; find . -type d -empty -delete) || true
mkdir -p $H/ailec/pics; [ -d $W/ailec/recipes ] && cp -r $W/ailec/recipes $H/ailec/
# pictures that did not have the second (privacy) check are never pushed: only their recipes
for d in $H/ailec/pics/*/; do i=$(basename $d); [ -f $W/ailec/piccheck/$i.json ] || rm -rf $d; done
[ -f $W/ailec/overrides.json ] && cp $W/ailec/overrides.json $H/ailec/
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
if grep -rqF -e "$ids" $H; then echo "STOP: a Drive id is in the handoff"; grep -rlF -e "$ids" $H; rm -rf $H; exit 1; fi
cat > /home/claude/tajmee3at-4th-year/CLAUDE.md <<'M'
# Tajme3at
To continue the work on this site, read `handoff/HANDOFF.md` and `handoff/STATUS.txt` first.
M
