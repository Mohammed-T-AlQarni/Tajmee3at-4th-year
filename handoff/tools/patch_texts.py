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
# differences from the reference file "All Health Lectures by Malak" (Dec 2026): (new correct option or None = note only, old option, note)
# note: a = answer in the file, w = why, r = where in the file
MK={
'h-eth-p14-39':(1,2,dict(w='The treatment has high risk but one clear best choice, so it needs informed consent and no shared decision. Sharing the decision fits when there are two or more reasonable options.',r='Lecture 13, page 57, Q6')),
'h-eth-p17-49':(0,1,dict(w='She refused the receptionist and she is stable, so there is time to wait for a female doctor.',r='Lecture 1, page 4, Q8')),
'h-eth-p18-50':(1,0,dict(w='The order of guardians is son, father, mother, brother, and then other relatives. There is no son in the options, so it is the father. The husband is not in this order.',r='Lecture 10, page 49, Q7 (order of guardians: page 47)')),
'h-eth-p26-77':(0,1,dict(w='It is her body and her decision. A competent pregnant woman may refuse an abortion.',r='Lecture 20, page 71, Q1')),
'h-occ-p35-29':(2,1,dict(w='The question says "chronic". The bends is acute; the chronic effect of pressure is necrosis of the bone heads.',r='Lecture 4, page 20, Q29')),
'h-eth-p28-1':(0,1,dict(w='Confidentiality means not sharing the information. The old answer (disclosing it) is the opposite of the definition.',r='Lecture 5, page 27, Q13')),
'h-eth-p50a-10':(None,None,dict(a='Unjustified disclosure',w='A secret of one spouse is not told to the other without consent. The file adds that one older key says "justified". This list has no choice for "unjustified disclosure of a secret", so the marked answer here was not changed.',r='Lecture 6, page 30, Q10')),
'h-eth-p44-3':(None,None,dict(a='The printed answer is doubtful: she should be treated',w='She is 17, so she is a minor, and lifesaving treatment must not be delayed. Refusal is respected in the 19-year-old version.',r='Lecture 9, page 46, Q23'))}
f=S+'health_questions.js'; t=open(f).read(); a=t.index('=')+1; d=json.loads(t[a:].strip().rstrip(';')); c=0; seen=set()
for q in d['q']:
    i=q['i']
    if i in KEY and q['a']!=KEY[i][0]: q['a'],q['au']=KEY[i]; c+=1
    if i in STEM and q['s']==STEM[i][0]: q['s']=STEM[i][1]; c+=1
    if i in MK:
        new,old,m=MK[i]; m=dict(m); m['l']=1 if new is not None else 0
        if new is not None:
            m['a']='ABCDEFGH'[new]+'. '+q['o'][new]; m['o']='ABCDEFGH'[old]+'. '+q['o'][old]; au={'pk':'ABCDEFGH'[old],'px':[old]}
            if q['a']!=new: assert q['a']==old,i; q['a']=new; q['au']=au; c+=1
        if q.get('mk')!=m: q['mk']=m; c+=1
    seen|={i}&(set(KEY)|set(STEM)|set(MK))
assert seen==set(KEY)|set(STEM)|set(MK), 'missing question'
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
