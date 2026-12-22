"""python3 status.py   what is left, with ready prompts for the agents"""
import json,os,subprocess
R='/home/claude/work/ailec'; L=[x['id'] for x in json.load(open(R+'/lectures.json'))]
ok=lambda i: subprocess.run(['python3',R+'/validate.py',i],capture_output=True).returncode==0
miss=[i for i in L if not os.path.exists(f'{R}/out/{i}.json')]
bad=[i for i in L if i not in miss and not ok(i)]
chk=[i for i in L if i not in miss and i not in bad and not os.path.exists(f'{R}/check/{i}.json')]
print(f'{len(L)} lectures | not written: {len(miss)} | needs repair: {len(bad)} | written but not checked: {len(chk)} | done: {len(L)-len(miss)-len(bad)-len(chk)}')
for n,x in (('NOT WRITTEN',miss),('NEEDS REPAIR',bad),('NOT CHECKED',chk)): print(n+':',' '.join(x) or 'none')
W='''You write lecture-based MCQs for medical students. Read /home/claude/work/ailec/SPEC.md in full, including the extra rules for Pathology and Radiology at the end, and follow it exactly. {rep}Lectures to write, in this order: {ids}. If src/<id>/ (or src/<id>-1/, -2/) has no sheet_*.jpg pictures, run "python3 /home/claude/work/ailec/fetch.py <id>" first. Use uniquely named temp files, because other agents work in the same folder. Save each out/<id>.json as soon as it is finished and validated. Do the work yourself, do not start other agents. Touch only your ids. Finish with the short report the spec asks for.'''
C='''Read /home/claude/work/ailec/CHECK.md and follow it exactly. Lectures to check: {ids}. If src/<id>/ (or src/<id>-1/, -2/) has no pictures, run "python3 /home/claude/work/ailec/fetch.py <id>" first. For Pathology and Radiology compare the described picture with the cited slide for at least 5 questions per lecture. Guideline notes were written from memory: for any note you are not certain about, do a quick web search (at most 8 in total) or remove the note. Use uniquely named temp files.'''
if miss or bad:
    print('\n===== WRITER PROMPTS (one agent each) =====')
    for k in range(0,max(len(miss),1),4):
        rep=('First repair these drafts: run validate.py on '+', '.join(bad)+' and fix every E line with small changes. ' if bad and k==0 else '')
        print(f'\n--- writer {k//4+1} ---\n'+W.format(rep=rep,ids=', '.join(miss[k:k+4]) or 'none, only the repair'))
rest=chk+bad+miss
if rest:
    print('\n===== CHECKER PROMPTS (one agent each, after the writers finish) =====')
    for k in range(0,len(rest),10): print(f'\n--- checker {k//10+1} ---\n'+C.format(ids=', '.join(rest[k:k+10])))
if not rest: print('\nEverything is written and checked: go to "Publish" in HANDOFF.md')
