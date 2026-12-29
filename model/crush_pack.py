"""Pack the swinging-camera car crush (crush3d.py) for the sheet player: python3 crush_pack.py <folder of fNNN.png> <frame count> [size]
Square see-through frames, eight to a sheet in four columns, plus the small proxy. TK_CR in stage.js must match (n, per, cols, lo, w).
The tank in the frames gets the same colour grade as the road's Chieftain pictures (assets_chief.py), so the hand-over does not show."""
import os, sys, glob
import numpy as np
from PIL import Image, ImageFilter
SRC=sys.argv[1].rstrip('/')+'/'; N=int(sys.argv[2]); W=int(sys.argv[3]) if len(sys.argv)>3 else 512; PAD=4
D=os.environ.get('TF_SITE','/home/user/tanksforthat-website/site/')+'crush3d/'
def grade(a,sat=.62,gam=1.24,mul=.97):
    """as grade() and duck() in assets_chief.py, applied only where the picture is blue-grey paint (the mud and the car are left alone)"""
    p=np.asarray(a,'f4').copy(); rgb=p[...,:3]/255; c=rgb**gam*mul; l=c.mean(-1,keepdims=True); c=np.clip(l+(c-l)*sat,0,1)*255
    d=np.clip(c[...,2]-c[...,0],0,None); c[...,2]-=.55*d; c[...,1]+=.10*d; c[...,0]+=.06*d
    blue=np.clip((rgb[...,2]-rgb[...,0])*8+.2,0,1)[...,None]          # how much this pixel is the tank's paint
    p[...,:3]=np.clip(rgb*255*(1-blue)+c*blue,0,255); return Image.fromarray(p.astype('u1'))
fr=[grade(Image.open(f'{SRC}f{i:03d}.png').convert('RGBA')).resize((W,W),Image.LANCZOS) for i in range(N)]
def sheet(cells,cols,size):
    w,h=size; rows=-(-len(cells)//cols); s=Image.new('RGBA',((w+2*PAD)*cols,(h+2*PAD)*rows),(0,0,0,0))
    for t,c in enumerate(cells): s.paste(c.resize(size,Image.LANCZOS) if c.size!=size else c,((t%cols)*(w+2*PAD)+PAD,(t//cols)*(h+2*PAD)+PAD))
    return s
os.makedirs(D,exist_ok=True); [os.remove(f) for f in glob.glob(D+'*.webp')]; tot=0
for s in range(-(-N//8)):
    cells=[fr[min(N-1,s*8+t)] for t in range(8)]; p=f'{D}{s:02d}.webp'; sheet(cells,4,(W,W)).save(p,'WEBP',quality=82,alpha_quality=90,method=6); tot+=os.path.getsize(p)
sheet(fr,8,(96,96)).save(D+'lo.webp','WEBP',quality=60,alpha_quality=80,method=6)
print('crush3d',N,'frames',tot//1024,'KB; proxy',os.path.getsize(D+'lo.webp')//1024,'KB; files',len(glob.glob(D+'*.webp')))
