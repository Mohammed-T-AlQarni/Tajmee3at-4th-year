"""corrections of old short texts found while the explanations were written. Safe to run again; run after any rebuild of the question data."""
import json
S='/home/claude/work/out/site/data/'
FIX={ # id: [(field, old, new)]
'pr-path2-p094-q126':[('w','of the distal femur in a teenager','of the proximal humerus in a teenager')],
'pr-path2-p093-q122':[('w','Malignant change in osteochondroma occurs in its cartilage cap and produces chondrosarcoma, not osteosarcoma, so statement B is false.','A stalk of cortical bone with a cartilage cap, growing out from the metaphysis near the knee, is an osteochondroma (exostosis).')],
'pr-path3-p122-qimg5':[('v','Adult with chorea whose father had earlier and more severe disease','Adult with chorea whose father had later and milder disease')],
'pr-path2-p095-q131':[('w','Knee pain in an older, overweight man is osteoarthritis, in which reactive','In osteoarthritis, reactive')],
'pr-path4-p023-q78':[('m',' in an adult, which is why that option was replaced.',' in an adult.')],
'b12-p030b-38':[('v','4 cm tumour without invasion -> T2b.','4 cm tumour without invasion -> T2a (T2b is more than 4 to 5 cm).')]}
done=0; left=set(FIX)
for f in ('questions','pathrad_questions'):
    t=open(S+f+'.js').read(); n=t
    a=t.index('=')+1; d=json.loads(t[a:].strip().rstrip(';'))
    for q in d['q']:
        if q['i'] not in FIX: continue
        left.discard(q['i'])
        for k,o,w in FIX[q['i']]:
            if k=='v': new=[x.replace(o,w) for x in q[k]]
            else: new=q[k].replace(o,w)
            oj,nj=json.dumps(q[k],ensure_ascii=False,separators=(',',':')),json.dumps(new,ensure_ascii=False,separators=(',',':'))
            if new==q[k]: continue
            c=n.count(oj); assert c>=1,(q['i'],k,'found',c)   # repeated questions carry the same text: all copies are corrected
            n=n.replace(oj,nj); done+=1
    if n!=t: json.loads(n[n.index('=')+1:].strip().rstrip(';')); open(S+f+'.js','w').write(n)
print('texts corrected:',done,'| not found:',left or 'none')
