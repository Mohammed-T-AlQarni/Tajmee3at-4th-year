import json,sys,hashlib,os
R='/home/claude/work/ailec'; i=sys.argv[1]; key=len(sys.argv)>2; d=json.load(open(f'{R}/out/{i}.json'))
B=json.load(open(R+'/stems_before_pics.json')).get(i,{}) if os.path.exists(R+'/stems_before_pics.json') else {}
H=lambda x:int(hashlib.md5(x.encode()).hexdigest(),16)
P=lambda q,k:'; '.join(f"{R}/pics/{i}/{p['f']}.jpg ({p['cap']})" for p in q.get(k) or [])
print('##',i,d.get('title',''),'| max_n',d.get('max_n'))
for q in d['questions']:
    n=q['n']; o=sorted([(q['correct'],'')]+[(w['t'],w['why']) for w in q['wrong']],key=lambda x:H(q['stem']+x[0]))
    st='' if B.get(str(n))==q['stem'] else (' [NEW]' if str(n) not in B else ' [CHANGED]')
    if not key or True:
        print(f"\nQ{n}{st}. {q['stem']}")
        if q.get('pics'): print('   PICTURE:',P(q,'pics'))
        [print('  ','ABCD'[k],a) for k,(a,b) in enumerate(o)]
    if key:
        print(f"  KEY {'ABCD'[[a for a,b in o].index(q['correct'])]}. {q['correct']} | slides {q['slides']}{' file '+str(q['file']) if q.get('file',1)!=1 else ''} | {q['tag']}\n  why: {q['why']}\n  key point: {q['key']}")
        [print('  x','ABCD'[k],'=>',b) for k,(a,b) in enumerate(o) if b]
        if q.get('note'): print('  note:',q['note'])
        if q.get('pics_after'): print('  AFTER ANSWERING:',P(q,'pics_after'))
