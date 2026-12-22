import sys
from PIL import Image
b=sys.argv[1]; ps=[int(x) for x in sys.argv[3:]]; out=sys.argv[2]
ims=[Image.open(f'png/{b}_p{p:03d}.png').convert('RGB') for p in ps]
W=800; ims=[i.resize((W,int(i.height*W/i.width))) for i in ims]
M=Image.new('RGB',(W*len(ims),max(i.height for i in ims)),'white')
for k,i in enumerate(ims): M.paste(i,(k*W,0))
M.save(out)
