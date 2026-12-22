"""Write the compact site data file (out/site/data/questions.js) from out/data/_build.json."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, 'out/data/_build.json')))
SHORT = {'Block_3_4_Final_224_part1.pdf': '224 Block 3&4 Final collection (Ophth/ID/Neuro)', 'Block_3_4_Final_224_part2.pdf': '224 Block 3&4 Final collection (Neurosurg/Plastic/GI)', 'Block_3_4_Final_224_part3.pdf': '224 Block 3&4 Final collection (ENT/Endo/Colorectal/Onc)', 'Block_3_4_Final_224_part4.pdf': '224 Block 3&4 Final collection (Breast/Endo surg/Vascular/Haem)', 'Block_1_2_Final_224_part2.pdf': '224 Block 1&2 Final collection (Cardio/Pulm/Rheum)', 'Block_1_2_Final_224_part4.pdf': '224 Block 1&2 Final collection (Neph/Anaes/Pharm)', 'Block_1_2_Final_224_part1.pdf': '224 Block 1&2 Final collection (Gen/Thoracic/Cardiac)', 'Block_1_2_Final_224_part3.pdf': '224 Block 1&2 Final collection (Uro/Derm/Ortho)', 'BLOCK_1_2_Test_Bank_with_222_exams.pdf': 'Blocks 1-2 test bank',
         'BLOCK_3_CONTENT.pdf': 'Block 3 content', 'BLOCK_4_CONTENT.pdf': 'Block 4 content'}

def pages(s):
    a, b = s.get('pdf_page_start'), s.get('pdf_page_end')
    return str(a) if not b or b == a else f'{a}-{b}'

def src(s):
    o = {'f': SHORT.get(s['file'], s['file']), 'p': pages(s)}
    if s.get('question_number'): o['q'] = str(s['question_number'])
    if s.get('exam_edition'): o['ed'] = str(s['exam_edition'])
    return o

Q = []
import re
PK_OVERRIDE = {
    'b12-p125c-32': '',      # printed "PE?" - not an option letter
    'b4-p014a': 'D',         # printed "DB?" - D printed, B is the answer used
    'b12-p105d': 'A',        # this copy printed "A?"
    'b12-p218b': 'A',        # this copy printed A
}
for r in d['scored']:
    t = r['teaching']; au = r['audit']
    q = {'i': r['id'], 'b': '1-2' if r['block'] == '1' else r['block'], 'r': r['rotation'], 'l': r.get('lecture') or '', 't': r['type'],
         's': r['stem'], 'o': [x['text'] for x in r['options']], 'a': r['answer_index'], 'src': src(r['source']),
         'w': t['concise'], 'm': t['detailed'], 'v': t['variations'], 'f': t['references']}
    if r.get('emq'):
        q['e'] = {'sid': r['emq']['set_id'], 'st': r['emq'].get('set_title') or '', 'n': r['emq'].get('stem_number')}
    if r.get('figure'):
        q['fig'] = {'src': r['figure']['src'], 'alt': r['figure']['alt'], 'c': r['figure']['credit']}
    a = {}
    if au.get('printed_key') not in (None, ''): a['pk'] = au['printed_key']
    if au.get('key_changed'): a['kc'] = 1
    if au.get('key_supplied'): a['ks'] = 1
    if au.get('change_note'): a['cn'] = au['change_note']
    if au.get('reconstructed'): a['rc'] = au.get('reconstruction_note') or 1
    if au.get('added_distractors'): a['ad'] = au['added_distractors']
    if au.get('duplicate_of'): a['dup'] = au['duplicate_of']
    if a.get('kc'):
        # option(s) the PDF printed as the answer, shown in yellow after checking
        pk = PK_OVERRIDE.get(r['id'], a.get('pk', ''))
        xs = sorted({ord(c) - 65 for c in re.findall(r'(?<![A-Z])([A-J])(?![A-Z])', pk)})
        xs = [x for x in xs if 0 <= x < len(q['o']) and x != q['a']]
        if xs: a['px'] = xs
    if a: q['au'] = a
    Q.append(q)

U = []
for r in d['unresolved']:
    opts = r.get('options') or []
    opts = [o['text'] if isinstance(o, dict) else o for o in opts]
    U.append({'i': r['id'], 'b': '1-2' if r['block'] == '1' else r['block'], 'r': r['rotation'], 't': r.get('type', 'MCQ'), 's': r['stem'],
              'o': opts, 'pk': r.get('printed_key') or '', 'why': r.get('reason') or '', 'src': src(r['source'])})

os.makedirs(os.path.join(ROOT, 'out/site/data'), exist_ok=True)
with open(os.path.join(ROOT, 'out/site/data/questions.js'), 'w') as fh:
    fh.write('/* Clinical Rotations Quiz question bank. Generated; edit the DSL sources instead. */\n')
    fh.write('window.RQC_DATA=')
    json.dump({'built': '2026-12-09', 'q': Q, 'u': U}, fh, ensure_ascii=False, separators=(',', ':'))
    fh.write(';\n')
print(len(Q), 'scored', len(U), 'unresolved', os.path.getsize(os.path.join(ROOT, 'out/site/data/questions.js')) // 1024, 'KB')
