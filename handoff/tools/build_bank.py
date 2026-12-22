"""Build normalized JSON question banks from bank/*.dsl.

Usage: python3 tools/build_bank.py   (run from the work directory)
Outputs go to out/data/ and figure assets to out/site/assets/fig/.
"""
import json, os, re, sys, shutil, collections, hashlib
sys.path.insert(0, os.path.dirname(__file__))
from parse_dsl import load_all, pages, SRCFILES
from refs import REFS
from PIL import Image

L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
PDF_PAGES = {'b12': 312, 'b3': 141, 'b4': 111, 'f1': 102, 'f2': 147, 'f3': 92, 'f4': 83, 'g1': 126, 'g2': 75, 'g3': 146, 'g4': 95}
BLOCK1_PAGES = set(range(129, 144)) | set(range(285, 305))   # b12 pages headed "Block 1 Questions"
OUT = 'out'
FIGSRC = 'figs_raw'
FIGDST = os.path.join(OUT, 'site', 'assets', 'fig')
errors, warnings = [], []

def expand_ref(f):
    f = f.strip()
    m = re.match(r'^@(\w+)\s*(.*)$', f)
    if m:
        key, loc = m.groups()
        if key not in REFS:
            errors.append(f'unknown ref key {key}')
            return f
        return REFS[key] + (f' {loc.strip()}' if loc.strip() else '')
    return f

def printed_letter(k):
    k = (k or '').strip()
    m = re.match(r'^([A-Za-z])(?![a-z])', k)
    if m and k.lower() not in ('none',):
        return m.group(1).upper(), ('?' in k or 'not sure' in k.lower() or ' or ' in k.lower())
    return None, False

ROTBLOCK = {'Neurology': '3', 'Neurosurgery': '3', 'Gastroenterology': '3', 'Colorectal & Hepatobiliary Surgery': '3', 'Infectious Disease': '3', 'ENT': '3', 'Ophthalmology': '3',
            'Endocrinology': '4', 'Endocrine Surgery': '4', 'Hematology': '4', 'Lymphoma & Oncology': '4', 'Vascular Surgery': '4', 'Breast Surgery': '4', 'Plastic Surgery': '4'}

def block_of(src, p0, rot=None):
    if src == 'b12':
        return ('1', 'Block 1') if p0 in BLOCK1_PAGES else ('1-2', 'Blocks 1 & 2')
    if src in ('f1', 'f2', 'f3', 'f4'):
        return ('1-2', 'Blocks 1 & 2')
    if src.startswith('g'):
        b = ROTBLOCK[rot]
        return (b, f'Block {b}')
    return (src[1:], f'Block {src[1:]}')

def item_id(it):
    src = it['ctx']['src']
    k = it['key']
    if it['kind'] in ('Q', 'UQ'):
        m = re.match(r'^(\d+)([a-z0-9]*)$', k)
        return f"{src}-p{int(m.group(1)):03d}{m.group(2)}"
    if it['kind'] == 'SET':
        m = re.match(r'^(\d+)([a-z0-9]*)$', k)
        return f"{src}-p{int(m.group(1)):03d}{m.group(2)}"
    setkey, _, n = k.partition('.')
    m = re.match(r'^(\d+)([a-z0-9]*)$', setkey)
    return f"{src}-p{int(m.group(1)):03d}{m.group(2)}-{n}"

def teaching(it):
    return {
        'concise': it['W'],
        'detailed': it['M'],
        'variations': it['V'],
        'references': [expand_ref(f) for f in it['F']],
    }

fig_cache = {}
def figure(it, qid):
    if not it['FIG']:
        return None
    parts = [p.strip() for p in it['FIG'][0].split('|')]
    fn, alt = parts[0], parts[1] if len(parts) > 1 else ''
    credit = parts[2] if len(parts) > 2 else 'Image from the source question bank; original source not stated.'
    src = os.path.join(FIGSRC, fn)
    if not os.path.exists(src):
        errors.append(f'{qid}: missing figure {fn}')
        return None
    if fn not in fig_cache:
        os.makedirs(FIGDST, exist_ok=True)
        im = Image.open(src).convert('RGB')
        if im.width > 1100:
            im = im.resize((1100, int(im.height * 1100 / im.width)))
        out = os.path.splitext(fn)[0] + '.jpg'
        im.save(os.path.join(FIGDST, out), quality=85)
        fig_cache[fn] = out
    pg = int(fn.split('-')[1])
    return {'src': 'assets/fig/' + fig_cache[fn], 'alt': alt, 'credit': credit, 'source_pdf_page': pg}

