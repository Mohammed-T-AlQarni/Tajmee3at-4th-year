#!/bin/bash
# save_progress.sh "message"  -> only the handoff folder, the site is not changed
set -e; /home/claude/work/tools/sync_handoff.sh; cd /home/claude/tajmee3at-4th-year; git add -A handoff CLAUDE.md
git diff --cached --quiet && { echo "nothing new"; exit 0; }
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -qm "$1" -m "$(cat /home/claude/work/trailer.txt 2>/dev/null)"
git -c push.negotiate=true push origin main > /tmp/push.txt 2>&1 || { git pull -q --rebase origin main && git push origin main > /tmp/push.txt 2>&1; } || { cat /tmp/push.txt; echo 'PUSH FAILED'; exit 1; }; tail -1 /tmp/push.txt
