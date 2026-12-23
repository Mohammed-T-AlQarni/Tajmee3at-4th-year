#!/bin/bash
# deploy.sh "message"  -> GitHub Pages + ZIP
set -e; S=/home/claude/work/out/site; R=/home/claude/tajmee3at-4th-year
for x in assets data; do rm -rf $R/$x; cp -r $S/$x $R/; done; cp $S/index.html $R/
[ -f /home/claude/work/ailec/versions_next.json ] && mv /home/claude/work/ailec/versions_next.json /home/claude/work/ailec/versions.json; /home/claude/work/tools/sync_handoff.sh; cd $R; git add -A; git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -qm "$1" -m "$(cat /home/claude/work/trailer.txt 2>/dev/null)"
git show --stat --oneline HEAD | tail -6; git -c push.negotiate=true push origin main > /tmp/push.txt 2>&1 || { git pull -q --rebase origin main && git push origin main > /tmp/push.txt 2>&1; } || { cat /tmp/push.txt; echo 'PUSH FAILED'; exit 1; }; tail -1 /tmp/push.txt
rm -rf /tmp/pkg; mkdir -p /tmp/pkg; cp -r $S /tmp/pkg/clinical-rotations-quiz-site; cd /tmp/pkg; rm -f /home/claude/work/deliver/clinical-rotations-quiz-site.zip; zip -qr /home/claude/work/deliver/clinical-rotations-quiz-site.zip clinical-rotations-quiz-site
