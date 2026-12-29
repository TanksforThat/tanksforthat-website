"""Pack the swinging-camera car crush (crush3d.py) for the sheet player: python3 crush_pack.py <folder of fNNN.png> <frame count> [size]
Square see-through frames, eight to a sheet in four columns, plus the small proxy. TK_CR in stage.js must match (n, per, cols, lo, w).
The tank in the frames gets the same colour grade as the road's Chieftain pictures (assets_chief.py), so the hand-over does not show."""
import os, sys, glob
import numpy as np
from PIL import Image, ImageFilter
SRC=sys.argv[1].rstrip('/')+'/'; N=int(sys.argv[2]); W=int(sys.argv[3]) if len(sys.argv)>3 else 512; PAD=4
D=os.environ.get('TF_SITE','/home/user/tanksforthat-website/site/')+'crush3d/'
T=os.environ.get('TF_SITE','/home/user/tanksforthat-website/site/')+'tank/'
def paint(a):
    """which pixels are the tank's blue-grey paint (not mud, not the white car, not shadow)"""
    r_,g_,b_=[a[...,i]/255 for i in range(3)]; mx=np.maximum(np.maximum(r_,g_),b_); mn=np.minimum(np.minimum(r_,g_),b_)
    return np.clip((b_-r_)*9+.25,0,1)*np.clip((mx-.22)*6,0,1)*np.clip(1-(mx-mn-.02)*0,0,1)
def fit():
    """per-channel gain and offset that take the film tank's paint (first frame, straight down) to the road picture's paint"""
    f0=np.asarray(Image.open(f'{SRC}f000.png').convert('RGBA'),'f4'); m=(paint(f0)>.6)&(f0[...,3]>250)
    h=np.asarray(Image.open(T+'chief-hull.webp').convert('RGBA'),'f4'); t=np.asarray(Image.open(T+'chief-turret.webp').convert('RGBA'),'f4'); ms=[(x[...,3]>250)&(paint(x)>.3) for x in (h,t)]
    src=f0[m][:,:3]; dst=np.concatenate([h[ms[0]][:,:3],t[ms[1]][:,:3]]); g=dst.std(0)/np.maximum(src.std(0),1); o=dst.mean(0)-src.mean(0)*g
    print('tank paint: film',src.mean(0).round(1),'road',dst.mean(0).round(1),'gain',g.round(3),'offset',o.round(1)); return g,o
GA,OF=fit()
def grade(a):
    p=np.asarray(a,'f4').copy(); w=paint(p)[...,None]; p[...,:3]=np.clip(p[...,:3]*(1-w)+(p[...,:3]*GA+OF)*w,0,255); return Image.fromarray(p.astype('u1'))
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
