"""Prints the TBLQ line of index.html from study/tbl_sort.json: past pathology questions from lectures the university deleted (A = clearly from one)."""
import json,re,itertools
S=json.load(open('/home/claude/work/study/tbl_sort.json'))
N={'lung':'Pathology of the lung (TBL)','renal':'Renal pathology (TBL)','git':'Pathology of the gastrointestinal tract (TBL)','breast':'Breast pathology (TBL)','lab':'Histopathology laboratory overview','mol':'General molecular pathology'}
O=['lung','renal','git','breast','lab','mol']; out={}
for b in '1234':
    g=[]
    for t in sorted({v[1] for k,v in S.items() if str(v[0])==b and v[2]=='A'},key=lambda t:(O.index(t),)):
        d={}
        for k,v in S.items():
            m=re.match(r'pr-path(\d)-p0*(\d+)-q(\d+)$',k)
            if m and m[1]==b and v[1]==t and v[2]=='A': d.setdefault(int(m[2]),[]).append(int(m[3]))
        g.append([N[t],' '.join(f"{p}:{','.join(map(str,sorted(q)))}" for p,q in sorted(d.items()))])
    out['Pathology B'+b]=g
print('const TBLQ='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';')
