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
# answer keys changed because the printed key is factually wrong (the site shows "Answer key revised"), and stems that lost the word EXCEPT
KEY={'h-occ-p68-60':(1,dict(pk='D',kc=1,px=[3],cn='First aid measures are Section 4 of the 16-section safety data sheet (OSHA/GHS). Section 8 is exposure controls and personal protection.')),
'h-occ-p30-15':(0,dict(pk='C',kc=1,px=[2],cn='A Taser gives short high-voltage, low-current pulses (US National Institute of Justice: up to 50,000 volts in open circuit; average current only a few milliamperes).'))}
STEM={'h-eth-p30-1':('The medical record facilitates:','The medical record facilitates all of the following EXCEPT:'),
'h-eth-p30-3':('before sign any document makes sure that:','Before signing any document, make sure of all of the following EXCEPT:'),
'h-eth-p30-4':('regarding the medical prescriptions','Regarding medical prescriptions, all of the following are correct EXCEPT:')}
f=S+'health_questions.js'; t=open(f).read(); a=t.index('=')+1; d=json.loads(t[a:].strip().rstrip(';')); c=0; seen=set()
for q in d['q']:
    i=q['i']
    if i in KEY and q['a']!=KEY[i][0]: q['a'],q['au']=KEY[i]; c+=1
    if i in STEM and q['s']==STEM[i][0]: q['s']=STEM[i][1]; c+=1
    seen|={i}&(set(KEY)|set(STEM))
assert seen==set(KEY)|set(STEM), 'missing question'
if c: open(f,'w').write(t[:a]+json.dumps(d,ensure_ascii=False,separators=(',',':'))+t[len(t.rstrip().rstrip(';').rstrip()):])
print('health keys and stems corrected:',c)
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
