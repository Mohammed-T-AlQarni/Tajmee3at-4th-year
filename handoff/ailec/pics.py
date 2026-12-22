"""Slide pictures.
 python3 pics.py list <src-folder>            -> src/<folder>/pics/sNNN-K.jpg (clean pictures, without text or arrows drawn on top) + contact sheets pics_NN.jpg
 python3 pics.py use  <src-folder> <sNNN-K> <lecture-id> <name> [crop=x0,y0,x1,y1] [mask=x0,y0,x1,y1 ...]
 python3 pics.py slide <src-folder> <slide number> <lecture-id> <name> crop=x0,y0,x1,y1 [mask=... ...]   -> cut from the slide itself (with whatever is drawn on it)
   crop and mask are fractions 0-1 of the picture (or of the whole slide), left,top,right,bottom. mask paints a dark box over a label.
   Result: pics/<lecture-id>/<name>.jpg   ALWAYS view the result."""
import sys,os,glob,subprocess,io
from collections import Counter
import pymupdf
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
R='/home/claude/work/ailec'
def clean(doc,page,inf,cache):
    x=inf['xref']; a,b,c,d,_,_=inf['transform']; bb=pymupdf.Rect(inf['bbox'])&page.rect
    if x and a>0 and d>0 and abs(b)<.01*a and abs(c)<.01*d:
        try:
            if x not in cache:
                p=pymupdf.Pixmap(doc,x)
                if p.colorspace is None: raise ValueError
                if p.colorspace.n!=3: p=pymupdf.Pixmap(pymupdf.csRGB,p)
                im=Image.frombytes('RGBA' if p.alpha else 'RGB',(p.width,p.height),p.samples)
                m=inf.get('smask') or dict((i[0],i[1]) for i in page.get_images(full=True)).get(x,0)
                if m:
                    q=pymupdf.Pixmap(doc,m); mk=Image.frombytes('L',(q.width,q.height),q.samples).resize(im.size)
                    bg=Image.new('RGB',im.size,'white'); bg.paste(im.convert('RGB'),mask=mk); im=bg
                cache[x]=im.convert('RGB')
            im=cache[x]
            # keep the shape seen on the slide
            r=(bb.width/bb.height)/(im.width/im.height)
            if .8<r<1.25: 
                if abs(r-1)>.03: im=im.resize((im.width,max(1,round(im.width*bb.height/bb.width))))
                return im
        except Exception: pass
    z=min(4,1400/max(bb.width,bb.height,1)); p=page.get_pixmap(matrix=pymupdf.Matrix(z,z),clip=bb,alpha=False)
    return Image.frombytes('RGB',(p.width,p.height),p.samples)
def save(im,lid,name,opt):
    boxes=lambda k:[[float(v) for v in o.split('=')[1].split(',')] for o in opt if o.startswith(k+'=')]
    W,H=im.size; dr=ImageDraw.Draw(im)
    for m in boxes('mask'): dr.rectangle([m[0]*W,m[1]*H,m[2]*W,m[3]*H],fill=(18,18,20))
    for c in boxes('crop')[:1]: im=im.crop([int(c[0]*W),int(c[1]*H),int(c[2]*W),int(c[3]*H)])
    im.thumbnail((1000,1000)); os.makedirs(f'{R}/pics/{lid}',exist_ok=True); f=f'{R}/pics/{lid}/{name}.jpg'
    im.convert('RGB').save(f,quality=80,optimize=True,progressive=True); print(f,im.size,os.path.getsize(f)//1024,'KB  -> view it now')
if __name__=='__main__':
    if sys.argv[1] in('use','slide'):   # recipe, so the picture can be made again from the slides
        k=sys.argv[1:]; os.makedirs(f'{R}/recipes',exist_ok=True); open(f'{R}/recipes/{k[3]}.txt','a').write(' '.join(k)+'\n')
    if sys.argv[1]=='redo':   # redo <lecture-id>: make missing pictures again from recipes/<lecture-id>.txt
        last={l.split()[4]:l.split() for l in open(f'{R}/recipes/{sys.argv[2]}.txt') if l.strip()}
        for n,a in last.items():
            if not os.path.exists(f'{R}/pics/{sys.argv[2]}/{n}.jpg'): subprocess.run(['python3',__file__,*a])
        sys.exit()
    cmd,src=sys.argv[1:3]; d=f'{R}/src/{src}'; doc=pymupdf.open(d+'/deck.pdf')
    if cmd=='list':
        o=d+'/pics'; os.makedirs(o,exist_ok=True); [os.remove(f) for f in glob.glob(o+'/*')]
        info=[[i for i in p.get_image_info(xrefs=True)] for p in doc]; cnt=Counter(x for pg in info for x in {i['xref'] or i['digest'] for i in pg} ) if False else Counter(x for pg in info for x in {i['xref'] for i in pg if i['xref']})
        lim=max(4,len(doc)*.15); cache={}; out=[]
        for n,(p,inf) in enumerate(zip(doc,info),1):
            k=0; A=abs(p.rect.width*p.rect.height); seen=set()
            for i in inf:
                bb=pymupdf.Rect(i['bbox'])&p.rect; key=(i['xref'],tuple(round(v) for v in bb))
                if bb.is_empty or bb.width*bb.height<A*.012 or min(bb.width,bb.height)<min(p.rect.width,p.rect.height)*.08 or cnt[i['xref']]>lim or key in seen: continue
                seen.add(key); im=clean(doc,p,i,cache).copy()
                if min(im.size)<70: continue
                k+=1
                if k>14: break
                im.thumbnail((1300,1300)); f=f'{o}/s{n:03d}-{k}.jpg'; im.save(f,quality=88); out.append(f)
            cache.clear()
        for s in range(0,len(out),12):
            a=[]
            for f in out[s:s+12]: a+=['-label',os.path.basename(f)[:-4],f]
            subprocess.run(['montage',*a,'-tile','4x3','-geometry','300x230+5+5','-background','white','-quality','78',f'{o}/pics_{s//12+1:02d}.jpg'],check=True)
        print(src,len(doc),'slides,',len(out),'pictures,',-(-len(out)//12),'contact sheets')
    elif cmd=='use':
        k,lid,name=sys.argv[3:6]; save(Image.open(f'{d}/pics/{k}.jpg').convert('RGB'),lid,name,sys.argv[6:])
    elif cmd=='slide':
        n,lid,name=int(sys.argv[3]),sys.argv[4],sys.argv[5]; p=doc[n-1]; z=2400/max(p.rect.width,p.rect.height); q=p.get_pixmap(matrix=pymupdf.Matrix(z,z),alpha=False)
        save(Image.frombytes('RGB',(q.width,q.height),q.samples),lid,name,sys.argv[6:])