def main():
    items = load_all('bank')
    sets, by_id = {}, {}
    # first pass: sets and ids
    for it in items:
        it['id'] = item_id(it)
        if it['kind'] == 'SET':
            sets[it['ctx']['src'] + ':' + it['key']] = it
    scored, unresolved, log = [], [], []
    seen = set()

    def base_record(it, qid, p0, p1):
        src = it['ctx']['src']
        blk, blabel = block_of(src, p0, it['ctx']['rot'])
        return {
            'id': qid, 'block': blk, 'block_label': blabel, 'block_group': '1-2' if src in ('b12', 'f1', 'f2', 'f3', 'f4') else blk,
            'rotation': it['ctx']['rot'], 'lecture': it['ctx']['lec'] or '',
            'source': {
                'file': SRCFILES[src], 'pdf_page_start': p0, 'pdf_page_end': p1,
                'printed_page_label': None,
                'question_number': it['attrs'].get('qn') or None,
                'exam_edition': it['attrs'].get('ed') or None,
                'dsl': f"{it['file']}:{it['line']}",
            },
        }

    def add(rec):
        if rec['id'] in seen:
            errors.append(f"duplicate id {rec['id']}")
        seen.add(rec['id'])

    # resolve ref clones later
    pending_refs = []
    for it in items:
        k = it['kind']
        if k == 'SET':
            continue
        qid = it['id']
        p0, p1 = pages(it)
        if it['attrs'].get('ref'):
            pending_refs.append(it)
            continue
        if k in ('UQ', 'U'):
            rec = base_record(it, qid, p0, p1)
            opts = [o['t'] for o in it['opts']]
            if k == 'U':
                st = sets.get(it['ctx']['src'] + ':' + it['key'].partition('.')[0])
                opts = list(st['O']) if st else []
                rec['emq_set_id'] = st['id'] if st else None
            rec.update({'type': 'EMQ' if k == 'U' else 'MCQ', 'stem': it['S'], 'options': opts,
                        'printed_key': it['K'] or None, 'reason': it['R']})
            add(rec); unresolved.append(rec); by_id[qid] = (it, rec)
            for d in it['DUP']:
                c = clone_dup(it, rec, d, unresolved_mode=True)
                if c: add(c); unresolved.append(c)
            continue
        rec = base_record(it, qid, p0, p1)
        if k == 'Q':
            opts = it['opts']
            if not opts:
                errors.append(f'{qid}: no options'); continue
            correct = [i for i, o in enumerate(opts) if o['ok']]
            if len(correct) != 1:
                errors.append(f'{qid}: {len(correct)} correct options'); continue
            ans = correct[0]
            rec.update({'type': 'MCQ', 'stem': it['S'],
                        'options': [{'id': L[i], 'text': o['t']} for i, o in enumerate(opts)],
                        'answer_index': ans, 'answer_id': L[ans]})
            added = [L[i] for i, o in enumerate(opts) if o['added']]
        else:  # EMQ stem
            skey = it['ctx']['src'] + ':' + it['key'].partition('.')[0]
            st = sets.get(skey)
            if not st:
                errors.append(f'{qid}: missing set {skey}'); continue
            a = (it['A'] or '').strip()[:1]
            if not a or L.index(a) >= len(st['O']):
                errors.append(f'{qid}: answer {it["A"]} not in set list of {len(st["O"])}'); continue
            ans = L.index(a)
            rec.update({'type': 'EMQ', 'stem': it['S'],
                        'options': [{'id': L[i], 'text': t} for i, t in enumerate(st['O'])],
                        'answer_index': ans, 'answer_id': L[ans],
                        'emq': {'set_id': st['id'], 'set_title': st['attrs'].get('t', '').replace('"', ''),
                                'stem_number': it['key'].partition('.')[2], 'set_note': st['CH'] or None}})
            added = []
        pl, unsure = printed_letter(it['K'])
        changed = bool(pl and pl != rec['answer_id'])
        rec['teaching'] = teaching(it)
        rec['figure'] = figure(it, qid)
        rec['audit'] = {
            'printed_key': it['K'] or None, 'printed_key_uncertain': unsure,
            'key_changed': changed, 'key_supplied': (it['K'] or '').strip().lower() == 'none' or not it['K'],
            'change_note': it['CH'] or None, 'reconstructed': bool(it['RC']), 'reconstruction_note': it['RC'] or None,
            'added_distractors': added, 'duplicate_of': None, 'other_locations': [d for d in it['DUP']],
            'verification': 'Answer and teaching reviewed by the editor against the cited reference(s); references cited from the editor\'s knowledge and not individually re-opened online during this build unless listed in the corrections log as web-checked.',
        }
        if changed and not it['CH']:
            errors.append(f'{qid}: key changed {pl}->{rec["answer_id"]} without CH note')
        add(rec); scored.append(rec); by_id[qid] = (it, rec)
        for d in it['DUP']:
            c = clone_dup(it, rec, d)
            if c: add(c); scored.append(c)

    for it in pending_refs:
        ref = it['attrs']['ref']
        if ref not in by_id:
            errors.append(f'{it["id"]}: ref {ref} not found'); continue
        oit, orec = by_id[ref]
        p0, p1 = pages(it)
        rec = json.loads(json.dumps(orec))
        rec.update(base_record(it, it['id'], p0, p1))
        if 'audit' in rec:
            rec['audit']['duplicate_of'] = ref
            rec['audit']['other_locations'] = []
            rec['audit']['printed_key'] = it['K'] or 'as original (see duplicate_of)'
            if it['CH']:
                rec['audit']['change_note'] = it['CH']
            rec['audit']['key_changed'] = bool(it['CH'] and 'printed' in it['CH'].lower())
        else:
            rec['duplicate_of'] = ref
        if 'emq' in rec:
            rec['emq']['set_id'] = rec['emq']['set_id'] + f'-r{p0}'
        add(rec)
        (unresolved if 'reason' in orec else scored).append(rec)

    # validation
    for r in scored:
        t = r['teaching']
        if not t['concise'] or not t['detailed']:
            errors.append(f"{r['id']}: missing explanation")
        if len(t['variations']) < 2:
            errors.append(f"{r['id']}: <2 variations")
        if not t['references']:
            errors.append(f"{r['id']}: no reference")
        if any(not (o['text'] or '').strip() for o in r['options']):
            errors.append(f"{r['id']}: empty option")
        if r['type'] == 'MCQ' and len(r['options']) < 3:
            warnings.append(f"{r['id']}: only {len(r['options'])} options")
        s = r['source']
        if not (1 <= s['pdf_page_start'] <= s['pdf_page_end'] <= PDF_PAGES[src_of(r)]):
            errors.append(f"{r['id']}: bad page range")
    # EMQ consistency: all stems of a set share identical option lists
    bys = collections.defaultdict(list)
    for r in scored:
        if r['type'] == 'EMQ':
            bys[r['emq']['set_id']].append(r)
    for sid, rs in bys.items():
        o0 = json.dumps(rs[0]['options'])
        if any(json.dumps(x['options']) != o0 for x in rs):
            errors.append(f'{sid}: inconsistent EMQ option lists')
    return scored, unresolved

