#!/bin/bash
# save_progress.sh "message"  -> only the handoff folder, the site is not changed
set -e; /home/claude/work/tools/sync_handoff.sh; cd /home/claude/tajmee3at-4th-year; git add -A handoff CLAUDE.md
git diff --cached --quiet && { echo "nothing new"; exit 0; }
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -qm "$1" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01JQHM9LhLHzVr4EuDECGb9u"
git -c push.negotiate=true push origin main 2>&1 | tail -1
