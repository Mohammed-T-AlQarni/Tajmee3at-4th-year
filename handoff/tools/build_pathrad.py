"""Build out/site/data/pathrad_questions.js from pr1/out/*.json (checked Pathology / Radiology past questions)."""
import json, os, re, glob, shutil
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PR = os.path.join(ROOT, 'pr1')
FIGDST = os.path.join(ROOT, 'out/site/assets/fig')
L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ROT = {'rad1': ('Radiology B1', '1-2'), 'path1': ('Pathology B1', '1-2'), 'rad2': ('Radiology B2', '1-2'), 'path2': ('Pathology B2', '1-2'),
       'rad3': ('Radiology B3', '3'), 'path3': ('Pathology B3', '3'), 'rad4': ('Radiology B4', '4'), 'path4': ('Pathology B4', '4')}
RELABEL = {'path1-p006-q15', 'path1-p050-q17', 'rad2-p024-q3'}
ORDER = ['rad1', 'path1', 'rad2', 'path2a', 'path2b', 'rad3', 'path3a', 'path3b', 'rad4', 'path4a', 'path4b']
ED = lambda e: (e or '').replace('220, 217, 216....', '220/217/216').replace('220, 217, 216', '220/217/216').strip() or None
norm = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())

def fig(path, alt):
    fn = os.path.basename(path); out = 'pr-' + os.path.splitext(fn)[0] + '.jpg'
    dst = os.path.join(FIGDST, out)
    if not os.path.exists(dst):
        im = Image.open(os.path.join(PR, path)).convert('RGB')
        if im.width > 1100: im = im.resize((1100, int(im.height * 1100 / im.width)))
        im.save(dst, quality=85)
    return {'src': 'assets/fig/' + out, 'alt': alt or '', 'c': 'Image from the past-paper file.'}

# existing site questions, for repeat tagging
t = open(os.path.join(ROOT, 'out/site/data/questions.js')).read()
OLD = json.loads(t[t.index('=') + 1:].rstrip().rstrip(';'))['q']
seen = {}
for q in OLD:
    if not (q.get('au') or {}).get('dup'):
        seen.setdefault(norm(q['s']) + '|' + norm(''.join(q['o'])), q['i'])

OVR = json.load(open(os.path.join(PR, 'overrides.json'))) if os.path.exists(os.path.join(PR, 'overrides.json')) else {}
Q, U, idmap, stats = [], [], {}, {}
SKIP = set(filter(None, os.environ.get('SKIP', '').split(',')))
for name in ORDER:
    if name in SKIP: continue
    p = os.path.join(PR, 'out', name + '.json')
    if not os.path.exists(p):
        print('missing', name); continue
    items = json.load(open(p))
    for it in items:   # reviewed fixes from the independent check
        ov = OVR.get(it['id'])
        if ov: it.update(ov)
    rot, blk = ROT[items[0]['file']] if items else ROT[name[:5].rstrip('ab')]
    st = stats.setdefault(rot, {'scored': 0, 'unscored': 0, 'changed': 0, 'rebuilt': 0})
    for it in items:
        rot, blk = ROT[it['file']]
        st = stats.setdefault(rot, {'scored': 0, 'unscored': 0, 'changed': 0, 'rebuilt': 0})
        qid = 'pr-' + it['id']
        while qid in idmap.values(): qid += 'x'
        idmap[it['id']] = qid
        src = {'f': rot + ' past questions', 'p': str(it['page']), 'q': str(it['qn']), 'ed': ED(it.get('ed'))}
        figs = it.get('figure'); figs = [figs] if isinstance(figs, str) else (figs or [])
        fo = [fig(f, it.get('fig_alt')) for f in figs]
        if it.get('unscored'):
            U.append({'i': qid, 'b': blk, 'r': rot, 't': it['type'], 's': it['stem'], 'o': it.get('options') or [],
                      'pk': it.get('printed_key') or '', 'why': it['unscored']['why'], 'src': src, 'nw': 1})
            st['unscored'] += 1
            continue
        a = L.index(it['answer'])
        q = {'i': qid, 'b': blk, 'r': rot, 'l': '', 't': it['type'], 's': it['stem'], 'o': it['options'], 'a': a,
             'w': it['w'], 'm': it['m'], 'v': it['v'], 'f': it['f'], 'src': src, 'nw': 1}
        if fo: q['fig'] = fo[0] if len(fo) == 1 else fo
        if it['type'] == 'EMQ':
            s = it['emq_set']
            q['e'] = {'sid': 'pr-' + s['id'], 'st': s.get('title') or '', 'n': str(it['qn'])}
        au = {}
        pk = (it.get('printed_key') or '').strip()
        if it['id'] in RELABEL: pk = ''
        if pk: au['pk'] = pk
        if it['id'] in RELABEL: it['key_changed']=False; pk=''
        if it.get('key_changed'):
            au['kc'] = 1; au['cn'] = it.get('change_note') or ''; st['changed'] += 1
        elif it.get('key_supplied') or not pk:
            au['ks'] = 1
            if it.get('change_note'): au['cn'] = it['change_note']
        if it.get('rebuilt'):
            st['rebuilt'] += 1
            # show the note only for real rebuilds, not spelling / tidy-up fixes
            if re.search(r'rebuilt|distractor|only (one|two) option|incomplete|was printed as|not correct|asks |narrowed|options test|replaced the duplicate|cannot be', it['rebuilt'], re.I):
                au['rc'] = it['rebuilt']
        # repeats: inside these files first, then against the rest of the site
        rep = it.get('repeat_of')
        key = norm(it['stem']) + '|' + norm(''.join(it['options']))
        if rep and rep in idmap: au['dup'] = idmap[rep]
        elif key in seen: au['dup'] = seen[key]
        else: seen[key] = qid
        if au: q['au'] = au
        Q.append(q); st['scored'] += 1
# a repeat must point at a scored question
ids = {q['i'] for q in Q} | {q['i'] for q in OLD}
for q in Q:
    d = (q.get('au') or {}).get('dup')
    if d and d not in ids: del q['au']['dup']
with open(os.path.join(ROOT, 'out/site/data/pathrad_questions.js'), 'w') as fh:
    fh.write('window.RQC_PR=' + json.dumps({'q': Q, 'u': U}, ensure_ascii=False, separators=(',', ':')) + ';\n')
for r, s in stats.items(): print(r, s)
print('total scored', len(Q), 'unscored', len(U), 'repeats', sum(1 for q in Q if (q.get('au') or {}).get('dup')))
