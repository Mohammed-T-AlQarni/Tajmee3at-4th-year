"""site data -> exam_sim/all.json (all questions, used by check.py, nv.py and build_explain.py)"""
import json,os
W='/home/claude/work'; S=W+'/out/site/data/'
def load(f): t=open(S+f+'.js').read(); t=t[t.index('=')+1:].strip().rstrip(';'); return json.loads(t)
def main(dst=W+'/exam_sim/all.json'):
    D=dict(past=load('questions')['q'],pr=load('pathrad_questions')['q'],sh=load('shaikah_questions')['q'],ai=load('lecture_questions')['q'],h=load('health_questions')['q'])
    os.makedirs(os.path.dirname(dst),exist_ok=True); json.dump(D,open(dst,'w'),ensure_ascii=False); print({k:len(v) for k,v in D.items()})
if __name__=='__main__': main()
