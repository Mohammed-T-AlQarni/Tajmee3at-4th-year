import sys
from PIL import Image
out=sys.argv[1]; fs=sys.argv[2:]; W=int(1600/max(1,min(2,len(fs))))
ims=[]
for f in fs:
    A=Image.open('figs_raw/'+f if not f.startswith('/') else f).convert('RGB'); A=A.resize((W,int(A.height*W/A.width))); ims.append(A)
cols=min(2,len(ims)); rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
H=sum(max(i.height for i in r) for r in rows)
M=Image.new('RGB',(W*cols,H),'white'); y=0
for r in rows:
    for k,i in enumerate(r): M.paste(i,(k*W,y))
    y+=max(i.height for i in r)
M.save(out)
