"""Write the AI variation question file (out/site/data/ai_questions.js) from aivar/ai_questions.json."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = json.load(open(os.path.join(ROOT, 'aivar/ai_questions.json')))
for q in A:
    if not q.get('m'): q.pop('m', None)
    if not q.get('v'): q.pop('v', None)
p = os.path.join(ROOT, 'out/site/data/ai_questions.js')
with open(p, 'w') as fh:
    fh.write('window.RQC_AI=' + json.dumps(A, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(len(A), 'AI questions', os.path.getsize(p) // 1024, 'KB')
