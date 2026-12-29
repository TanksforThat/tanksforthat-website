"""Pack the side-view car crush (crush3d.py) for the sheet player: python3 crush_pack.py <folder of fNNN.png> <frame count> [size]
Square frames, eight to a sheet in four columns, plus the small proxy. TK_CR in stage.js must match (n, per, cols, lo, w)."""
import os, sys, glob
from PIL import Image
from sheets import pack, proxy
SRC=sys.argv[1].rstrip('/')+'/'; N=int(sys.argv[2]); W=int(sys.argv[3]) if len(sys.argv)>3 else 512
D=os.environ.get('TF_SITE','/home/user/tanksforthat-website/site/')+'crush3d/'
fr=[Image.open(f'{SRC}f{i:03d}.png').convert('RGB').resize((W,W),Image.LANCZOS) for i in range(N)]
os.makedirs(D,exist_ok=True); [os.remove(f) for f in glob.glob(D+'*.webp')]
tot=pack(fr,lambda s:f'{D}{s:02d}.webp',8,4,80); lo=proxy(fr,D+'lo.webp',(96,96),8,60)
print('crush3d',N,'frames',tot//1024,'KB; proxy',lo//1024,'KB; files',len(glob.glob(D+'*.webp')))