def src_of(r):
    return {v: k for k, v in SRCFILES.items()}[r['source']['file']]

def clone_dup(it, rec, d, unresolved_mode=False):
    m = re.match(r'^(b12|b3|b4|f1|f2|f3|f4|g1|g2|g3|g4):(\d+)(?:-(\d+))?\s*(.*)$', d.strip())
    if not m or 'fill-in' in d:
        return None
    src, a, b, rest = m.groups()
    a = int(a); b = int(b) if b else a
    qn = None
    mq = re.search(r'qn=(\S+)', rest)
    if mq: qn = mq.group(1)
    pk = re.search(r'printed key ([A-Z])', rest)
    c = json.loads(json.dumps(rec))
    base = f'{src}-p{a:03d}'
    c['id'] = f'{base}-q{qn}' if qn else f'{base}-dup-{rec["id"][len(src)+1:]}'
    blk, blabel = block_of(src, a)
    c['block'], c['block_label'] = blk, blabel
    c['source'] = {'file': SRCFILES[src], 'pdf_page_start': a, 'pdf_page_end': b, 'printed_page_label': None,
                   'question_number': qn, 'exam_edition': None, 'dsl': rec['source']['dsl'] + ' (DUP)',
                   'locator_note': rest.strip() or None}
    if 'emq' in c:
        c['emq']['set_id'] = c['emq']['set_id'] + f'-d{a}'
    if unresolved_mode:
        return c
    c['audit']['duplicate_of'] = rec['id']
    c['audit']['other_locations'] = []
    c['audit']['printed_key'] = pk.group(1) if pk else 'as original (see duplicate_of)'
    c['audit']['key_changed'] = bool(pk and pk.group(1) != c['answer_id'])
    return c

if __name__ == '__main__':
    scored, unresolved = main()
    os.makedirs(os.path.join(OUT, 'data'), exist_ok=True)
    json.dump({'scored': scored, 'unresolved': unresolved}, open(os.path.join(OUT, 'data', '_build.json'), 'w'), ensure_ascii=False)
    c = collections.Counter((r['block_group'], r['type']) for r in scored)
    print('scored', len(scored), 'unresolved', len(unresolved), dict(c))
    print('errors', len(errors)); [print(' E', e) for e in errors[:60]]
    print('warnings', len(warnings)); [print(' W', w) for w in warnings[:20]]
