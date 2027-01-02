"""High-Yield study sheets (AI questions > High-Yield study material): study/md/*.md -> out/site/data/study.js
File format: "@ Title | slug", "= one line intro", "## Topic" (a star at the end = repeated topic), tables with |, "- " points,
"! " exam trap, "* " remember, "> " why, "? " exam answer and practice differ, "~ " a paragraph of the "Understand it" part (comes first, the key points follow under their own small heading),
"% " marks a topic from a lecture the university deleted, anything else = a sentence.
Quick check: study/quiz/<slug>.txt, one question a line: question | right answer | wrong | wrong | wrong | explanation (the page shuffles the answers). **bold** and the star work everywhere."""
import re,json,glob,html,os
W='/home/claude/work'; OUT=W+'/out/site/data/study.js'
def inl(s):
    s=html.escape(s.strip(),quote=False); s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    assert '**' not in s, s
    return s.replace(' ★','\u00a0★')
BOX={'! ':('trap','Exam trap'),'* ':('rem','Remember'),'> ':('why','Why'),'? ':('two','Exam answer')}
def sheet(f):
    T=open(f).read().strip().split('\n'); t,s=[x.strip() for x in T[0][1:].split('|')]; intro=T[1][1:].strip(); secs=[]; h=[]; i=2; words=len(re.findall(r'\w+',' '.join(T))); short=len(re.findall(r'\w+',' '.join(l for l in T if not l.startswith('~'))))
    while i<len(T):
        l=T[i]
        if l.startswith('## '):
            h=[]; n=l[3:].strip(); r=n.endswith('★'); secs.append({'t':n.rstrip('★ ').strip(),'r':int(r),'h':h}); i+=1
        elif l.startswith('|'):
            rows=[]
            while i<len(T) and T[i].startswith('|'):
                c=[x.strip() for x in T[i].strip().strip('|').split('|')] if T[i].strip()!='|' else []
                c=[x.strip() for x in T[i].strip()[1:-1].split('|')]
                if rows and len(c)!=len(rows[0]): break
                rows.append(c); i+=1
            assert len(rows)>1,(f,rows)
            hd=''.join('<th scope="col">'+inl(c)+'</th>' for c in rows[0])
            h.append(f'<div class="tw" tabindex="0"><table class="c{len(rows[0])}"><thead><tr>{hd}</tr></thead><tbody>'+''.join('<tr>'+''.join((f'<th scope="row">{inl(c)}</th>' if k==0 else f'<td>{inl(c)}</td>') for k,c in enumerate(r))+'</tr>' for r in rows[1:])+'</tbody></table></div>')
        elif l.startswith('- '):
            p=[]
            while i<len(T) and T[i].startswith('- '): p.append('<li>'+inl(T[i][2:])+'</li>'); i+=1
            h.append('<ul>'+''.join(p)+'</ul>')
        elif l.startswith('% '[:1]) and not l[1:].strip():
            h.append('<p class="del">From a deleted lecture (TBL, laboratory or molecular). Skip it if it is not in your exam.</p>'); i+=1
        elif l.startswith('~ '):
            p=[]
            while i<len(T) and (T[i].startswith('~ ') or (T[i].startswith('* ') and p)):
                p.append('<p>'+inl(T[i][2:])+'</p>' if T[i][0]=='~' else '<p class="sb rem"><span>Remember</span>'+inl(T[i][2:])+'</p>'); i+=1
            h.append('<div class="und"><h4>Understand it</h4>'+''.join(p)+'</div><h4 class="kp">Key points</h4>')
        elif l[:2] in BOX:
            c,n=BOX[l[:2]]; h.append(f'<p class="sb {c}"><span>{n}</span>{inl(l[2:])}</p>'); i+=1
        elif l.strip(): h.append('<p>'+inl(l)+'</p>'); i+=1
        else: i+=1
    for x in secs: x['h']=''.join(x['h'])
    z=[]
    for l in open(W+'/study/quiz/'+s+'.txt').read().strip().split('\n'):
        p=[x.strip() for x in l.split('|')]; assert len(p)==6 and len(set(p[1:5]))==4,(s,l)
        z.append([p[0],p[1:5],p[5]])
    return {'s':s,'t':t,'i':intro,'m':max(4,round(words/130)),'k':max(4,round(short/130)),'x':secs,'z':z}
D=[sheet(f) for f in sorted(glob.glob(W+'/study/md/*.md'))]
D.sort(key=lambda d:d['t'])
open(OUT,'w').write('window.RQC_STUDY='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(D),'sheets',sum(len(d['x']) for d in D),'topics',os.path.getsize(OUT)//1024,'KB',[(d['t'],d['m']) for d in D])
