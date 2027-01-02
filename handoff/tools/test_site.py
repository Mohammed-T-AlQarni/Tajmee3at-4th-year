import re
import os
"""Browser tests for the static site (Playwright + Chrome). Run: python3 tools/test_site.py"""
import json, os, subprocess, sys, time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'out/site')
SHOTS = os.path.join(ROOT, 'out/test_shots'); os.makedirs(SHOTS, exist_ok=True)
PORT = 8765
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
BASE = f'http://localhost:{PORT}/index.html'
data = open(os.path.join(SITE, 'data/questions.js')).read()
D = json.loads(data[data.index('=') + 1:].rstrip().rstrip(';'))
hdata = open(os.path.join(SITE, 'data/health_questions.js')).read()
HD = json.loads(hdata[hdata.index('=') + 1:].rstrip().rstrip(';'))
NPAST = len(D['q']); D['q'] += HD['q']; D['u'] += HD['u']
_pr = os.path.join(SITE, 'data/pathrad_questions.js')
if os.path.exists(_pr):
    _t = open(_pr).read(); PRD = json.loads(_t[_t.index('=') + 1:].rstrip().rstrip(';'))
    D['q'] += PRD['q']; D['u'] += PRD['u']
results = []
def ok(name, cond, extra=''):
    results.append((name, bool(cond), extra)); print(('PASS' if cond else 'FAIL'), name, extra)

