"""Parse the hand-curated DSL bank files (bank/*.dsl) into normalized records.

DSL summary (one directive per line; untagged lines continue the previous field):
  @src b12|b3|b4|f1|f3       source PDF key           @rot Rotation name
  @blk 1-2|3|4          block scope              @lec Lecture/section heading (optional)
  Q <pg><sfx> [pg=a-b] [qn=..] [ed=..]           single-best-answer MCQ
  SET <pg><sfx> [pg=a-b] [t=title]               EMQ shared option list, followed by O: lines
  E <setkey>.<n> [pg=..] [qn=..] [ed=..]         EMQ stem belonging to SET <setkey>
  UQ <pg><sfx> ... / U <setkey>.<n> ...          unresolved MCQ / unresolved EMQ stem
Fields: S: stem | - option | * correct option | + added distractor | O: EMQ option
        A: EMQ answer letter | K: printed key | CH: change note | RC: reconstruction note
        W: concise | M: detailed | V: variation | F: reference | DUP: other locations
        FIG: file | alt | credit      R: unresolved reason
"""
import re, sys, json, glob, os

SRCFILES = {
    'b12': 'BLOCK_1_2_Test_Bank_with_222_exams.pdf',
    'b3': 'BLOCK_3_CONTENT.pdf',
    'b4': 'BLOCK_4_CONTENT.pdf',
    'f1': 'Block_1_2_Final_224_part1.pdf',
    'f2': 'Block_1_2_Final_224_part2.pdf',
    'f3': 'Block_1_2_Final_224_part3.pdf',
    'f4': 'Block_1_2_Final_224_part4.pdf',
    'g1': 'Block_3_4_Final_224_part1.pdf',
    'g2': 'Block_3_4_Final_224_part2.pdf',
    'g3': 'Block_3_4_Final_224_part3.pdf',
    'g4': 'Block_3_4_Final_224_part4.pdf',
}
L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
FIELD = re.compile(r'^(S|K|CH|RC|W|M|V|F|DUP|FIG|O|A|R|T):\s?(.*)$')

def parse_attrs(s):
    return dict(re.findall(r'(\w+)=("[^"]*"|\S+)', s))

def clean(v):
    return v.strip().strip('"')

def parse_file(path):
    ctx = {'src': None, 'rot': None, 'blk': None, 'lec': None}
    items, sets = [], {}
    cur, last = None, None
    def finish():
        nonlocal cur
        if cur: items.append(cur)
        cur = None
    for ln, raw in enumerate(open(path, encoding='utf-8'), 1):
        line = raw.rstrip('\n')
        if not line.strip() or line.lstrip().startswith('##'):
            continue
        if line.startswith('@'):
            k, _, v = line[1:].partition(' ')
            if k in ctx:
                if k != 'lec': finish()
                ctx[k] = v.strip()
            continue
        m = re.match(r'^(Q|UQ|SET|E|U)\s+(\S+)\s*(.*)$', line)
        if m and m.group(1) in ('E', 'U') and '.' not in m.group(2):
            raise ValueError(f'{path}:{ln}: {m.group(1)} item key needs <set>.<n>: {line!r}')
        if m and (m.group(1) in ('Q', 'UQ', 'SET') or '.' in m.group(2)):
            finish()
            kind, key, rest = m.groups()
            at = {k: clean(v) for k, v in parse_attrs(rest).items()}
            cur = dict(kind=kind, key=key, attrs=at, ctx=dict(ctx), file=os.path.basename(path), line=ln,
                       S='', opts=[], O=[], V=[], F=[], DUP=[], FIG=[], W='', M='', K='', CH='', RC='', A='', R='', T='')
            last = None
            continue
        if cur is None:
            raise SystemExit(f'{path}:{ln}: text outside item: {line[:60]}')
        s = line.strip()
        if s[:2] in ('- ', '* ', '+ ') and cur['kind'] in ('Q', 'UQ'):
            cur['opts'].append({'t': s[2:].strip(), 'ok': s[0] == '*', 'added': s[0] == '+'})
            last = ('opt',)
            continue
        fm = FIELD.match(s)
        if fm:
            f, v = fm.groups()
            if f in ('V', 'F', 'DUP', 'FIG', 'O'):
                cur[f].append(v.strip()); last = (f, len(cur[f]) - 1)
            else:
                cur[f] = (cur[f] + ' ' + v.strip()).strip() if cur[f] and f in ('CH', 'RC') else v.strip(); last = (f,)
            continue
        # continuation
        if last is None:
            raise SystemExit(f'{path}:{ln}: continuation without field: {s[:60]}')
        if last[0] == 'opt':
            cur['opts'][-1]['t'] += ' ' + s
        elif len(last) == 2:
            cur[last[0]][last[1]] += ' ' + s
        else:
            cur[last[0]] += ' ' + s
    finish()
    return items

def pages(item):
    pg = item['attrs'].get('pg')
    m = re.match(r'(\d+)', item['key'])
    p0 = int(m.group(1))
    if pg:
        a, _, b = pg.partition('-')
        return int(a), int(b or a)
    return p0, p0

def load_all(bankdir):
    out = []
    for p in sorted(glob.glob(os.path.join(bankdir, '*.dsl'))):
        out += parse_file(p)
    return out

if __name__ == '__main__':
    items = load_all(sys.argv[1] if len(sys.argv) > 1 else 'bank')
    print(len(items), 'items')
