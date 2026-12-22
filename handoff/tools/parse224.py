"""Parse the 224 'Block 1&2 (Final)' PDF text into items."""
import json, re, sys
s = json.load(open(sys.argv[1]))
keys = {k: v for k, v in s['keys'].items()}
OPT = re.compile(r'^([A-L])\s*[\.\-\)]\s*(.+)$')
QL = re.compile(r'^Q\s*(\d+)\s*[:\.]\s*(.*)$')
items = []; sets = []; TAGS = {}
for pn, sec, body in s['log']:
    active = None            # current EMQ option list (dict)
    cur = None
    def newset(pn=pn):
        st = {'id': f'S{len(sets)+1}', 'page': pn, 'sec': sec, 'opts': []}
        sets.append(st); return st
    pending_opts = None      # options collected while no stem is open
    for raw in body:
        segs = [x.strip() for x in re.split(r'\s{2,}', raw.strip())]
        tags = [x for x in segs if re.fullmatch(r'(21[89]|22[0-4])', x) or re.match(r"(Q\s*repeated|Q’s repeated|Q's repeated|AI\b|Ai\b)", x, re.I)]
        segs = [x for x in segs if x not in tags]
        if tags: TAGS.setdefault((sec, pn), []).extend(tags)
        if not segs: continue
        line = ' | '.join(segs)
        line = re.sub(r'(\D)(22[0-4]|21[89])$', r'\1', line).strip()
        if re.fullmatch(r'-{5,}', line): active = None; cur = None; pending_opts = None; continue
        if line.upper() == 'EMQ': active = None; cur = None; pending_opts = None; continue
        m = QL.match(line)
        if m:
            cur = {'n': int(m.group(1)), 'sec': sec, 'page': pn, 'stem': m.group(2).strip(), 'opts': [], 'set': None}
            if pending_opts is not None:
                active = pending_opts; pending_opts = None
            if active is not None: cur['set'] = active['id']
            items.append(cur); continue
        parts = [p.strip() for p in line.split(' | ')]
        om = [OPT.match(p) for p in parts]
        if all(om):
            for mm in om:
                L, txt = mm.group(1), mm.group(2).strip()
                if cur is not None and cur['set'] is None and (cur['opts'] or L == 'A') and pending_opts is None:
                    cur['opts'].append([L, txt])
                else:
                    if pending_opts is None:
                        pending_opts = newset(); cur = None
                    pending_opts['opts'].append([L, txt])
            continue
        line = line.replace(' | ', ' ')
        # continuation line
        if pending_opts is not None and pending_opts['opts']:
            pending_opts['opts'][-1][1] += ' ' + line
        elif cur is not None:
            if cur['opts']: cur['opts'][-1][1] += ' ' + line
            else: cur['stem'] += ' ' + line
for it in items:
    it['key'] = keys.get(f"{it['sec']}|{it['n']}@{it['page']}") or keys.get(f"{it['sec']}|{it['n']}@{it['page']+1}") or keys.get(f"{it['sec']}|{it['n']}")
    it['note'] = None
    m = re.search(r'\(\s*note\s*:\s*([^)]*)\)?\s*$', it['stem'], re.I)
    if m: it['note'] = m.group(1).strip(); it['stem'] = it['stem'][:m.start()].strip()
for st in sets:
    st['opts'].sort(key=lambda x: x[0])
json.dump({'items': items, 'sets': sets, 'tags': {f'{a}|{b}': v for (a, b), v in TAGS.items()}}, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items', len(sets), 'sets')
for it in items:
    nopt = len(it['opts']) if not it['set'] else len(next(x for x in sets if x['id'] == it['set'])['opts'])
    if not it['key'] or nopt < 2 or (it['key'] and it['key'][0] not in 'ABCDEFGHIJKL'[:max(nopt,1)]):
        print('CHECK', it['sec'][:4], it['n'], 'p', it['page'], 'key', it['key'], 'nopt', nopt, it['set'], it['stem'][:60])
