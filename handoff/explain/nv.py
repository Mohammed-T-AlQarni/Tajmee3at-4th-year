"""Finds lab values and vital signs in a question and gives the normal adult range and high / low / normal."""
import re
SUB=str.maketrans('₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺−–','01234567890123456789-+--')
MG=r'mg/dl|mg/100 ?ml|mg%'; MM=r'mmol/l|mmol'; EQ=r'meq/l|mmol/l|meq'; UM=r'[uµμ]mol/l'; GD=r'g/dl|gm/dl|g%|g/100 ?ml'; GL=r'g/l'
# name, words in the question, [(unit regex, factor to show, low, high, text of the normal range)], flags
T=[
('pH',r'(?:arterial |blood )?pH',[(None,7.35,7.45,'7.35–7.45')],'ph'),
('PaCO₂',r'Pa?CO2',[(r'mm ?hg|',35,45,'35–45 mmHg'),(r'kpa',4.7,6.0,'4.7–6.0 kPa')],''),
('HCO₃',r'(?:HCO3-?|bicarbonate|bicarb)',[(EQ+'|',22,26,'22–26 mEq/L')],''),
('PaO₂',r'Pa?O2',[(r'mm ?hg|',80,100,'80–100 mmHg'),(r'kpa',10.6,13.3,'10.6–13.3 kPa')],''),
('O₂ saturation',r'(?:SpO2|SaO2|O2 sat(?:uration)?|oxygen saturation|O2 saturations?|saturation)',[(r'%',95,100,'95–100%')],''),
('Sodium (Na)',r'(?:(?:serum |plasma )?(?:sodium|Na)\+?)',[(EQ+'|',135,145,'135–145 mEq/L')],'na'),
('Potassium (K)',r'(?:(?:serum |plasma )?(?:potassium|K)\+?)',[(EQ+'|',3.5,5.0,'3.5–5.0 mEq/L')],'k'),
('Chloride (Cl)',r'(?:chloride|Cl)-?',[(EQ+'|',98,106,'98–106 mEq/L')],'cl'),
('Anion gap',r'anion gap',[(EQ+'|',8,12,'8–12 mEq/L')],''),
('Glucose',r'(?:(?:fasting |random |capillary |blood |plasma |serum )*(?:glucose|blood sugar|sugar))',[(MG+'|',70,99,'70–99 mg/dL fasting; below 140 two hours after food'),(MM,3.9,5.5,'3.9–5.5 mmol/L fasting; below 7.8 two hours after food')],'glu'),
('HbA1c',r'(?:HbA1c|Hb ?A1c|A1c|glycated haemoglobin|glycated hemoglobin)',[(r'%',4,5.69,'below 5.7% (diabetes: 6.5% or more)')],'up'),
('BUN',r'(?:BUN|blood urea nitrogen)',[(MG+'|',7,20,'7–20 mg/dL')],''),
('Urea',r'(?:blood |serum )?urea',[(MM,2.5,7.1,'2.5–7.1 mmol/L'),(MG,15,45,'15–45 mg/dL')],''),
('Creatinine',r'(?:serum )?creatinine',[(MG,0.6,1.2,'0.6–1.2 mg/dL'),(UM,53,106,'53–106 µmol/L')],'kid'),
('eGFR',r'(?:eGFR|GFR|estimated GFR|creatinine clearance)',[(r'ml/min\S*(?: ?/? ?1\.73 ?m2?)?|',90,130,'90 mL/min or more')],'low'),
('Calcium',r'(?:(?:serum |total |corrected )*(?:calcium|Ca)(?:2\+)?)',[(MG,8.5,10.5,'8.5–10.5 mg/dL'),(MM,2.1,2.6,'2.1–2.6 mmol/L')],'ca'),
('Phosphate',r'(?:serum )?(?:phosphate|phosphorus|PO4)',[(MG,2.5,4.5,'2.5–4.5 mg/dL'),(MM,0.8,1.5,'0.8–1.5 mmol/L')],'kid'),
('Magnesium',r'(?:serum )?(?:magnesium|Mg)(?:2\+)?',[(MG,1.7,2.2,'1.7–2.2 mg/dL'),(MM+'|meq/l',0.7,1.0,'0.7–1.0 mmol/L')],'mg'),
('Albumin',r'(?:(?:serum |plasma )?albumin)',[(GD,3.5,5.0,'3.5–5.0 g/dL'),(GL,35,50,'35–50 g/L')],''),
('Total bilirubin',r'(?:(?:total |serum )*bilirubin)',[(MG+'|',0.2,1.2,'0.2–1.2 mg/dL'),(UM,3,21,'3–21 µmol/L')],'kid bil'),
('Direct bilirubin',r'(?:direct|conjugated) bilirubin',[(MG+'|',0,0.3,'0–0.3 mg/dL'),(UM,0,5,'0–5 µmol/L')],'kid up'),
('ALT',r'(?:ALT|SGPT)',[(r'[iu]*u/l|',7,40,'about 7–40 U/L')],'up'),
('AST',r'(?:AST|SGOT)',[(r'[iu]*u/l|',8,40,'about 8–40 U/L')],'up'),
('ALP',r'(?:ALP|alkaline phosphatase)',[(r'[iu]*u/l|',40,130,'about 40–130 U/L')],'kid'),
('LDH',r'(?:serum )?LDH',[(r'[iu]*u/l',140,280,'about 140–280 U/L')],''),
('Amylase',r'(?:serum )?amylase',[(r'[iu]*u/l|',30,110,'about 30–110 U/L')],'up'),
('CK',r'(?:CK|CPK|creatine kinase)',[(r'[iu]*u/l|',30,200,'about 30–200 U/L')],'up'),
('CRP',r'(?:CRP|C-reactive protein)',[(r'mg/l',0,5,'below 5 mg/L'),(r'mg/dl',0,0.5,'below 0.5 mg/dL')],'up'),
('ESR',r'ESR',[(r'mm(?:/ ?(?:h|hr|hour|1st hour)| in the first hour)?|',0,20,'below about 20 mm/h')],'up'),
('Uric acid',r'(?:serum )?(?:uric acid|urate)',[(MG,3.5,7.0,'3.5–7.0 mg/dL')],''),
('Lactate',r'(?:serum )?lactate',[(MM+'|meq/l|',0.5,2.0,'0.5–2.0 mmol/L')],''),
('Hemoglobin (Hb)',r'(?:Hb|Hgb|ha?emoglobin)',[(GD+'|',0,0,'HB'),(GL,0,0,'HBL')],'hb kid'),
('Hematocrit',r'(?:Hct|ha?ematocrit)',[(r'%',36,50,'men 41–50%, women 36–44%')],'kid'),
('MCV',r'MCV',[(r'fl|',80,100,'80–100 fL')],'kid'),
('MCH',r'MCH',[(r'pg|',27,33,'27–33 pg')],'kid'),
('MCHC',r'MCHC',[(GD+'|',32,36,'32–36 g/dL')],'kid'),
('RDW',r'RDW',[(r'%',11.5,14.5,'11.5–14.5%')],''),
('White cells (WBC)',r'(?:WBCs?|white (?:blood )?cells?(?: count)?|leu[ck]ocytes?|TLC)',[('COUNT',4000,11000,'4,000–11,000 /µL')],'cnt kid csf'),
('Platelets',r'(?:platelets?|PLT)(?: count)?',[('COUNT',150000,450000,'150,000–450,000 /µL')],'cnt'),
('Reticulocytes',r'(?:reticulocytes?|retics?)(?: count)?',[(r'%',0.5,2.0,'0.5–2.0%')],'kid'),
('INR',r'INR',[(None,0.8,1.2,'0.8–1.2 (2–3 on warfarin)')],''),
('PT',r'(?:PT|prothrombin time)',[(r's|sec|seconds',11,14,'11–14 seconds')],''),
('aPTT',r'a?PTT',[(r's|sec|seconds',25,35,'25–35 seconds')],''),
('Fibrinogen',r'fibrinogen',[(MG,200,400,'200–400 mg/dL'),(GL,2,4,'2–4 g/L')],''),
('Ferritin',r'(?:serum )?ferritin',[(r'ng/ml|[uµμ]g/l|mcg/l',15,300,'men 30–300, women 15–150 ng/mL')],'fer'),
('Serum iron',r'(?:serum )?iron',[(r'[uµμ]g/dl|mcg/dl',60,170,'60–170 µg/dL')],''),
('TIBC',r'(?:TIBC|total iron.binding capacity)',[(r'[uµμ]g/dl|mcg/dl',250,450,'250–450 µg/dL')],''),
('Transferrin saturation',r'(?:transferrin saturation|TSAT)',[(r'%',20,50,'20–50%')],''),
('Vitamin B12',r'(?:vitamin )?B12',[(r'pg/ml',200,900,'200–900 pg/mL')],''),
('TSH',r'TSH',[(r'm[iu]*u/l|[uµμ]iu/ml|[uµμ]u/ml|',0.4,4.0,'0.4–4.0 mIU/L')],''),
('PTH',r'(?:PTH|parathyroid hormone)',[(r'pg/ml|',10,65,'10–65 pg/mL')],''),
('Vitamin D (25-OH)',r'(?:25-?\(?OH\)?[- ]?|25-hydroxy ?)?vitamin D3?',[(r'ng/ml',20,50,'20–50 ng/mL')],''),
('Morning cortisol',r'(?:(?:morning|8 ?am|am|serum) )*cortisol',[(r'[uµμ]g/dl|mcg/dl',5,25,'about 5–25 µg/dL in the morning')],''),
('Prolactin',r'(?:serum )?prolactin',[(r'ng/ml|[uµμ]g/l',0,25,'below 25 ng/mL')],'up'),
('PSA',r'PSA',[(r'ng/ml|',0,4,'below 4 ng/mL')],'up'),
('AFP',r'(?:AFP|alpha-?fetoprotein)',[(r'ng/ml',0,10,'below 10 ng/mL')],'up'),
('Osmolality (serum)',r'(?:serum|plasma) osmolal?r?ity',[(r'mosm/\S+|',275,295,'275–295 mOsm/kg')],''),
('Heart rate',r'(?:(?:heart |pulse )rate|pulse|HR|PR|P)',[(r'(?:beats? ?(?:/|per) ?min\w*|bpm|/ ?min\w*|)',60,100,'60–100 /min')],'kid hr'),
('Respiratory rate',r'(?:respiratory rate|RR|respirations?|breathing rate)',[(r'(?:breaths? ?(?:/|per) ?min\w*|/ ?min\w*|)',12,20,'12–20 /min')],'kid'),
('Temperature',r'(?:temperature|temp|T|fever(?: up)?|febrile)',[(r'° ?c|º ?c|c\b|celsius',36.1,37.5,'36.1–37.5 °C')],'temp'),
('Ejection fraction',r'(?:(?:LV)?EF|(?:left ventricular )?ejection fraction)',[(r'%',55,70,'55–70%')],''),
('FEV₁/FVC',r'FEV1 ?/ ?FVC(?: ratio)?',[(r'%|',70,100,'70% or more')],'low ratio'),
('DLCO',r'DLCO',[(r'%',80,120,'80% of predicted or more')],'low'),
('Eye pressure (IOP)',r'(?:IOP|intraocular pressure|eye pressure)',[(r'mm ?hg|',10,21,'10–21 mmHg')],''),
('BMI',r'BMI',[(r'kg/m2?|',18.5,24.9,'18.5–24.9 kg/m²')],''),
('HbA2',r'(?:Hb ?A2|hemoglobin A2)',[(r'%',1.5,3.5,'1.5–3.5%')],''),
('HbF',r'(?:Hb ?F|fetal hemoglobin)',[(r'%',0,1,'below 1% in adults')],'up kid'),
]
LINK=r'(?:\s*\([^()\d]{1,25}\))?(?:\s*(?:levels?|counts?|concentrations?|values?|rates?|is|was|were|of|are|at|now|still|only|about|around|approximately|has|had|have|risen|fallen|dropped|rises|falls|rose|fell|to|today|again|low|high|raised|elevated|normal|and regular|regular|irregular|just|as|ranges?|from|shows?|on room air|up|reaching|over|above|below|=|:|,)(?=[\s\d:=,<>]))*\s*[:=]?\s*'
NUM=r'([<>≥≤]?\s*\d{1,3}(?:,\d{3})+(?:\.\d+)?|[<>≥≤]?\s*\d+(?:\.\d+)?)'
AGE=re.compile(r'\b(\d{1,3})[- ]?(day|week|month|year|yr)s?[- ]?(?:old|of age)?',re.I)
def age(s):
    m=re.search(r'\b(\d{1,3})\s*[- ]?\s*(day|week|month|year|yr)s?[- ]?\s*old',s,re.I) or re.search(r'\baged? (\d{1,3})()',s,re.I)
    if m: return float(m[1])/{'d':365,'w':52,'m':12}.get((m[2] or 'y')[0].lower(),1)
    if re.search(r'\b(newborn|neonate|infant|baby|toddler|child|preterm)\b',s,re.I): return 1
