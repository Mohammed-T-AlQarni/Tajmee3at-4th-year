"""Build out/site/data/health_questions.js: Occupational Medicine and Medical Ethics past questions.
Questions and answer keys are taken as printed in the two past-paper PDFs (not reviewed)."""
import json, os, re, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(ROOT, 'health'); sys.path.insert(0, H)
import manual as M
LET = 'ABCDEFGHIJKLMNOP'
ED = {'223': '223', '221': '221', '219': '219', '218': '218', '220, 217, 216': '220/217/216'}
def clean(s):
    s = re.sub(r'\s+', ' ', s or '').strip()
    return s
Q, U = [], []
def add(rot, tag, p, y, n, s, o, k, e=None, fig=None, sub=''):
    i = f'h-{tag}-p{p:02d}{sub}-{n}'
    while any(x['i'] == i for x in Q): i += 'b'
    src = {'f': rot + ' past questions', 'p': str(p), 'q': str(n), 'ed': ED[y]}
    q = {'i': i, 'b': 'H', 'r': rot, 't': 'EMQ' if e else 'MCQ', 's': clean(s), 'o': [clean(x) for x in o],
         'a': LET.index(k.upper()), 'src': src, 'hl': 1}
    if e: q['e'] = e
    if fig: q['fig'] = fig
    assert 0 <= q['a'] < len(q['o']), (i, k, o)
    Q.append(q)
def unscored(rot, tag, p, y, n, s, o, why):
    U.append({'i': f'h-{tag}-p{p:02d}-{n}', 'b': 'H', 'r': rot, 't': 'MCQ', 's': clean(s), 'o': [clean(x) for x in o], 'pk': '', 'why': why,
              'src': {'f': rot + ' past questions', 'p': str(p), 'q': str(n), 'ed': ED[y]}})

# ---- Occupational Medicine ----
occ = json.load(open(os.path.join(H, 'occ_raw.json')))
for q in occ:
    p, n = q['p'], q['n']; fx = M.OCC_FIX.get((p, n), {})
    o, k = fx.get('o', q['o']), fx.get('k', q['k'])
    if p == 77:
        add('Occupational Medicine', 'occ', p, q['y'], n, q['s'], M.OCC_EMQ_P77['o'], k, e={'sid': 'h-occ-p77', 'st': M.OCC_EMQ_P77['st'], 'n': str(n)})
        continue
    add('Occupational Medicine', 'occ', p, q['y'], n, q['s'], o, k, fig=fx.get('fig'))
# ---- Medical Ethics ----
eth = json.load(open(os.path.join(H, 'eth_raw.json')))
manual_pages = {28, 29, 41, 42, 43, 49, 50}
items = []
for q in eth:
    if q['p'] in manual_pages: continue
    key = (q['p'], q['n'])
    if key in M.ETH_UNSCORED:
        items.append(('u', q['p'], q['y'], q['n'], q['s'], q['o'], M.ETH_UNSCORED[key])); continue
    fx = M.ETH_FIX.get(key, {})
    if q['p'] == 25 and 71 <= q['n'] <= 74:
        items.append(('e', q['p'], q['y'], q['n'], q['s'], M.ETH_EMQ_P25['o'], fx.get('k', q['k']), {'sid': 'h-eth-p25', 'st': M.ETH_EMQ_P25['st'], 'n': str(q['n'])}, '')); continue
    items.append(('q', q['p'], q['y'], q['n'], q['s'], q['o'], fx.get('k', q['k'])))
for m in M.ETH_MANUAL + M.ETH_MANUAL_MCQ_P48:
    items.append(('q', m['p'], m['y'], m['n'], m['s'], m['o'], m['k']))
for (p, y, sid, st, opts, rows) in M.ETH_EMQ:
    for (n, s, k) in rows:
        items.append(('e', p, y, n, s, opts, k, {'sid': f'h-eth-p{p}{sid}', 'st': st, 'n': str(n)}, sid))
# keep page order (stable within a page)
items.sort(key=lambda t: t[1])
for t in items:
    if t[0] == 'u': unscored('Medical Ethics', 'eth', t[1], t[2], t[3], t[4], t[5], t[6])
    elif t[0] == 'e': add('Medical Ethics', 'eth', t[1], t[2], t[3], t[4], t[5], t[6], e=t[7], sub=t[8])
    else: add('Medical Ethics', 'eth', t[1], t[2], t[3], t[4], t[5], t[6])
# ---- mark exact repeats (same stem and options) so "Delete duplicates" works ----
norm = lambda q: re.sub(r'[^a-z0-9؀-ۿ]', '', (q['s'] + '|' + '|'.join(q['o'])).lower())
seen = {}
for q in Q:
    k = (q['r'], norm(q))
    if k in seen: q['au'] = {'dup': seen[k]}
    else: seen[k] = q['i']
out = os.path.join(ROOT, 'out/site/data/health_questions.js')
with open(out, 'w') as fh:
    fh.write('window.RQC_HEALTH=' + json.dumps({'q': Q, 'u': U}, ensure_ascii=False, separators=(',', ':')) + ';\n')
for f in os.listdir(os.path.join(H, 'fig')):
    shutil.copy(os.path.join(H, 'fig', f), os.path.join(ROOT, 'out/site/assets/fig', f))
from collections import Counter
print(Counter(q['r'] for q in Q), 'repeats', sum(1 for q in Q if q.get('au')), 'unscored', len(U))
print(Counter((q['r'], q['src']['ed']) for q in Q))
