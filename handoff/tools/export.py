"""Write the JSON banks, coverage report, corrections log and schema doc into out/package/."""
import json, os, csv, re
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, 'out/data/_build.json')))
S, U = d['scored'], d['unresolved']
OUT = os.path.join(ROOT, 'out/package'); os.makedirs(OUT, exist_ok=True)
VERIF = S[0]['audit']['verification']

def dump(name, recs, note):
    meta = {'title': 'Clinical Rotations Quiz question bank', 'file': name, 'generated': '2026-12-09',
            'count': len(recs), 'note': note, 'verification': VERIF}
    for r in recs:
        if 'audit' in r: r['audit'].pop('verification', None)
    json.dump({'meta': meta, 'questions': recs}, open(os.path.join(OUT, name), 'w'), ensure_ascii=False, indent=1)

import copy
S2 = copy.deepcopy(S)
for r in S2:
    if r['block'] == '1':
        r['block'] = '1-2'; r['block_label'] = 'Blocks 1 & 2'; r['source']['block1_heading'] = True
for u in U:
    if u['block'] == '1':
        u['block'] = '1-2'; u['block_label'] = 'Blocks 1 & 2'; u['source']['block1_heading'] = True
dump('rqc_all_questions.json', S2, 'All scored questions, Blocks 1-4.')
dump('rqc_block_1-2.json', [r for r in S2 if r['block_group'] == '1-2'], 'Blocks 1 & 2 (combined bank).')
dump('rqc_block_3.json', [r for r in S2 if r['block'] == '3'], 'Block 3.')
dump('rqc_block_4.json', [r for r in S2 if r['block'] == '4'], 'Block 4.')
json.dump({'meta': {'title': 'Unresolved items (excluded from scoring)', 'count': len(U), 'generated': '2026-12-09'},
           'questions': U}, open(os.path.join(OUT, 'rqc_unresolved_questions.json'), 'w'), ensure_ascii=False, indent=1)

# ---------- corrections log ----------
def is_clone(r): return '(DUP)' in r['source']['dsl'] or bool(r['audit'].get('duplicate_of'))
orig = [r for r in S if not is_clone(r)]
rows = []
for r in orig:
    a = r['audit']
    if a['key_changed'] or (a.get('change_note') and not a['key_supplied'] and re.search(r'chang|corrected|revised|replaced|wrong|not appropriate', a['change_note'] or '', re.I)):
        rows.append({'id': r['id'], 'block': r['block_label'], 'rotation': r['rotation'],
                     'source': f"{r['source']['file']} p.{r['source']['pdf_page_start']}" + (f" Q{r['source']['question_number']}" if r['source'].get('question_number') else ''),
                     'printed_key': a.get('printed_key') or '', 'revised_key': r['answer_id'],
                     'revised_answer': r['options'][r['answer_index']]['text'] if r.get('options') else '',
                     'key_changed': 'yes' if a['key_changed'] else 'content only',
                     'why': a.get('change_note') or '', 'reference': (r['teaching']['references'] or [''])[0]})
