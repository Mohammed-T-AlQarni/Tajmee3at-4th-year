#!/bin/bash
# autosave.sh [minutes in total]  -> saves the written explanations to GitHub every 5 minutes, needs no Claude usage
end=$(( $(date +%s) + ${1:-110}*60 )); while [ $(date +%s) -lt $end ]; do sleep 300; mkdir /tmp/pub.lock 2>/dev/null && { /home/claude/work/tools/save_progress.sh "Autosave: explanations" ; rmdir /tmp/pub.lock; }; done
