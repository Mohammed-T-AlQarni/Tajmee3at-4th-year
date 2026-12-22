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
# ---- slide pictures ----
pw=[i for i in L if not os.path.exists(f'{R}/picdone/{i}.json')]; pc=[i for i in L if i not in pw and not os.path.exists(f'{R}/piccheck/{i}.json')]
vis=lambda i:0 if i[:4]=='radi' else 1 if i[:4]=='path' else 2 if i[:5] in('derma','ophth','cardi','ortho','pulmo','ent-0','plast') else 3
pw.sort(key=vis)
print(f'\nPICTURES | to do: {len(pw)} | done but not checked: {len(pc)} | finished: {len(L)-len(pw)-len(pc)}'); print('TO DO:',' '.join(pw) or 'none'); print('TO CHECK:',' '.join(pc) or 'none')
PW='You add real slide pictures to medical MCQs. Read /home/claude/work/ailec/PICS.md and /home/claude/work/ailec/SPEC.md in full and follow them exactly. Lectures, in this order: {ids}. Work in /home/claude/work/ailec. If src/<id>/pics is missing, run "python3 fetch.py <id>" and "python3 pics.py list <src folder>" first. For a lecture with two source folders name the pictures f1s012a and f2s012a. Use uniquely named temp files. Touch only your ids. Do the work yourself, do not start other agents. Save each lecture before starting the next. Finish with the short report PICS.md asks for.'
PC='Read /home/claude/work/ailec/PICCHECK.md and follow it exactly. Lectures to check: {ids}. Work in /home/claude/work/ailec. Use uniquely named temp files and touch only these ids.'
for k in range(0,len(pw),6): print(f'\n--- picture writer {k//6+1} ---\n'+PW.format(ids=', '.join(pw[k:k+6])))
for k in range(0,len(pc),8): print(f'\n--- picture checker {k//8+1} ---\n'+PC.format(ids=', '.join(pc[k:k+8])))
rest=chk+bad+miss
if rest:
    print('\n===== CHECKER PROMPTS (one agent each, after the writers finish) =====')
    for k in range(0,len(rest),10): print(f'\n--- checker {k//10+1} ---\n'+C.format(ids=', '.join(rest[k:k+10])))
if not rest: print('\nEverything is written and checked: go to "Publish" in HANDOFF.md')
