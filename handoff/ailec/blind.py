import json,sys,hashlib
i=sys.argv[1]; key=len(sys.argv)>2; d=json.load(open(f'/home/claude/work/ailec/out/{i}.json'))
H=lambda x:int(hashlib.md5(x.encode()).hexdigest(),16)
print('##',i,d.get('title',''))
for n,q in enumerate(d['questions'],1):
    o=sorted([(q['correct'],'')]+[(w['t'],w['why']) for w in q['wrong']],key=lambda x:H(q['stem']+x[0]))
    if not key: print(f"\nQ{n}. {q['stem']}"); [print('  ','ABCD'[k],a) for k,(a,b) in enumerate(o)]
    else:
        print(f"\nQ{n} KEY {'ABCD'[[a for a,b in o].index(q['correct'])]}. {q['correct']} | slides {q['slides']}{' file '+str(q['file']) if q.get('file',1)!=1 else ''} | {q['tag']}\n  why: {q['why']}\n  key point: {q['key']}")
        [print('  x','ABCD'[k],a,'=>',b) for k,(a,b) in enumerate(o) if b]
        if q.get('note'): print('  note:',q['note'])