def sex(s):
    f=re.search(r'\b(woman|women|female|girl|lady|she|her|pregnan\w+|mother|housewife)\b',s,re.I); m=re.search(r'\b(man|men|male|boy|he|his|gentleman|father)\b',s,re.I)
    return ('f' if f.start()<m.start() else 'm') if f and m else 'f' if f else 'm' if m else None
def count(v,rest,plt):
    r=rest[:16].lower(); v2=v
    if re.match(r'\s*(?:[x×*]\s*)?10\s*\^?\s*[39]|\s*k\b|\s*(?:thousand|g/l\b)',r): v2=v*1000
    elif re.match(r'\s*(?:[x×*]\s*)?10\s*\^?\s*6',r): return None
    elif v<1000:
        if re.match(r'\s*(?:/|per|cells|%|years?|days?)',r) and not plt: return None
        v2=v*1000 if (plt and 1<=v<=1500) else (v*1000 if 0.1<=v<=60 and re.match(r'\s*(?:[,.;)]|$|and)',r) else None)
    return v2
def find(s0):
    s=s0.translate(SUB); a=age(s); sx=sex(s); kid=a is not None and a<12; preg=re.search(r'pregnan|gestation|weeks? pregnant',s,re.I); csf=re.search(r'\bCSF\b|cerebrospinal|fluid is|thoracentesis|pleural tap|lumbar puncture|pleural fluid|synovial|joint fluid|aspirat|ascitic|urin(?:e|alysis)|HPF|high.power|dialysate|fluid analysis|peritoneal fluid',s,re.I)
    out=[]; used=[]
    for name,words,units,fl in T:
        fl=fl.split(); cs=0 if len(re.sub(r'\W','',words))>9 or name in('BUN',) else 0
        flags=0 if any(x in fl for x in('na','k','cl','ca','mg','temp','hr','ph')) and name not in('Heart rate','Temperature') else re.I
        w=words
        for m in re.finditer(r'(?<![A-Za-z0-9/-])'+(('(?:'+w+')') if flags else '(?:'+w+'|'+w.replace('serum','Serum').replace('sodium','Sodium').replace('potassium','Potassium').replace('chloride','Chloride').replace('calcium','Calcium').replace('magnesium','Magnesium')+')')+r'(?![A-Za-z])'+LINK+NUM,s,flags):
            if name in('Heart rate',) and re.match(r'(P|PR|HR)\b',m[0]) is None and re.match(r'p\b',m[0]): continue
            if name=='Temperature' and re.match(r't\b',m[0]): continue
            if any(m.start(1)<e and m.end(1)>b for b,e in used): continue
            pre=s[max(0,m.start()-28):m.start()].lower(); 
            if re.search(r'(urin\w*|csf|pleural|synovial|fluid|24-hour|spot|stool|sweat|target|goal|tissue|ionised|ionized|direct|post-?void)\s*(?:serum\s*)?$',pre): continue
            if 'csf' in fl and csf: continue
            if name in('Glucose','Albumin','LDH','White cells (WBC)','pH','Sodium (Na)','Potassium (K)','Creatinine','Osmolality (serum)') and csf and re.search(r'(csf|cerebrospinal|pleural|synovial|fluid|urin\w*|aspirate|dialysate)[^.;]{0,60}$',s[max(0,m.start()-70):m.start()],re.I) and not re.search(r'(serum|blood|plasma)[^.;]{0,25}$',s[max(0,m.start()-30):m.start()+8],re.I): continue
            raw=m[1].strip(); v=float(re.sub(r'[^\d.]','',raw)); rest=s[m.end(1):]
            if re.match(r'\s*(?:-|–|to)\s*\d',rest) and name!='Temperature' and not re.match(r'\s*to\s*\d',rest): continue   # a range, not one value
            if re.match(r'\s*(?:\(|,)?\s*\(?(?:normal|reference|ref\.?|N[:=])',rest,re.I): continue
            if re.search(r'\((?:normal|reference|ref)',rest[:45],re.I): continue
            if re.match(r'[- ]?(?:years?|days?|weeks?|months?|hours?|cm|kg|times|x\b(?! ?10)|out of|th\b|mg/kg|ml/kg|%\s*(?:saline|NaCl|dextrose|solution))',rest,re.I): continue
            hit=None
            for u,*r in units:
                if u=='COUNT': 
                    vv=count(v,rest,name=='Platelets'); 
                    if vv is None: break
                    hit=(vv,r); mu=re.match(r'\s*(?:(?:[x×*]\s*)?10\s*\^?\s*[39]\s*)?(?:/|per )?\s*(?:cells ?/ ?)?(?:(?:cells|mm3|mm\^3|[uµμ]l|microliter|l|ml)\b)?(?:/(?:mm3|[uµμ]l|l))?',rest,re.I); break
                if u is None: hit=(v,r); mu=re.match('',rest); break
                mu=re.match(r'\s*(?:'+u+r')(?![A-Za-z])',rest,re.I)
                if mu is not None and (mu[0].strip() or re.match(r'\s*(?:[,.;)]|$|and\b|with\b|but\b|on\b|\()',rest)): hit=(v,r); break
                # several values share one unit: "Na 140 and Cl 88 mEq/L"
            if not hit: continue
            v,(lo,hi,tx)=hit
            if name=='pH' and not 6.7<=v<=7.9: continue
            lim={'Sodium (Na)':(95,190),'Potassium (K)':(1,10),'Chloride (Cl)':(60,140),'HCO₃':(2,60),'PaCO₂':(8,150),'PaO₂':(20,600),'Glucose':(.5,2000),'Hemoglobin (Hb)':(2,250),'Heart rate':(20,300),'Respiratory rate':(4,90),'Temperature':(28,43),'O₂ saturation':(40,100),'MCV':(45,140),'BMI':(10,80),'ESR':(1,160),'PSA':(0,2000),'Eye pressure (IOP)':(2,80),'INR':(.5,20),'TSH':(0,300),'PTH':(0,4000),'eGFR':(1,200),'FEV₁/FVC':(.15,100),'Ejection fraction':(5,90)}.get(name)
            if lim and not lim[0]<=v<=lim[1]: continue
            unit=mu[0].strip(' .,;'); st=''
            if 'glu' in fl:
                g=v*(18 if hi<10 else 1); st='Low' if g<70 else 'Normal' if g<100 else 'High' if g>=(126 if re.search('fasting',m[0],re.I) else 140) else ('Slightly high' if re.search('fasting',m[0],re.I) else 'Normal unless fasting')
            elif 'hb' in fl:
                k=10 if tx=='HBL' or v>25 else 1; lo,hi=(13.5,17.5) if sx=='m' else (12.0,15.5) if sx=='f' else (12.0,17.5)
                tx=('men 13.5–17.5, women 12.0–15.5 g/dL') if k==1 else 'men 135–175, women 120–155 g/L'
                if preg: tx+=' (pregnancy: 11.0 or more)' if k==1 else ' (pregnancy: 110 or more)'; lo=11
                x=v/k; st='Low' if x<lo else 'High' if x>hi else 'Normal'
            elif 'fer' in fl:
                lo,hi=(30,300) if sx=='m' else (15,150) if sx=='f' else (15,300); st='Low' if v<lo else 'High' if v>hi else 'Normal'
            elif 'ratio' in fl:
                x=v*100 if v<=1.2 else v; st='Low' if x<70 or (x<=70 and raw[0] in '<≤') else 'Normal'
            else:
                if 'temp' in fl: st='Low' if v<35 else 'Normal' if v<=37.5 else 'Slightly high' if v<38 else 'High'
                else: st='Low' if v<lo else 'High' if v>hi else 'Normal'
            if 'up' in fl and st=='Low': st='Normal'
            if 'low' in fl and st=='High': st='Normal'
            if name=='eGFR': st='Normal' if v>=90 else 'Slightly low' if v>=60 else 'Low'
            if name=='HbA1c': st='Normal' if v<5.7 else 'Prediabetes range' if v<6.5 else 'High'
            if kid and 'kid' in fl: tx='depends on age ('+('adult: '+tx)+')'; st=''
            if name=='PaO₂' and re.search(r'L/min|FiO|oxygen (?:by|via|mask|through)|on (?:\d+ ?% )?oxygen|ventilat|intubat',s,re.I) and not re.search('room air',s,re.I): tx='80–100 mmHg on room air (higher is expected on oxygen)'; st='Low' if v<80 else ''
            shown=(raw+(' ' if unit and not unit.startswith('%') else '')+unit).strip()
            out.append((m.start(1),dict(t=name,v=shown,n=tx,s=st))); used.append((m.start(1),m.end(1)))
    if not (kid):
        for m in re.finditer(r'(?:\bBP|blood pressure)'+LINK+r'(\d{2,3})\s*/\s*(\d{2,3})',s,re.I):
            a1,b1=int(m[1]),int(m[2]); st='Low' if a1<90 else 'High' if a1>=140 or b1>=90 else 'Slightly low' if a1<100 or b1<60 else 'Normal' if a1<130 and b1<85 else 'Slightly high'
            if not any(m.start(1)<e and m.end(1)>b for b,e in used): out.append((m.start(1),dict(t='Blood pressure',v=f'{a1}/{b1} mmHg',n='90/60 to 120/80 mmHg (high: 140/90 or more)',s=st)))
    out.sort(key=lambda x:x[0]); r=[]; seen=set()
    for _,d in out:
        k=(d['t'],d['v'])
        if k in seen: continue
        seen.add(k); r.append(d)
    return r[:12]
if __name__=='__main__':
    import json,sys,random
    D=json.load(open('/home/claude/work/exam_sim/all.json')); A=D['past']+D['pr']+D['sh']+D['ai']; random.seed(3); H=[(q,find(q['s'])) for q in A]; H=[x for x in H if x[1]]
    print(len(A),'questions,',len(H),'with lab values,',sum(len(b) for _,b in H),'values')
    for q,b in random.sample(H,22): print('\n',q['s'][:420]); print('   ',' ; '.join(f"{d['t']} {d['v']} [{d['n']}] {d['s']}" for d in b))
