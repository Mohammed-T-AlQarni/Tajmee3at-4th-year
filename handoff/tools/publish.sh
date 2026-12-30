#!/bin/bash
# publish.sh "message"  -> build explanations, test, push to GitHub (the website updates itself in 1-2 minutes)
# then prints the files for the claude.ai copy. Safe at any time: only complete, valid explanations are used.
set -e; W=/home/claude/work; cd $W; until mkdir /tmp/pub.lock 2>/dev/null; do sleep 3; done; trap "rmdir /tmp/pub.lock" EXIT; python3 explain/dump.py; python3 tools/build_explain.py; [ -d study/md ] && python3 tools/build_study.py | tail -1 | cut -c1-60
[ -d out/packs ] && ls out/packs/*.js >/dev/null 2>&1 || python3 tools/build_packs.py | tail -1   # picture bundles, needed by the tests
if python3 -c "import playwright" 2>/dev/null; then
  if ! python3 tools/test_site.py > /tmp/test.txt 2>&1 || grep -q FAIL /tmp/test.txt; then grep -E "FAIL|passed|Error" /tmp/test.txt; echo "TESTS FAILED: not published"; exit 1; fi; tail -1 /tmp/test.txt
else echo "note: Playwright is missing, so the browser tests did not run (see HANDOFF.md section 1)"; fi
tools/deploy.sh "${1:-More explanations}"
python3 tools/artifact_files.py
