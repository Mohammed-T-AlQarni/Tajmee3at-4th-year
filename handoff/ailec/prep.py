"""python3 -I prep.py <downloaded blob path> <lecture-id> [part]   -> src/<lecture-id>[-part]/ with text.txt (per slide) and sheet_*.jpg"""
import sys,os,subprocess,glob,shutil
blob,lid=sys.argv[1],sys.argv[2]; part=('-'+sys.argv[3]) if len(sys.argv)>3 else ''
R='/home/claude/work/ailec'; d=f'{R}/src/{lid}{part}'; os.makedirs(d,exist_ok=True)
head=open(blob,'rb').read(8)
pdf=f'{d}/deck.pdf'
if head.startswith(b'%PDF'): shutil.copy(blob,pdf)
else:
    ext='.pptx' if head.startswith(b'PK') else '.ppt'; t=f'{d}/deck{ext}'; shutil.copy(blob,t)
    subprocess.run(['soffice','--headless',f'-env:UserInstallation=file:///tmp/lo-{lid}{part}','--convert-to','pdf','--outdir',d,t],check=True,capture_output=True,timeout=400)
txt=subprocess.run(['pdftotext','-layout',pdf,'-'],capture_output=True,text=True).stdout.split('\f')
n=int([l for l in subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout.split('\n') if l.startswith('Pages')][0].split()[1])
low=[]
with open(f'{d}/text.txt','w') as f:
    for i in range(n):
        s='\n'.join(' '.join(l.split()) for l in (txt[i] if i<len(txt) else '').split('\n') if l.strip())
        if len(s.split())<12: low.append(i+1)
        f.write(f'=== SLIDE {i+1} ===\n{s}\n')
for p in glob.glob(f'{d}/pg-*')+glob.glob(f'{d}/sheet_*'): os.remove(p)
subprocess.run(['pdftoppm','-scale-to','760','-jpeg','-jpegopt','quality=72',pdf,f'{d}/pg'],check=True)
pgs=sorted(glob.glob(f'{d}/pg-*.jpg'))
for k in range(0,len(pgs),6):
    a=[]
    for j,p in enumerate(pgs[k:k+6]): a+=['-label',f'slide {k+j+1}',p]
    subprocess.run(['montage',*a,'-tile','2x3','-geometry','+6+6','-quality','75',f'{d}/sheet_{k//6+1:02d}.jpg'],check=True)
print(d,n,'slides;',len(glob.glob(d+'/sheet_*')),'sheets (6 slides each, in order); words',sum(len(x.split()) for x in txt),'; slides with little text (look at the picture):',low)
