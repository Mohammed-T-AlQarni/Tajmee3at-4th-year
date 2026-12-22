import sys,os
from PIL import Image,ImageDraw
b=sys.argv[1]; a=int(sys.argv[2]); z=int(sys.argv[3]); out=sys.argv[4]
fs=[f for f in sorted(os.listdir('figs_raw')) if f.startswith(b+'-') and a<=int(f.split('-')[1])<=z]
W=300; ims=[]
for f in fs:
    im=Image.open('figs_raw/'+f).convert('RGB'); r=W/im.width; im=im.resize((W,max(1,int(im.height*r))))
    if im.height>420: im=im.crop((0,0,W,420))
    ims.append((f,im))
cols=4; rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
H=sum(max(i.height for _,i in r)+18 for r in rows) or 10
M=Image.new('RGB',(W*cols,H),'white'); y=0; d=ImageDraw.Draw(M)
for r in rows:
    h=max(i.height for _,i in r)
    for k,(f,im) in enumerate(r):
        d.text((k*W+4,y+2),f,fill='red'); M.paste(im,(k*W,y+16))
    y+=h+18
M.save(out); print(len(fs))