LET = 'ABCDEFGHIJ'
BYR = {q['i']: q['r'] for q in D['q']}
NORTHO = sum(1 for q in D['q'] if q['r'] == 'Orthopaedic Surgery')
NUNIQ = sum(1 for q in D['q'] if not (q.get('au') or {}).get('dup'))
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w, h in [(320, 640), (390, 844), (1280, 900)]:
            ctx = br.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page()
            errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            pg.goto(BASE); pg.wait_for_selector('.rc')
            ok(f'{w}px home renders rotation cards', pg.locator('.rc').count() >= 25, str(pg.locator('.rc').count()))
            ov = pg.evaluate('document.documentElement.scrollWidth - window.innerWidth')
            ok(f'{w}px home has no horizontal overflow', ov <= 0, str(ov))
            pg.screenshot(path=f'{SHOTS}/home_{w}.png', full_page=False)
            pg.goto(BASE + '#r-cardiology'); pg.wait_for_selector('.opt')
            ov = pg.evaluate('document.documentElement.scrollWidth - window.innerWidth')
            ok(f'{w}px quiz has no horizontal overflow', ov <= 0, str(ov))
            pg.locator('.opt').first.click()
            ok(f'{w}px selecting does not grade', pg.locator('.fb').count() == 0)
            pg.click('#check'); pg.wait_for_selector('.fb')
            ok(f'{w}px check shows text feedback', pg.locator('.fb h3').inner_text().strip() in ('✓ Correct', '✗ Incorrect'))
            pg.screenshot(path=f'{SHOTS}/quiz_{w}.png', full_page=True)
            errs = [e for e in errs if 'ERR_TUNNEL' not in e and 'fonts.g' not in e]  # sandbox has no internet for Google Fonts
            ok(f'{w}px no console errors', not errs, '; '.join(errs)[:200])
            ctx.close()

        # ---- persistence, keyboard, EMQ, figure, mistake flow (desktop) ----
        ctx = br.new_context(viewport={'width': 1280, 'height': 900}); pg = ctx.new_page()
        pg.goto(BASE + '#r-nephrology'); pg.wait_for_selector('.opt')
        pg.keyboard.press('1'); pg.keyboard.press('Enter'); pg.wait_for_selector('.fb')
        ok('keyboard 1 + Enter grades', True)
        # with a thorough explanation the three old sections move into the "More explanation" box; without one they stay open below the answer
        pg.wait_for_timeout(1500)
        if pg.evaluate("!!(window.RQC_X||{})[Q0]".replace('Q0', "Object.keys(JSON.parse(localStorage.getItem('clinical-rotations-block-1-2-v1')).answers)[0]")):
            pg.click('#more'); ok('opened explanation is a neutral box', '120, 122, 134' in pg.evaluate('getComputedStyle(document.getElementById("morebox")).backgroundImage')); box = pg.inner_text('#morebox').lower(); pg.click('#more')
            ok('old sections moved into More explanation', pg.locator('.fb details[open]').count() == 0 and 'if the case changes' in box and 'references:' in box and 'keep in mind' in box, box[:120])
        else: ok('explanation sections open by default', pg.locator('.fb details[open]').count() == 3)
        first_id = pg.evaluate('JSON.parse(localStorage.getItem("clinical-rotations-block-1-2-v1")).answers')
        ok('answer saved under the existing storage key', len(first_id) == 1)
        pg.reload(); pg.wait_for_selector('.opt')
        ok('answered question shows feedback after reload', pg.locator('.fb').count() == 1)
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
        ok('arrow key moves to next question', 'Question 2 of' in pg.inner_text('main'))

        emq = next(q for q in D['q'] if q['t'] == 'EMQ' and q['r'] == 'Neurology')
        pg.goto(BASE + '#r-neurology'); pg.wait_for_selector('.opt')
        pg.select_option('#ftype', 'EMQ'); pg.wait_for_selector('.set')
        ok('EMQ shows its option list heading and full list', pg.locator('.set').count() == 1 and pg.locator('.opt').count() >= 3)

        figq = [q for q in D['q'] if q.get('fig')][0]
        rot = figq['r']; lst = [q for q in D['q'] if q['r'] == rot]
        import re
        slug = re.sub(r'[^a-z0-9]+', '-', rot.lower().replace('&', 'and')).strip('-')
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#r-' + slug); pg.reload(); pg.wait_for_selector('.opt')
        rk = pg.evaluate('window.RQC_RANK'); idx = sorted(rk[q['i']] for q in lst).index(rk[figq['i']]) + 1
        pg.fill('#jmp', str(idx)); pg.click('#go'); pg.wait_for_selector('.fig img')
        nat = pg.evaluate('document.querySelector(".fig img").complete && document.querySelector(".fig img").naturalWidth')
        ok('figure loads with alt text', nat and pg.get_attribute('.fig img', 'alt'), str(nat))

        # mistake flow
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#r-dermatology'); pg.reload(); pg.wait_for_selector('.opt')
        rk = pg.evaluate('window.RQC_RANK'); q1 = min((q for q in D['q'] if q['r'] == 'Dermatology'), key=lambda q: rk[q['i']])
        wrong = 0 if q1['a'] != 0 else 1
        pg.locator('.opt').nth(wrong).click(); pg.click('#check'); pg.wait_for_selector('.fb.no')
        ok('wrong answer counted as mistake', 'Review mistakes (1)' in pg.inner_text('#blocks'))
        pg.goto(BASE + '#review'); pg.wait_for_selector('.opt')
        ok('review shows a fresh attempt (no previous selection or feedback)',
           pg.locator('.fb').count() == 0 and pg.locator('.opt[aria-checked=true]').count() == 0)
        pg.locator('.opt').nth(pg.evaluate('(cur().a+1)%cur().o.length')).click(); pg.click('#check'); pg.wait_for_selector('.fb.no')
        pg.reload(); pg.wait_for_selector('.opt')
        ok('wrong retry stays in the queue after reload', 'Review mistakes (1)' in pg.inner_text('#blocks') and pg.locator('.fb').count() == 0)
        pg.locator('.opt').nth(pg.evaluate('cur().a')).click(); pg.click('#check'); pg.wait_for_selector('.fb:not(.no)')
        ok('review shows Understood / Not yet buttons', pg.locator('#understood').count() == 1 and pg.locator('#notyet').count() == 1)
        ok('correct answer stays until you choose', 'Review mistakes (1)' in pg.inner_text('#blocks'))
        pg.click('#understood'); pg.wait_for_timeout(300)
        ok('Understood removes it from the queue', 'Review mistakes (0)' in pg.inner_text('#blocks') and 'No mistakes to review' in pg.inner_text('main'))
        pg.reload(); pg.wait_for_timeout(300)
        ok('empty queue handled after reload', 'No mistakes to review' in pg.inner_text('main'))
        st = pg.evaluate('JSON.parse(localStorage.getItem("clinical-rotations-block-1-2-v1"))')
        ok('progress kept after correct retry', st['answers'][q1['i']]['ok'] is True and st['answers'][q1['i']]['n'] == 3)
        pg.goto(BASE + '#home'); pg.wait_for_selector('.rc')
        ok('home progress reflects answered question', 'Dermatology' in pg.inner_text('main'))

        # revised key: PDF's printed option shown in yellow after checking, even when answered correctly
        kq = next(q for q in D['q'] if q['r'] == 'Orthopaedic Surgery' and (q.get('au') or {}).get('px'))
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#r-orthopaedic-surgery'); pg.reload(); pg.wait_for_selector('.opt')
        rk = pg.evaluate('window.RQC_RANK'); kidx = sorted(rk[q['i']] for q in D['q'] if q['r'] == 'Orthopaedic Surgery').index(rk[kq['i']]) + 1
        pg.fill('#jmp', str(kidx)); pg.click('#go'); pg.wait_for_timeout(200)
        pg.locator('.opt').nth(kq['a']).click(); pg.click('#check'); pg.wait_for_selector('.fb')
        ok('revised key: PDF option yellow after a correct answer', pg.locator('.opt.pdf').count() == len(kq['au']['px']) and 'PDF answer' in pg.inner_text('.opt.pdf'))
        pg.screenshot(path='/tmp/pdf_390.png', full_page=False)
        # repeats shown by default, scattered away from their originals; home toggle removes/restores them
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#r-orthopaedic-surgery'); pg.reload(); pg.wait_for_selector('.opt')
        s1 = pg.inner_text('#stem'); pg.click('#next'); pg.wait_for_timeout(150); s2 = pg.inner_text('#stem')
        ok('repeats included by default, not back to back', s1 != s2 and f'of {NORTHO}' in pg.inner_text('main'))
        rank = pg.evaluate('window.RQC_RANK')
        gaps = []
        for q in D['q']:
            dup = (q.get('au') or {}).get('dup')
            if dup and dup in rank and q['i'] in rank and BYR.get(dup) == q['r']:
                gaps.append(abs(rank[q['i']] - rank[dup]))
        ok('no repeat sits next to its original (min gap > 1)', min(gaps) > 1, f'min gap {min(gaps)}, median {sorted(gaps)[len(gaps)//2]}')
        pg.click('[data-block="3"]'); pg.wait_for_selector('.rc')
        ok('block button inside a quiz returns to the main page', pg.evaluate('location.hash') == '#home' and pg.locator('.rc').count() >= 5)
        pg.click('[data-block="all"]'); pg.wait_for_selector('.rc')
        pg.goto(BASE + '#r-orthopaedic-surgery'); pg.wait_for_selector('.opt')
        pg.click('#dupbtn'); pg.wait_for_selector('.rc')
        ok('Delete duplicates inside a quiz returns to the main page', pg.evaluate('location.hash') == '#home')
        pg.click('#dupbtn'); pg.wait_for_timeout(200)
        pg.goto(BASE + '#home'); pg.wait_for_selector('#dupbtn')
        pg.click('#dupbtn'); pg.wait_for_timeout(200)
        ok('Delete duplicates hides repeats', str(NUNIQ) in pg.inner_text('#stats'))
        pg.click('#dupbtn'); pg.wait_for_timeout(200)
        ok('pressing again brings them back', str(len(D['q'])) in pg.inner_text('#stats'))
        # Q key cycles options; Enter checks
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#r-orthopaedic-surgery'); pg.reload(); pg.wait_for_selector('.opt')
        pg.locator('body').click(position={'x':5,'y':5})
        pg.keyboard.press('q'); a1 = pg.get_attribute('.opt[data-i="0"]', 'aria-checked')
        pg.keyboard.press('q'); pg.keyboard.press('q'); a3 = pg.get_attribute('.opt[data-i="2"]', 'aria-checked')
        nopt = pg.locator('.opt').count()
        for _ in range(nopt - 2): pg.keyboard.press('q')
        wrap = pg.get_attribute('.opt[data-i="0"]', 'aria-checked')
        ok('Q key moves A -> B -> C and wraps to A', a1 == 'true' and a3 == 'true' and wrap == 'true')
        pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
        ok('Enter after Q checks the answer', pg.locator('.fb').count() == 1)
        st1 = pg.inner_text('#stem'); pg.keyboard.press('Enter'); pg.wait_for_timeout(150)
        ok('second Enter moves to the next question', pg.inner_text('#stem') != st1 and pg.locator('.fb').count() == 0)
        # mark rotation as done
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#home'); pg.reload(); pg.wait_for_selector('.rc')
        pg.goto(BASE + '#r-dermatology'); pg.wait_for_selector('.opt')
        pg.goto(BASE + '#r-cardiology'); pg.wait_for_selector('.opt')
        cq = pg.evaluate('RQC_DATA.q.find(q=>q.i===RQC_DATA.q.filter(x=>x.r==="Cardiology").sort((a,b)=>RQC_RANK[a.i]-RQC_RANK[b.i])[0].i)')
        pg.locator('.opt').nth(cq['a']).click(); pg.click('#check'); pg.wait_for_selector('.fb')
        pg.goto(BASE + '#r-dermatology'); pg.wait_for_selector('.opt')
        dq = pg.evaluate('RQC_DATA.q.filter(x=>x.r==="Dermatology").sort((a,b)=>RQC_RANK[a.i]-RQC_RANK[b.i])[0]')
        pg.locator('.opt').nth((dq['a'] + 1) % len(dq['o'])).click(); pg.click('#check'); pg.wait_for_selector('.fb')
        pg.goto(BASE + '#home'); pg.wait_for_selector('.rc')
        ok('stats before done: 50% correct', '50%' in pg.inner_text('#stats'))
        card = pg.locator('.rcw', has=pg.locator('h3', has_text='Dermatology')).first
        card.locator('.donebtn').click(); pg.wait_for_selector('#modal')
        ok('mark as done shows a confirmation explaining it', 'not raise or lower' in pg.inner_text('#modal'))
        pg.click('#mcancel'); ok('cancel leaves rotation unchanged', pg.locator('.rcw.done').count() == 0)
        card.locator('.donebtn').click(); pg.click('#mok'); pg.wait_for_timeout(200)
        card = pg.locator('.rcw', has=pg.locator('h3', has_text='Dermatology')).first
        nd = sum(1 for q in D['q'] if q['r'] == 'Dermatology')
        ok('done rotation shows full and excluded from %', f'{nd} / {nd} done' in card.inner_text() and '100%' in pg.inner_text('#stats'))
        ok('done questions count as answered', str(nd + 1) in pg.inner_text('#stats'))
        pg.reload(); pg.wait_for_selector('.rc')
        ok('done state is saved', pg.locator('.rcw.done').count() == 1)
        pg.locator('.rcw.done .donebtn').click(); pg.wait_for_timeout(200)
        ok('Undo done restores the rotation', pg.locator('.rcw.done').count() == 0 and '50%' in pg.inner_text('#stats'))
        pg.goto(BASE + '#home'); pg.wait_for_selector('.rc')
        # block filter
        pg.click('[data-block="4"]'); pg.wait_for_timeout(200)
        txt = pg.inner_text('main')
        ok('block 4 filter shows only block 4 rotations', 'Hematology' in txt and 'Cardiology' not in txt)
        ok('no Block 1 filter button', pg.locator('[data-block="1"]').count() == 0)
        pg.click('[data-block="1-2"]'); pg.wait_for_timeout(200)
        ok('Blocks 1 & 2 filter', 'Cardiology' in pg.inner_text('main') and 'Hematology' not in pg.inner_text('main'))
        pg.goto(BASE + '#unscored'); pg.wait_for_selector('.ulist')
        ok('unscored list renders', pg.locator('.ulist .card').count() > 0)

        # Not yet: comes back after ~10% of the remaining questions, even when correct
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#home'); pg.reload(); pg.wait_for_selector('.rc')
        ids = sorted([q for q in D['q'] if q['r'] == 'Cardiology'], key=lambda q: rk[q['i']])[:31]
        pg.evaluate('ids=>{const S=JSON.parse(localStorage.getItem("clinical-rotations-block-1-2-v1")||"{}");S.schema="rcq2";S.answers=S.answers||{};S.mistakes={};ids.forEach(i=>{S.mistakes[i]=1;S.answers[i]={sel:"A",ok:false,n:1,t:1};});localStorage.setItem("clinical-rotations-block-1-2-v1",JSON.stringify(S));}', [q['i'] for q in ids])
        pg.goto(BASE + '#review'); pg.reload(); pg.wait_for_selector('.opt')
        first_stem = pg.inner_text('#stem')
        cq = next(q for q in ids if q['s'] == first_stem)
        pg.locator('.opt').nth(pg.evaluate('cur().a')).click(); pg.keyboard.press('Enter'); pg.wait_for_selector('#notyet')
        pg.click('#notyet'); pg.wait_for_timeout(300)
        ok('Not yet keeps it in mistakes even when correct', 'Review mistakes (31)' in pg.inner_text('#blocks'))
        seen = None
        for k in range(1, 8):
            if pg.inner_text('#stem') == first_stem: seen = k; break
            pg.locator('.opt').first.click(); pg.keyboard.press('Enter'); pg.wait_for_selector('#notyet'); pg.keyboard.press('2'); pg.wait_for_timeout(150)
        ok('Not yet question returns after ~10% of the rest (3 of 30)', seen == 4, str(seen))
        ok('keyboard 2 = Understood removed the others', 'Review mistakes (28)' in pg.inner_text('#blocks'), pg.inner_text('#blocks')[-40:])

        # keyboard focus visibility
        pg.goto(BASE + '#home'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab')
        outline = pg.evaluate('getComputedStyle(document.activeElement).outlineStyle')
        ok('visible focus outline on keyboard focus', outline != 'none', outline)

        # ---- Health tab (its own block, golden) ----
        nh = len(HD['q'])
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#home'); pg.reload(); pg.wait_for_selector('.rc')
        chips = pg.locator('#blocks [data-block]').all_inner_texts()
        ok('tabs in order, Health last', chips == ['All blocks', 'Blocks 1 & 2', 'Block 3', 'Block 4', 'Health'], str(chips))
        ok('Health tab is soft gold', pg.evaluate('getComputedStyle(document.querySelector("[data-block=health]")).color') == 'rgb(220, 184, 120)')
        ok('old big Health box is gone', pg.locator('#hbtn').count() == 0 and 'Click here for Health' not in pg.inner_text('body'))
        ok('Health also under All blocks', 'Medical Ethics' in pg.locator('.rc h3').all_inner_texts())
        pg.click('[data-block="3"]'); pg.wait_for_timeout(150)
        ok('Health not mixed into Block 3', 'Medical Ethics' not in pg.locator('.rc h3').all_inner_texts())
        pg.click('[data-block="health"]'); pg.wait_for_timeout(150)
        names = pg.locator('.rc h3').all_inner_texts()
        ok('Health tab shows only the two health rotations', sorted(names) == ['Medical Ethics', 'Occupational Medicine'] and pg.locator('.shb').count() == 0, str(names))
        mk = pg.evaluate('''async()=>{const t=await (await fetch('data/health_questions.js')).text();const q=JSON.parse(t.slice(t.indexOf('=')+1).trim().replace(/;$/,'')).q.filter(x=>x.mk);return [q.length,q.filter(x=>x.mk.l).length,q.every(x=>x.mk.a&&x.mk.w&&/page \\d+/.test(x.mk.r)&&(!x.mk.l||x.au.px[0]!==x.a))]}''')
        ok('reference-file notes (Malak): 8, of them 6 changed answers', mk == [8, 6, True], str(mk))
        ok('Health count in stats', str(nh) in pg.inner_text('#stats'))
        pg.goto(BASE + '#r-medical-ethics'); pg.wait_for_selector('.opt'); pg.locator('.opt').first.click(); pg.click('#check'); pg.wait_for_selector('.fb')
        ok('Health question gives the file answer note', 'answer is the one given in the past-paper file' in pg.inner_text('.fb'))
        pg.goto(BASE + '#home'); pg.click('[data-block="all"]'); pg.wait_for_selector('.rc')
        pg.goto(BASE + '#r-medical-ethics'); pg.wait_for_selector('.opt')
        ar = pg.evaluate('''(()=>{for(let k=0;k<200;k++){const s=document.getElementById('stem');if(/[\u0600-\u06ff]/.test(s.textContent))return getComputedStyle(s).direction;document.getElementById('next').click();}return 'none'})()''')
        ok('Arabic stems are shown right-to-left', ar == 'rtl', ar)

        # ---- new question is centred after scrolling down ----
        for w, h in [(390, 700), (1280, 900)]:
            c3 = br.new_context(viewport={'width': w, 'height': h}); p3 = c3.new_page()
            p3.goto(BASE + '#r-nephrology'); p3.wait_for_selector('.opt')
            for step in range(3):
                p3.evaluate('window.scrollTo(0, document.body.scrollHeight)'); p3.wait_for_timeout(100)
                p3.keyboard.press('1'); p3.keyboard.press('Enter'); p3.wait_for_selector('.fb')
                p3.evaluate('window.scrollTo(0, document.body.scrollHeight)'); p3.wait_for_timeout(100)
                p3.keyboard.press('Enter'); p3.wait_for_timeout(900)
                g = p3.evaluate('''(()=>{const bar=document.getElementById('modebar').getBoundingClientRect().bottom;
                  const st=document.getElementById('stem').getBoundingClientRect();const o=[...document.querySelectorAll('.opt')];
                  const last=o[o.length-1].getBoundingClientRect();return {bar,st:st.top,last:last.bottom,vh:innerHeight,
                  fits:(last.bottom-document.getElementById('qcard').getBoundingClientRect().top)<(innerHeight-bar)}})()''')
                ok(f'{w}px question {step+2}: stem and options on screen after Enter', g['st'] >= g['bar'] - 1 and (g['last'] <= g['vh'] + 1 or not g['fits']), str(g))
            p3.keyboard.press('ArrowRight'); p3.wait_for_timeout(900)
            g = p3.evaluate("document.getElementById('stem').getBoundingClientRect().top >= document.getElementById('modebar').getBoundingClientRect().bottom - 1")
            ok(f'{w}px arrow-key move also shows the question', g)
            p3.screenshot(path=f'{SHOTS}/centered_{w}.png')
            c3.close()

        # ---- AI tab: block -> rotation -> lecture ----
        LEC = json.loads((lambda x: x[x.index('=') + 1:].rstrip().rstrip(';'))(open(os.path.join(SITE, 'data/lecture_questions.js')).read()))
        pg.evaluate('localStorage.clear()'); pg.goto(BASE + '#home'); pg.reload(); pg.wait_for_selector('.rc')
        ok('AI data is not loaded on the past page', pg.evaluate('typeof window.RQC_LEC') == 'undefined')
        ok('AI tab in the old Health box place', pg.locator('#blocks > *').first.get_attribute('id') == 'aibtn')
        bg0 = pg.evaluate('getComputedStyle(document.body).backgroundColor')
        pg.click('#aibtn'); pg.wait_for_selector('body.ai .rc.big'); pg.wait_for_timeout(500)
        ok('AI home shows two block choices', pg.locator('.rc.big h3').all_inner_texts() == ['Blocks 1 & 2', 'Blocks 3 & 4'])
        ok('colours change in AI', pg.evaluate('getComputedStyle(document.body).backgroundColor') != bg0)
        ok('AI count', str(len(LEC['q'])) in pg.inner_text('#stats'))
        for b in ('12', '34'):
            pg.goto(BASE + '#ai-b-' + b); pg.wait_for_selector('.qtop')
            want = sorted({x['r'] for x in LEC['l'] if x['b'] == b})
            ok(f'block {b} lists its rotations', sorted(x.replace('NEW', '').strip() for x in pg.locator('.rc h3').all_inner_texts()) == want, f'{len(want)}')
        lx = next(x for x in LEC['l'] if x['n']); rs = re.sub(r'[^a-z0-9]+', '-', lx['r'].lower().replace('&', 'and')).strip('-')
        pg.goto(BASE + '#ai-r-' + rs); pg.wait_for_selector('.lec')
        ok('rotation lists its lectures', pg.locator('.lec').count() == sum(x['r'] == lx['r'] for x in LEC['l']))
        pg.click(f'a.lec[href="#ai-l-{lx["id"]}"]'); pg.wait_for_selector('.opt')
        lq = [q for q in LEC['q'] if q['lid'] == lx['id']]
        ok('lecture opens its own questions', f"of {lx['n']}" in pg.inner_text('main') and pg.inner_text('#stem') == lq[0]['s'])
        pg.keyboard.press(str(lq[0]['a'] + 1)); pg.keyboard.press('Enter'); pg.wait_for_selector('.fb')
        fb = pg.inner_text('.fb')
        ok('feedback: correct, key point, wrong options, slide', '✓ Correct' in fb and 'Remember:' in fb and 'Why the others are wrong' in fb and 'slide' in fb and pg.locator('.whyn li').count() == 3)
        pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
        ok('Enter goes to the next lecture question', 'Question 2 of' in pg.inner_text('main'))
        pg.locator('.opt').nth((lq[1]['a'] + 1) % 4).click(); pg.click('#check'); pg.wait_for_selector('.fb.no')
        pg.reload(); pg.wait_for_selector('.opt')
        ok('lecture progress is saved', pg.locator('.fb.no').count() == 1 and '2 / ' in pg.inner_text('.filters') and 'Review mistakes (1)' in pg.inner_text('#blocks'))
        pg.goto(BASE + '#ai-review'); pg.wait_for_selector('.opt'); ok('AI review has the lecture mistake', pg.inner_text('#stem') == lq[1]['s'])
        pg.goto(BASE + '#home'); pg.wait_for_selector('.rc')
        ok('lecture answers stay out of past progress and review', pg.locator('.stat b').nth(1).inner_text() == '0' and 'Review mistakes (0)' in pg.inner_text('#blocks'))
        pg.goto(BASE + '#ai-r-' + rs); pg.wait_for_selector('.lec'); pg.screenshot(path=f'{SHOTS}/ai_rot.png')
        pg.click('a.go.past'); pg.wait_for_selector('body:not(.ai) .opt'); ok('link from lectures to past years', pg.evaluate('location.hash') == '#r-' + rs)
        bad = [q['i'] for q in LEC['q'] if len(q['o']) != 4 or not 0 <= q['a'] < 4 or not q['w'] or sum(1 for x in q['wo'] if x) != 3 or q['wo'][q['a']]]
        ok('every lecture question is complete', not bad, str(bad[:3]))
        pg.goto(BASE + '#home'); pg.wait_for_selector('.rc')
        ok('every past card has a start button', pg.locator('.rcw:not(.only) .go.past').count() == pg.locator('.rcw:not(.only)').count() and 'Start past years' in pg.locator('.go.past').first.inner_text())

        # ---- Shaikah MCQs ----
        SH = json.loads((lambda s: s[s.index('=') + 1:].rstrip().rstrip(';'))(open(os.path.join(SITE, 'data/shaikah_questions.js')).read()))['q']
        rots = sorted({q['pr'] for q in SH}); past = {q['r'] for q in D['q']}
        ab = pg.inner_text('#about'); ok('overview explains the five parts, in English, without an update message', all(x in ab for x in ('Past papers', 'Shaikah questions', 'AI questions', 'Review mistakes', 'Reset all')) and "What's new" not in pg.inner_text('body') and not re.search('[\u0600-\u06ff]', pg.inner_text('.hd')))
        ok('one violet box per rotation in her file', pg.locator('.shb').count() == len(rots), f"{pg.locator('.shb').count()} vs {len(rots)}")
        ok('box outline is violet', 'rgb(88, 54, 168)' in pg.evaluate('getComputedStyle(document.querySelector(".shb")).backgroundImage'))
        ok('no flat filled boxes on the home page', pg.evaluate('[...document.querySelectorAll(".rcw,.shb,.go,.btn,.chip,.wn,.aibtn,.lockbtn,.rst,.rstall")].every(e=>getComputedStyle(e).backgroundImage.includes("gradient"))'))
        ok('box wording', all('Start Shaikah MCQs' in x for x in pg.locator('.shb').all_inner_texts()))
        for r in rots:
            c = pg.locator('.rcw', has=pg.locator('h3', has_text=re.compile('^' + re.escape(r) + r'(\s*NEW)?$')))
            if c.count() != 1 or c.locator('.shb').count() != 1: ok('box sits under ' + r, False, str(c.count()))
        ok('Internal Medicine is a Shaikah-only card', 'Internal Medicine' in pg.locator('.rcw.only h3').all_inner_texts() and pg.locator('.rcw.only').count() == 1)
        ok('past count excludes Shaikah', str(len(D['q'])) in pg.inner_text('#stats') and f'0 / {len(SH)}' in pg.inner_text('#stats'))
        before = pg.locator('.stat b').nth(1).inner_text()
        pg.evaluate("S0=JSON.parse(localStorage.getItem('clinical-rotations-block-1-2-v1')||'{}')")
        pg.locator('.rcw', has=pg.locator('h3', has_text='Cardiac Surgery')).locator('.shb').click(); pg.wait_for_selector('.opt')
        n = sum(q['pr'] == 'Cardiac Surgery' for q in SH)
        ok('Shaikah quiz opens with its own questions', f'of {n}' in pg.inner_text('main') and not pg.is_visible('#modebar') and 'Shaikah MCQs' in pg.inner_text('.qtop') and pg.locator('.bdg.shq').count() == 1)
        ok('stem shown is the first point', pg.inner_text('#stem') == SH[0]['s'])
        pg.locator('.opt').nth((SH[0]['a'] + 1) % 4).click(); pg.click('#check'); pg.wait_for_selector('.fb.no')
        ok('feedback quotes her point', "From Shaikah's file" in pg.inner_text('.fb'))
        pg.goto(BASE + '#home'); pg.wait_for_selector('.rc')
        ok('Shaikah answers stay out of past progress', pg.locator('.stat b').nth(1).inner_text() == before and f'1 / {len(SH)}' in pg.inner_text('#stats'))
        ok('Shaikah mistakes go to review', 'Review mistakes (1)' in pg.inner_text('#blocks'))
        pg.goto(BASE + '#review'); pg.wait_for_selector('.opt'); ok('review shows the Shaikah question', pg.inner_text('#stem') == SH[0]['s'])
        gq = next(q for q in SH if q.get('gn') and q['pr'] == 'Anaesthesia'); k = [q['i'] for q in SH if q['pr'] == 'Anaesthesia'].index(gq['i']) + 1
        pg.goto(BASE + '#r-shaikah-mcqs-anaesthesia'); pg.wait_for_selector('.opt'); pg.fill('#jmp', str(k)); pg.click('#go'); pg.wait_for_timeout(200)
        pg.locator('.opt').nth(gq['a']).click(); pg.click('#check'); pg.wait_for_selector('.fb')
        ok('her answer counts as correct and guideline note shows', '✓ Correct' in pg.inner_text('.fb') and 'Current guidelines:' in pg.inner_text('.fb .note'))
        pg.wait_for_timeout(900); pg.screenshot(path=f'{SHOTS}/sh_quiz.png', full_page=True)
        pg.goto(BASE + '#r-anaesthesia'); pg.wait_for_selector('.opt'); ok('past rotation has no Shaikah questions', f"of {sum(q['r'] == 'Anaesthesia' for q in D['q'])}" in pg.inner_text('main'))
        # every Shaikah question renders and its key grades as correct
        bad = pg.evaluate("RQC_SH.q.filter(q=>q.o.length!==4||!(q.a>=0&&q.a<4)||!q.w||!q.pt||RQC_RANK[q.i]==null).length")
        ok('every Shaikah question is complete', bad == 0)
        pg.goto(BASE + '#home'); pg.wait_for_selector('.rc'); pg.screenshot(path=f'{SHOTS}/v2_home_1280.png', full_page=False)
        pg.screenshot(path=f'{SHOTS}/v2_home_full.png', full_page=True)
        for w in (320, 390):
            c2 = br.new_context(viewport={'width': w, 'height': 844}); p2 = c2.new_page()
            for name, h in (('home', '#home'), ('ai', '#ai'), ('airot', '#ai-r-' + rs), ('lecq', '#ai-l-' + lx['id']), ('shquiz', '#r-shaikah-mcqs-hematology')):
                p2.goto(BASE + h); p2.wait_for_timeout(500)
                if name in ('shquiz', 'lecq'): p2.locator('.opt').first.click(); p2.click('#check'); p2.wait_for_timeout(700)
                ok(f'{w}px {name} has no horizontal overflow', p2.evaluate('document.documentElement.scrollWidth - window.innerWidth') <= 0)
                p2.screenshot(path=f'{SHOTS}/v2_{name}_{w}.png')
                if name == 'home': p2.evaluate("document.querySelector('.shb').scrollIntoView({block:'center'})"); p2.wait_for_timeout(200); p2.screenshot(path=f'{SHOTS}/v2_cards_{w}.png')
            c2.close()
        # slide pictures in the AI questions
        PQ = [q for q in LEC['q'] if q.get('fig')]
        ok('AI picture questions exist', len(PQ) > 200, len(PQ))
        miss = [f['src'] for q in LEC['q'] for f in (q.get('fig') or []) + (q.get('fa') or []) if not os.path.exists(os.path.join(ROOT, 'out/site', f['src']))]
        ok('every AI picture file is there', not miss, miss[:3])
        ok('picture text does not tell the answer', all(f['alt'] == 'Picture for this question' for q in PQ for f in q['fig']))
        lid = PQ[0]['lid']; k = [q['i'] for q in LEC['q'] if q['lid'] == lid].index(PQ[0]['i'])
        def pic_ok(page): return page.wait_for_function("[...document.querySelectorAll('.figs img')].length&&[...document.querySelectorAll('.figs img')].every(i=>i.complete&&i.naturalWidth>50)", timeout=15000)
        c3 = br.new_context(viewport={'width': 834, 'height': 1100}); p3 = c3.new_page()
        p3.goto(BASE + '#ai-l-' + lid); p3.wait_for_selector('.opt')
        for _ in range(k): p3.keyboard.press('ArrowRight'); p3.wait_for_timeout(60)
        pic_ok(p3); ok('AI picture loads', True)
        p3.locator('.zoom').first.click(); ok('picture enlarges', p3.locator('dialog.lb').count() == 1)
        p3.keyboard.press('2'); p3.keyboard.press('Escape'); p3.wait_for_timeout(150)
        ok('closing the picture returns to the question', p3.locator('dialog.lb').count() == 0 and p3.locator('.opt[aria-checked=true]').count() == 0)
        c3.close()
        # the claude.ai copy has no single picture files: the bundle of the rotation must be used
        c4 = br.new_context(viewport={'width': 834, 'height': 1100}); p4 = c4.new_page()
        p4.route('**/assets/lec/**', lambda r: r.fulfill(status=404, body=''))
        p4.route('**/data/pics-*.js', lambda r: r.fulfill(path=os.path.join(ROOT, 'out/packs', r.request.url.split('/')[-1].split('?')[0]), content_type='text/javascript'))
        seen = {}
        for q in PQ: seen.setdefault(q['r'], q)
        for r_, q in seen.items():
            k = [x['i'] for x in LEC['q'] if x['lid'] == q['lid']].index(q['i'])
            p4.goto(BASE + '#ai-l-' + q['lid']); p4.wait_for_selector('.opt'); p4.fill('#jmp', str(k + 1)); p4.press('#jmp', 'Enter')
            try: pic_ok(p4); good = True
            except Exception: good = False
            ok('bundled picture shows: ' + r_, good)
        c4.close()
        # normal values and "More explanation"
        import re as _re
        c5 = br.new_context(viewport={'width': 834, 'height': 1100}); p5 = c5.new_page(); e5 = []; p5.on('pageerror', lambda e: e5.append(str(e)))
        for h_ in ('#ai-l-colorectal-and-hepatobiliary-surgery-01', '#r-nephrology', '#r-shaikah-mcqs-nephrology'):
            p5.goto(BASE + h_); p5.wait_for_selector('.opt'); p5.wait_for_timeout(500); p5.fill('#jmp', '1'); p5.press('#jmp', 'Enter'); p5.wait_for_timeout(150)
            ok('no explanation before answering ' + h_, p5.locator('#more').count() == 0 and p5.locator('.nv').count() == 0)
            p5.keyboard.press('1'); p5.keyboard.press('Enter'); p5.wait_for_timeout(300)
            if p5.locator('#more').count():
                ok('closed at first ' + h_, not p5.locator('#morebox').is_visible()); p5.locator('#more').click()
                ok('arrow opens it ' + h_, p5.locator('#morebox').is_visible() and len(p5.inner_text('#morebox')) > 300); p5.locator('#more').click(); ok('arrow closes it ' + h_, not p5.locator('#morebox').is_visible())
        ok('no script errors with explanations', not e5, e5[:2]); c5.close()
        # reset buttons: rotation, Shaikah box, AI rotation, AI lecture
        c6 = br.new_context(viewport={'width': 834, 'height': 1100}); p6 = c6.new_page(); e6 = []; p6.on('pageerror', lambda e: e6.append(str(e)))
        def cnt(): return p6.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('clinical-rotations-block-1-2-v1')||'{}');return [Object.keys(s.answers||{}).length,Object.keys(s.mistakes||{}).length,Object.keys(s.done||{}).length]})()")
        def solve(h_, n):
            p6.goto(BASE + h_); p6.wait_for_selector('.opt'); p6.wait_for_timeout(150)
            for _ in range(n): p6.keyboard.press('1'); p6.keyboard.press('Enter'); p6.wait_for_timeout(60); p6.keyboard.press('ArrowRight'); p6.wait_for_timeout(60)
        lids = [x['id'] for x in LEC['l'] if x['r'] == 'Nephrology' and any(q['lid'] == x['id'] for q in LEC['q'])][:2]
        solve('#r-nephrology', 4); solve('#r-cardiology', 3); solve('#r-shaikah-mcqs-nephrology', 3); solve('#ai-l-' + lids[0], 3); solve('#ai-l-' + lids[1], 2)
        ok('15 answers saved before the resets', cnt()[0] == 15, cnt())
        p6.goto(BASE + '#home'); p6.wait_for_selector('.rst'); nr = p6.locator('.rcw').count()
        ok('a reset button on every rotation and Shaikah box', p6.locator('[data-reset^="p:"]').count() + p6.locator('.rcw.only').count() == nr and p6.locator('[data-reset^="s:"]').count() == p6.locator('.shb').count())
        ok('nothing to reset = button off', p6.locator('[data-reset="p:urology"]').is_disabled())
        b6 = p6.locator('[data-reset="p:nephrology"]'); b6.click(); ok('reset asks first', p6.locator('#modal').count() == 1 and '4 answered questions' in p6.inner_text('#modal') and cnt()[0] == 15)
        p6.screenshot(path=f'{SHOTS}/reset_ask.png'); p6.keyboard.press('Enter'); p6.wait_for_timeout(100); ok('Enter means Cancel, nothing is lost', p6.locator('#modal').count() == 0 and cnt()[0] == 15)
        b6.click(); p6.click('#mok'); p6.wait_for_timeout(200); ok('rotation reset only its own answers', cnt()[0] == 11, cnt())
        ok('card shows 0 and total count dropped', '0 / ' in p6.inner_text('.rcw:has([data-reset="p:nephrology"]) .rc') and p6.locator('.stat b').nth(1).inner_text() == '3', p6.locator('.stat b').nth(1).inner_text())
        p6.click('[data-reset="s:nephrology"]'); p6.click('#mok'); p6.wait_for_timeout(200); ok('Shaikah reset', cnt()[0] == 8, cnt())
        p6.goto(BASE + '#ai-r-nephrology'); p6.wait_for_selector('.lec'); p6.click(f'[data-reset="l:{lids[0]}"]'); p6.click('#mok'); p6.wait_for_timeout(200); ok('AI lecture reset', cnt()[0] == 5 and p6.url.endswith('#ai-r-nephrology'), cnt())
        p6.goto(BASE + '#ai-b-12'); p6.wait_for_timeout(200)
        if p6.locator('[data-reset="a:nephrology"]').count() == 0: p6.goto(BASE + '#ai-b-34'); p6.wait_for_timeout(200)
        p6.click('[data-reset="a:nephrology"]'); p6.click('#mok'); p6.wait_for_timeout(200); ok('AI rotation reset', cnt()[0] == 3, cnt())
        p6.goto(BASE + '#r-cardiology'); p6.wait_for_selector('.opt'); p6.click('.qtop .rst'); p6.click('#mok'); p6.wait_for_timeout(300)
        ok('reset inside a rotation starts it again at question 1', cnt()[:2] == [0, 0] and p6.input_value('#jmp') == '1' and p6.locator('.fb').count() == 0, cnt())
        p6.keyboard.press('1'); p6.keyboard.press('Enter'); p6.wait_for_timeout(200); ok('button wakes up after the first answer', p6.locator('.qtop .rst').is_enabled())
        p6.reload(); p6.wait_for_selector('.opt'); ok('reset stays after reload', cnt()[0] == 1, cnt())
        p6.goto(BASE + '#home'); p6.wait_for_selector('.donebtn'); p6.locator('.rcw:has([data-reset="p:urology"]) .donebtn').click(); p6.click('#mok'); p6.wait_for_timeout(150); p6.click('[data-reset="p:urology"]'); p6.click('#mok'); p6.wait_for_timeout(150); ok('reset removes the done mark', cnt()[2] == 0, cnt())
        ok('no script errors with reset', not e6, e6[:2]); c6.close()
        # "Add to Review mistakes" (button and R)
        c7 = br.new_context(viewport={'width': 834, 'height': 1100}); p7 = c7.new_page(); e7 = []; p7.on('pageerror', lambda e: e7.append(str(e)))
        def st(): return p7.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('clinical-rotations-block-1-2-v1')||'{}'),a=Object.values(s.answers||{});return [a.length,a.filter(x=>x.ok).length,Object.keys(s.mistakes||{}).length]})()")
        def right(): p7.locator('.opt').nth(p7.evaluate('cur().a')).click(); p7.keyboard.press('Enter'); p7.wait_for_timeout(150)
        for n_, h_ in enumerate(('#r-nephrology', '#r-shaikah-mcqs-nephrology', '#ai-l-' + lids[0])):
            p7.goto(BASE + h_); p7.wait_for_selector('.opt'); p7.wait_for_timeout(300)
            p7.keyboard.press('r'); ok('R does nothing before answering ' + h_, st()[2] == n_ and p7.locator('#again').count() == 0)
            right(); ok('right answer, button is there ' + h_, st() == [n_ + 1, 1, n_] and p7.locator('#again').count() == 1, st())
            p7.keyboard.press('r'); ok('R adds it as wrong ' + h_, st() == [n_ + 1, 0, n_ + 1] and p7.get_attribute('#again', 'aria-pressed') == 'true' and ('(%d)' % (1 if n_ == 2 else n_ + 1)) in p7.inner_text('#revbtn'), (st(), p7.inner_text('#revbtn')))
            p7.keyboard.press('r'); ok('R again undoes it ' + h_, st() == [n_ + 1, 1, n_], st())
            p7.click('#again'); ok('the button does the same ' + h_, st() == [n_ + 1, 0, n_ + 1], st())
        p7.evaluate("document.dispatchEvent(new KeyboardEvent('keydown',{key:'\u0642',code:'KeyR',bubbles:true}))"); ok('R works with an Arabic keyboard', st()[2] == 2); p7.keyboard.press('r')
        p7.goto(BASE + '#review'); p7.wait_for_selector('.opt'); ok('the added questions are in Review mistakes', 'of 2' in p7.inner_text('#app'))
        right(); p7.keyboard.press('Enter'); p7.wait_for_timeout(200); ok('Understood takes it off and counts it right again', st()[1:] == [1, 2], st())
        ok('no script errors with R', not e7, e7[:2]); c7.close()
        # choices are shuffled whenever mistakes are reviewed
        c8 = br.new_context(viewport={'width': 834, 'height': 1100}); p8 = c8.new_page(); e8 = []; p8.on('pageerror', lambda e: e8.append(str(e)))
        p8.goto(BASE + '#ai-l-' + lids[0]); p8.wait_for_selector('.opt')
        p8.goto(BASE + '#r-nephrology'); p8.wait_for_selector('.opt'); p8.wait_for_timeout(300)
        reg = "window._by={};[...RQC_DATA.q,...RQC_PR.q,...RQC_SH.q,...RQC_HEALTH.q,...(window.RQC_LEC?RQC_LEC.q:[])].forEach(q=>_by[q.i]=q)"; p8.evaluate(reg)
        bad = p8.evaluate("""()=>{let bad=[],n=0,pos={},same=0;for(const q of Object.values(window._by)){for(let k=0;k<3;k++){const c=shuffled(q);if(!c.p)continue;n++;
          if(c.o[c.a]!==q.o[q.a]||c.p[c.a]!==q.a||c.o.length!==q.o.length||[...c.o].sort().join('|')!==[...q.o].sort().join('|')||(q.wo&&c.wo[c.a]!==q.wo[q.a])||(q.au&&q.au.px&&c.au.px.some((x,i)=>c.o[x]!==q.o[q.au.px[i]])))bad.push(q.i);
          if(c.p.join()===q.o.map((_,i)=>i).join())same++;const l=q.o.findIndex(x=>/^all of the above/i.test(x));if(l>=0&&c.p.indexOf(l)<q.o.length-2)bad.push('last '+q.i);if(q.o.length===4)pos[c.a]=(pos[c.a]||0)+1;}}
          return {bad:bad.slice(0,5),n,same,pos}}""")
        ok('shuffle keeps the right answer for every question', not bad['bad'] and bad['n'] > 20000 and bad['same'] == 0, bad)
        ok('the answer lands on A, B, C and D about equally', min(bad['pos'].values()) > 0.8 * max(bad['pos'].values()), bad['pos'])
        def opts(): return [x.strip() for x in p8.locator('.opt span[dir=auto]').all_inner_texts()]
        def rt(): return p8.evaluate("(()=>{const q=_by[cur().i];return q.o[q.a]})()")
        plain = opts(); ok('normal solving keeps the original order', plain == p8.evaluate("_by[cur().i].o.map(x=>x.trim())"))
        p8.evaluate("(()=>{const q=_by[cur().i];choose((q.a+1)%q.o.length);check()})()")
        seen = []
        for _ in range(5):
            p8.goto(BASE + '#home'); p8.goto(BASE + '#review'); p8.wait_for_selector('.opt'); p8.wait_for_timeout(120); seen.append(tuple(opts()))
        ok('Review mistakes: new order each visit', all(x != tuple(plain) for x in seen) and all(x != y for x, y in zip(seen, seen[1:])), seen[:2])
        w = [i for i, x in enumerate(opts()) if x != rt().strip()][0]; p8.keyboard.press(str(w + 1)); picked = opts()[w]; p8.keyboard.press('Enter'); p8.wait_for_timeout(200)
        ok('order stays still after checking, marks are right', opts() == list(seen[-1]) and picked in p8.inner_text('.opt.wrong') and rt().strip() in p8.inner_text('.opt.right') and rt().strip() in p8.inner_text('.fb p'))
        ok('the saved answer is the real choice', p8.evaluate("(()=>{const q=_by[cur().i];return q.o['ABCDEFGHIJ'.indexOf(JSON.parse(localStorage.getItem('clinical-rotations-block-1-2-v1')).answers[q.i].sel)].trim()})()") == picked)
        if p8.locator('#more').count():
            p8.locator('#more').click(); ok('explanations stay with their own choice', p8.evaluate("(()=>{const q=_by[cur().i],x=RQC_X[q.i];return [...document.querySelectorAll('.oth li')].every(l=>{const i=q.o.findIndex(o=>l.textContent.startsWith(o+':'));return i>=0&&l.textContent.includes(x.d[i])})})()"))
        p8.keyboard.press('n'); p8.wait_for_timeout(200); ok('Not yet: comes back in another order', tuple(opts()) != seen[-1], opts())
        p8.goto(BASE + '#r-nephrology'); p8.wait_for_selector('.opt'); p8.select_option('#fprac', 'mistakes'); p8.wait_for_timeout(200); ok('"My mistakes" inside a rotation is shuffled too', opts() != plain and sorted(opts()) == sorted(plain))
        p8.goto(BASE + '#ai-l-' + lids[0]); p8.wait_for_selector('#fprac'); p8.select_option('#fprac', 'all'); p8.wait_for_selector('.opt'); ao = opts(); p8.evaluate("(()=>{const q=_by[cur().i];choose((q.a+1)%q.o.length);check()})()")
        p8.goto(BASE + '#ai-review'); p8.wait_for_timeout(300); p8.locator('.opt').count() or p8.click('#revbtn'); p8.wait_for_selector('.opt'); ok('AI Review mistakes is shuffled', opts() != ao and sorted(opts()) == sorted(ao))
        ok('no script errors with shuffle', not e8, e8[:2]); c8.close()
        # locked page "All my mistakes" (the password is private: private/lock.txt, not in the repo; without it the test opens the page through storage)
        PW = open('/home/claude/work/private/lock.txt').read().strip() if os.path.exists('/home/claude/work/private/lock.txt') else ''
        ok('password is not written in the page', not PW or PW not in open('/home/claude/work/out/site/index.html').read())
        c9 = br.new_context(viewport={'width': 834, 'height': 1100}); p9 = c9.new_page(); e9 = []; p9.on('pageerror', lambda e: e9.append(str(e)))
        K9 = 'clinical-rotations-block-1-2-v1'
        def root(): return json.loads(p9.evaluate(f"localStorage.getItem('{K9}')") or '{}')
        def ans(good): p9.locator('.opt').nth(p9.evaluate('cur().a') if good else p9.evaluate('(cur().a+1)%cur().o.length')).click(); p9.keyboard.press('Enter'); p9.wait_for_timeout(120)
        def go9(h_, sel='.opt'): p9.goto(BASE + h_); p9.wait_for_selector(sel); p9.wait_for_timeout(250)
        go9('#r-nephrology'); i1 = p9.evaluate('cur().i'); ans(False); p9.keyboard.press('Enter'); p9.wait_for_timeout(100); i2 = p9.evaluate('cur().i'); ans(True)
        ok('only the wrong one is in the history', list(root()['ever']) == [i1], root()['ever'])
        p9.keyboard.press('r'); ok('R adds it to the history', set(root()['ever']) == {i1, i2}); p9.keyboard.press('r'); ok('undoing R takes it out', set(root()['ever']) == {i1}); p9.keyboard.press('r')
        go9('#r-shaikah-mcqs-nephrology'); i3 = p9.evaluate('cur().i'); ans(False); go9('#ai-l-' + lids[0]); i4 = p9.evaluate('cur().i'); ans(False)
        go9('#review'); ok('normal Review mistakes is dark red', p9.evaluate("document.body.classList.contains('red')") and p9.inner_text('h2:has-text("Review")') == 'Review mistakes')
        for _ in range(3): ans(True); p9.keyboard.press('2'); p9.wait_for_timeout(120)
        ok('Understood empties Review mistakes but not the history', len(root()['mistakes']) == 1 and set(root()['ever']) == {i1, i2, i3, i4}, root()['ever'])
        go9('#home', '.rcw'); ok('normal pages keep their colours', not p9.evaluate("document.body.classList.contains('red')"))
        p9.click('[data-reset="p:nephrology"]'); p9.click('#mok'); ok('Reset does not touch the history', set(root()['ever']) == {i1, i2, i3, i4} and i1 not in root()['answers'])
        go9('#x-r-nephrology', '#pw'); ok('the address alone does not open it', p9.url.endswith('#home') and p9.inner_text('#pwh') == 'Write the password'); p9.keyboard.press('Escape')
        p9.click('#lockbtn')
        if PW:
            for bad_ in (PW.lower(), PW.upper(), PW + 's', ''): p9.fill('#pw', bad_); p9.keyboard.press('Enter'); p9.wait_for_timeout(60); ok('wrong password stays closed', p9.locator('#pw').count() == 1 and p9.inner_text('#pwe') != '' and not root().get('xo'))
            p9.fill('#pw', PW); p9.keyboard.press('Enter')
        else: p9.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('{K9}'));s.xo=1;localStorage.setItem('{K9}',JSON.stringify(s))}})()"); p9.reload(); p9.wait_for_selector('.rcw'); p9.goto(BASE + '#x')
        p9.wait_for_selector('.shb'); p9.wait_for_timeout(200); ok('the right password opens it', p9.url.endswith('#x') and p9.inner_text('#ttl') == 'All my mistakes' and p9.locator('.rcw').count() == 1)
        ok('it counts past, Shaikah and AI', '0 / 2 answered' in p9.inner_text('.rcw .rc') and '0 / 1 answered' in p9.inner_text('.shb') and '1 questions' in p9.inner_text('#aibtn') and 'Solve all (3)' in p9.inner_text('#revbtn'), p9.inner_text('#blocks'))
        go9('#x-review'); seen9 = set()
        for _ in range(3): seen9.add(p9.evaluate('cur().i')); ans(True); p9.keyboard.press('2'); p9.wait_for_timeout(120)
        ok('Solve all shows each one and never gets shorter', seen9 == {i1, i2, i3} and 'of 3' in p9.inner_text('#app') and len(root()['ever']) == 4, sorted(seen9))
        n0 = root()['ever'][p9.evaluate('cur().i')]['n']; cid = p9.evaluate('cur().i'); ans(False); ok('wrong again is counted', root()['ever'][cid]['n'] == n0 + 1 and 'Wrong ' in p9.inner_text('.xw')); p9.keyboard.press('1'); p9.wait_for_timeout(100); ok('Not yet keeps the length', 'of 3' in p9.inner_text('#app'))
        base = dict(root()['answers']); go9('#x', '.rcw'); ok('Solve all fills the rotation progress too', '2 / 2 answered' in p9.inner_text('.rcw .rc')); p9.click('[data-reset="p:nephrology"]'); p9.click('#mok'); go9('#x-r-nephrology'); ord1 = p9.locator('.opt span[dir=auto]').all_inner_texts(); ans(True); ok('rotation inside it: own progress, normal progress untouched', root()['answers'] == base and len([x for x in root()['sec']['answers'] if x in (i1, i2)]) == 1 and 'of 2' in p9.inner_text('#app'))
        p9.reload(); p9.wait_for_selector('.opt.right'); ok('a solved question stays marked right after reload', 'Your answer, correct' in p9.inner_text('.opt.right'))
        p9.keyboard.press('r'); ok('R there puts it back in the normal Review mistakes', p9.evaluate('cur().i') in root()['mistakes'])
        go9('#x', '.rcw'); p9.click('[data-reset="p:nephrology"]'); ok('reset there explains that the list stays', 'The questions stay here' in p9.inner_text('#modal')); p9.click('#mok'); p9.wait_for_timeout(150); ok('reset there starts from 0 and keeps the list', '0 / 2 answered' in p9.inner_text('.rcw .rc') and len(root()['ever']) == 4)
        p9.click('#aibtn'); p9.wait_for_selector('.rc.big'); p9.click('.rc.big'); p9.click('.rcb .rc'); p9.wait_for_selector('.lec'); ok('AI: only lectures with mistakes', p9.locator('.lec').count() == 1); p9.click('.lec'); p9.wait_for_selector('.opt'); ok('AI: only the wrong question', p9.evaluate('cur().i') == i4 and 'of 1' in p9.inner_text('#app') and not p9.evaluate("document.body.classList.contains('ai')"), p9.url)
        go9('#x-ai-review'); ok('AI: solve all', p9.evaluate('cur().i') == i4)
        p9.click('#modesw'); p9.wait_for_selector('.rcw'); ok('back to the normal site', p9.url.endswith('#home') and p9.locator('.rcw').count() > 20 and not p9.evaluate("document.body.classList.contains('red')"))
        p9.reload(); p9.wait_for_selector('.rcw'); p9.click('#lockbtn'); p9.wait_for_timeout(200); ok('the password is asked only once', p9.url.endswith('#x') and p9.locator('#pw').count() == 0)
        go9('#ai-l-' + lids[0]); p9.evaluate('scrollTo(0,600)'); p9.wait_for_timeout(100); ok('AI top bar stays at the top of the page', p9.evaluate("document.getElementById('modebar').getBoundingClientRect().bottom<=0")); go9('#x', '.rcw')
        ok('no Reset all on the locked page', p9.locator('#rstall').count() == 0)
        go9('#ai-l-' + lids[1]); ans(True); go9('#r-cardiology'); ans(False); go9('#home', '.rcw'); b4 = root()
        p9.click('#rstall'); p9.keyboard.press('Enter'); p9.wait_for_timeout(80); ok('Reset all: Enter means Cancel', root()['answers'] == b4['answers'] and p9.locator('#modal').count() == 0)
        p9.click('#rstall'); ok('Reset all asks and says the locked page is safe', 'locked page is not touched' in p9.inner_text('#modal') and 'Warning 1 of 3' in p9.inner_text('#modal'))
        x1 = p9.locator('#mok').bounding_box()['x']; p9.click('#mok'); ok('second warning, buttons on the other side, nothing deleted', 'Warning 2 of 3' in p9.inner_text('#modal') and p9.locator('#mok').bounding_box()['x'] < p9.locator('#mcancel').bounding_box()['x'] and root()['answers'] == b4['answers'])
        p9.click('#mok'); ok('third warning, nothing deleted', 'Warning 3 of 3' in p9.inner_text('#modal') and root()['answers'] == b4['answers']); p9.click('#mcancel'); ok('Cancel at the last warning keeps everything', root()['answers'] == b4['answers'] and p9.locator('#modal').count() == 0)
        p9.click('#rstall'); p9.click('#mok'); p9.click('#mok'); p9.click('#mok'); p9.wait_for_timeout(200); af = root()
        ok('Reset all clears past, Shaikah, AI, mistakes and done', not af['answers'] and not af['mistakes'] and not af['done'] and p9.locator('.stat b').nth(1).inner_text() == '0' and p9.locator('#rstall').is_disabled())
        ok('Reset all does not touch the locked page', af['ever'] == b4['ever'] and af['sec'] == b4['sec'] and af['xo'] == 1 and len(af['ever']) >= 5)
        p9.reload(); p9.wait_for_selector('.rcw'); go9('#x', '.rcw'); ok('its mistakes are still there after Reset all', 'Solve all (4)' in p9.inner_text('#revbtn'), p9.inner_text('#revbtn')); go9('#home', '.rcw')
        go9('#home', '.tblbtn'); tb = p9.locator('.tblbtn'); ok('TBL button only on the 4 pathology rotations, with its number', tb.count() == 4 and [re.search(r'\((\d+)\)', tb.nth(i).inner_text())[1] for i in range(4)] == ['69', '116', '127', '89'], [tb.nth(i).inner_text() for i in range(tb.count())])
        tot = lambda: int(p9.locator('.stat b').nth(0).inner_text()); t0 = tot(); b2 = p9.locator('[data-tbl="pathology-b2"]')
        b2.click(); p9.wait_for_selector('#modal'); mt = p9.inner_text('#modal'); ok('TBL button asks and names every lecture', all(x in mt for x in ('116', 'Renal pathology', 'laboratory overview', 'molecular pathology')))
        p9.click('#mcancel'); ok('TBL cancel deletes nothing', tot() == t0)
        b2.click(); p9.click('#mok'); p9.wait_for_timeout(200); p9.reload(); p9.wait_for_selector('.tblbtn.off'); ok('TBL questions are gone and it is saved', tot() == t0 - 116 and p9.locator('.tblbtn.off').count() == 1, (t0, tot()))
        go9('#r-pathology-b2', '.opt'); ok('the rotation has 188 questions left', '188' in p9.inner_text('#app'))
        go9('#home', '.tblbtn.off'); b2.click(); p9.wait_for_timeout(200); ok('TBL questions can be brought back', tot() == t0 and p9.locator('.tblbtn.off').count() == 0)
        go9('#ai-b-12', '.donebtn'); d9 = p9.locator('.rcb:has([data-reset="a:urology"])'); nr = int(d9.locator('.row').inner_text().split('/')[1].split()[0]); dk9 = lambda: p9.evaluate("Object.keys(JSON.parse(localStorage.getItem('clinical-rotations-block-1-2-v1')||'{}').done||{})"); nb = p9.locator('.donebtn').count()
        ok('every AI rotation has Mark as done', nb == p9.locator('.rcb').count() and nb == 16)
        d9.locator('.donebtn').click(); p9.wait_for_selector('#modal'); p9.click('#mcancel'); ok('AI done: cancel changes nothing', p9.locator('.rcw.done').count() == 0)
        s0 = int(p9.locator('.stat b').nth(1).inner_text()); d9.locator('.donebtn').click(); p9.click('#mok'); p9.wait_for_timeout(200); p9.reload(); p9.wait_for_selector('.rcw.done')
        ok('AI rotation marked as done is saved and counted', f'{nr} / {nr} done' in d9.inner_text() and int(p9.locator('.stat b').nth(1).inner_text()) == s0 + nr, s0)
        ok('AI done does not touch past years', 'ai:Urology' in dk9() and 'Urology' not in dk9())
        go9('#ai-r-urology', '.dnrow.done'); p9.click('.dnrow .donebtn'); p9.wait_for_timeout(200); ok('Undo done works inside the AI rotation', p9.locator('.dnrow.done').count() == 0 and 'ai:Urology' not in dk9())
        p9.click('.dnrow .donebtn'); p9.click('#mok'); p9.wait_for_timeout(200); p9.click('[data-reset="a:urology"]'); p9.click('#mok'); p9.wait_for_timeout(200); ok('Reset removes the AI done mark', 'ai:Urology' not in dk9())
        go9('#ai', '.hyb'); ok('study material is an option in AI questions', 'High-Yield study material' in p9.inner_text('.hyb')); p9.click('.hyb'); p9.wait_for_selector('a.lec'); hy = p9.evaluate('RQC_STUDY.map(x=>x.s)')
        ok('one sheet for each Block 1-2 rotation', len(hy) == 16 and p9.locator('a.lec').count() == 16)
        for s9 in hy:
            go9('#ai-study-' + s9, '.hys'); bad9 = p9.evaluate("[...document.querySelectorAll('.tw')].some(t=>t.querySelectorAll('tbody tr').length<1)||app.innerText.includes('**')||document.documentElement.scrollWidth>innerWidth")
            if bad9 or p9.locator('.hys').count() < 5 or p9.locator('.go.past[href="#r-' + s9 + '"]').count() != 1: ok('study sheet ' + s9, False)
        for s9 in ('pathology-b2', 'dermatology', 'cardiology', 'pulmonology', 'rheumatology'):
            go9('#ai-study-' + s9, '.und'); ok('longer explanation in every topic: ' + s9, p9.locator('.und').count() == p9.locator('.hys').count() == p9.locator('.hys .kp').count())
        vis = lambda: (p9.locator('.und').first.is_visible(), p9.locator('.tw').first.is_visible()); ok('expanded sheet opens in the full version', vis() == (True, True))
        p9.click('#kps'); ok('Short version hides the explanations and keeps the points', vis() == (False, True) and p9.get_attribute('#kps', 'aria-pressed') == 'true')
        p9.reload(); go9('#ai-study-cardiology', '.hys'); ok('the short version is remembered in every sheet', vis() == (False, True)); p9.click('#kpf'); ok('Full version brings the explanations back', vis() == (True, True))
        qz = p9.evaluate("RQC_STUDY.map(d=>[d.s,d.z.length,d.z.every(q=>q[1].length===4&&new Set(q[1]).size===4&&q[2].length>5)])"); ok('every sheet has a quick check', all(a[1] >= 15 and a[2] for a in qz), qz)
        before = p9.evaluate('JSON.stringify(localStorage)'); go9('#ai-study-cardiac-surgery', '#hyq .qko'); p9.click('#qkgo'); nq = p9.evaluate("RQC_STUDY.find(d=>d.s==='cardiac-surgery').z.length")
        hd = lambda: p9.inner_text('#hyq .qkn'); qq = lambda: p9.inner_text('#hyq .qkq'); wq = None; back = []
        p9.click('.qko [data-o="0"]'); tf = p9.inner_text('#qkf'); ok('quick check: right answer, explanation, only Next question', 'Right' in tf and len(tf) > 40 and p9.locator('#qknx').count() == 1 and p9.locator('#qkny').count() == 0, tf); p9.click('#qknx')
        wq = qq(); p9.click('.qko [data-o="1"]'); tf = p9.inner_text('#qkf'); ok('quick check: wrong answer gives the answer, Not yet and Understood', 'Wrong. The answer is' in tf and 'Not yet' in tf and 'Understood' in tf, tf); ok('quick check: the two buttons fit their text', p9.evaluate("[...document.querySelectorAll('#hyq .grade .btn')].every(b=>b.scrollWidth<=b.clientWidth+1&&b.offsetHeight>=44)")); p9.click('#qkny')
        for i in range(60):
            if p9.locator('#qkre').count(): break
            if qq() == wq: back.append((i, hd()))
            p9.click('.qko [data-o="0"]')
            if p9.locator('#qkny').count(): p9.click('#qkny' if len(back) == 1 else '#qkun')
            else: p9.click('#qknx')
        ok('quick check: Not yet brings it back after 3 others, Understood ends it', [x[0] for x in back] == [3, 7] and all('Again' in x[1] for x in back), back)
        ok('quick check gives the score', f'{nq - 1} of {nq}' in p9.inner_text('#hyq')); p9.click('#qkre'); ok('quick check can be repeated', 'Question 1 of' in p9.inner_text('#hyq')); p9.click('.qko [data-o="2"]'); p9.click('#qkun'); ok('quick check: Understood goes on to the next question', 'Question 2 of' in hd() and '0 right' in hd(), hd())
        ok('quick check changes nothing in the progress', p9.evaluate('JSON.stringify(localStorage)') == before)
        go9('#ai-study-cardiac-surgery', '.hys'); tx9 = p9.inner_text('#app'); ok('classifications are complete (DeBakey, Stanford)', all(x in tx9 for x in ('IIIa', 'IIIb', 'Stanford')))
        # first visit after the update: old progress is carried in
        p9.evaluate(f"localStorage.setItem('{K9}',JSON.stringify({{schema:'rcq2',answers:{{'{i1}':{{sel:'A',ok:false,n:1,t:5}},'{i2}':{{sel:'A',ok:true,n:2,t:6}},'{i3}':{{sel:'A',ok:true,n:1,t:6}}}},mistakes:{{'{i1}':1}}}}))"); p9.goto(BASE + '#home'); p9.reload(); p9.wait_for_selector('.rcw')
        ok('old mistakes are carried in, repeated ones as maybe', root()['ever'] == {i1: {'n': 1, 't': 5}, i2: {'n': 1, 't': 6, 'g': 1}}, root()['ever'])
        ok('no script errors on the locked page', not e9, e9[:2]); c9.close()
        ctx.close(); br.close()
finally:
    srv.terminate()
fails = [r for r in results if not r[1]]
print(f'\n{len(results) - len(fails)}/{len(results)} passed')
json.dump([{'test': n, 'pass': p, 'detail': e} for n, p, e in results], open(os.path.join(ROOT, 'out/test_results.json'), 'w'), indent=1)
sys.exit(1 if fails else 0)
