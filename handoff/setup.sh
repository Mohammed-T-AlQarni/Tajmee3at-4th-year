#!/bin/bash
# rebuild /home/claude/work from this repository; never overwrites an existing work folder
set -e; H=$(cd "$(dirname "$0")" && pwd); R=$(dirname "$H"); W=/home/claude/work
[ -e $W/ailec ] && { echo "$W already exists, nothing changed"; exit 0; }
mkdir -p $W/out/site $W/deliver; cp -r $H/ailec $H/sheikha $H/tools $H/explain $H/HANDOFF.md $W/; cp $H/setup.sh $W/tools/
tar -C $R --exclude=./.git --exclude=./handoff --exclude=./README.md --exclude=./CLAUDE.md -cf - . | tar -C $W/out/site -xf -
mkdir -p $W/ailec/pics; [ -d $W/out/site/assets/lec ] && cp -rn $W/out/site/assets/lec/. $W/ailec/pics/
chmod +x $W/tools/*.sh; python3 $W/explain/dump.py
python3 -c "import playwright,sklearn" 2>/dev/null || pip install -q --break-system-packages playwright scikit-learn 2>&1 | tail -1 || true
echo; python3 $W/explain/next.py