with open(os.path.join(OUT, 'corrections_log.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
kc = [x for x in rows if x['key_changed'] == 'yes']
md = ['# Corrections log', '', f'{len(kc)} printed answer keys were changed and {len(rows) - len(kc)} further items had their stem or options corrected in a way that changes what is being asked. Duplicated copies of an item inherit the same correction and are not listed again. The full table (with sources) is in `corrections_log.csv`.', '',
      '| ID | Rotation | Printed | Revised | Why | Reference |', '|---|---|---|---|---|---|']
for x in kc:
    md.append(f"| {x['id']} | {x['rotation']} | {x['printed_key']} | {x['revised_key']}. {x['revised_answer']} | {x['why'].replace('|', '/')} | {x['reference'].replace('|', '/')[:140]} |")
md += ['', '## Content corrections without a change of letter', '']
for x in rows:
    if x['key_changed'] != 'yes': md.append(f"- **{x['id']}** ({x['rotation']}): {x['why']}")
md += ['', '## Keys supplied where the source printed none', '',
       f"{sum(1 for r in orig if r['audit']['key_supplied'])} items had no printed answer; a key was supplied only where one option is clearly correct. Each shows a note under the answer in the quiz."]
open(os.path.join(OUT, 'corrections_log.md'), 'w').write('\n'.join(md) + '\n')

# ---------- coverage report ----------
def t(rs): c = Counter(r['type'] for r in rs); return c['MCQ'], c['EMQ']
lines = ['# Coverage report', '', 'Generated 2026-12-09 from the three source PDFs.', '',
         '## Totals', '', '| Bank | Scored | MCQ | EMQ | Unresolved (not scored) |', '|---|---|---|---|---|']
for lab, f, uf in [('Blocks 1 & 2', lambda r: r['block_group'] == '1-2', lambda u: u['block_group'] == '1-2'),
                   ('Block 3', lambda r: r['block'] == '3', lambda u: u['block'] == '3'),
                   ('Block 4', lambda r: r['block'] == '4', lambda u: u['block'] == '4'),
                   ('All', lambda r: True, lambda u: True)]:
    rs = [r for r in S if f(r)]; m, e = t(rs)
    lines.append(f'| {lab} | {len(rs)} | {m} | {e} | {sum(1 for u in U if uf(u))} |')
lines += ['', 'Repeated questions were kept as separate items, as requested. ' +
          f"{sum(1 for r in S if is_clone(r))} scored items are copies of a question that appears elsewhere in the sources (another exam year, another rotation section or the Block 1 pages); each copy keeps its own page and question number and links to the original in `audit.duplicate_of`. Unique scored questions: {len(orig)}.", '',
          '## By rotation', '', '| Block | Rotation | Scored | MCQ | EMQ | Copies of repeats | Unresolved |', '|---|---|---|---|---|---|---|']
by = defaultdict(list)
for r in S2: by[(r['block_label'], r['rotation'])].append(r)
ub = Counter((u['block_label'], u['rotation']) for u in U)
for k in sorted(by):
    rs = by[k]; m, e = t(rs)
    lines.append(f"| {k[0]} | {k[1]} | {len(rs)} | {m} | {e} | {sum(1 for r in rs if is_clone(r))} | {ub.get(k, 0)} |")
ent = [r for r in S if r['rotation'] == 'ENT']; oph = [r for r in S if r['rotation'] == 'Ophthalmology']
lines += ['', f"ENT: {len(ent)} scored ({len([r for r in ent if not is_clone(r)])} unique). Ophthalmology: {len(oph)} scored ({len([r for r in oph if not is_clone(r)])} unique).", '',
          '## Audit counts (unique questions)', '',
          f"- Printed keys changed: {sum(1 for r in orig if r['audit']['key_changed'])}",
          f"- Keys supplied where none was printed: {sum(1 for r in orig if r['audit']['key_supplied'])}",
          f"- Questions rebuilt from incomplete recalls (options added or stem completed): {sum(1 for r in orig if r['audit']['reconstructed'])}",
          f"- Questions with added distractors: {sum(1 for r in orig if r['audit']['added_distractors'])}",
          f"- Questions with a figure: {sum(1 for r in S if r.get('figure'))} (all from the Blocks 1-2 PDF)", '',
          '## Unresolved items', '', f"{len(U)} items (including their repeats) are in `rqc_unresolved_questions.json` with the reason for each. Typical reasons: options not recalled, two options equally correct, the correct answer missing from the option list, a missing image, or a stem too garbled to rebuild. They are listed in the site under \"Unscored items\" and never count toward scores.", '',
          '## Not imported or incomplete', '',
          '- Blocks 1-2 PDF pages 160-167: urology rotation-assessment short-answer questions (not MCQ/EMQ format).',
          '- Pages that contain only covers, dividers, topic indexes or study notes (for example Block 4 page 111, cleft notes).',
          '- Printed page labels: the PDFs carry no printed page numbers, so `printed_page_label` is null and every item cites its PDF page instead.',
          '- Blocks 1 and 2 are kept as one combined bank: the PDF does not say which block most questions belong to. Questions from the pages headed "Block 1 Questions" (pp. 129-143, 285-304) are included in it and marked `source.block1_heading: true`.',
          '- Images in the Block 3 and Block 4 PDFs are screenshots of question tables, not clinical images, so no figures were attached from those blocks. Two figures in the Blocks 1-2 anaesthesia section were re-cropped because the original crop showed the answer key.',
          '- Some EMQ themes in Block 3/4 were printed as collage screenshots of earlier copies; repeats were linked where the question number and stem could be read. A few heavily garbled copies were not separately itemised.', '',
          '## How answers and explanations were checked', '',
          'Every scored answer was compared with standard guidelines and textbooks (ESC, AHA/ASA, NICE, KDIGO, EAU, GOLD, GINA, ADA, IDSA, ATA, Endocrine Society, AAO, AAO-HNS, ACR BI-RADS and others; Harrison, Robbins, Bailey & Love, Kanski and others). References were cited from the editor\'s knowledge and were not individually re-opened online during this build, so URLs are not given. Treat the references as pointers to verify against the current edition.']
open(os.path.join(OUT, 'coverage_report.md'), 'w').write('\n'.join(lines) + '\n')
print('rows', len(rows), 'kc', len(kc))
