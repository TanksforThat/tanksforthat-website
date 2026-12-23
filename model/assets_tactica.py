"""Tactica sprites, wheel tracks and the separated barrier beacon for the drive. Prints the numbers stage.js uses."""
import numpy as np
from PIL import Image, ImageFilter
from assets_chief import grade,rows,save,O
for q in('hull','turret'):
    a=grade(Image.open(O+f'spr/tac-{q}.png').convert('RGBA'),1.12,1.06,1.02); save(a,f'tac-{q}',88); print(q,'top %.4f bottom %.4f left %.4f right %.4f'%rows(a))
    al=a.getchannel('A').filter(ImageFilter.GaussianBlur(10 if q=='hull' else 6)).point(lambda v:int(v*(.82 if q=='hull' else .55))); z=Image.new('RGBA',a.size,(4,4,2,0)); z.putalpha(al); save(z.resize((210,458)),'tac-shadow' if q=='hull' else 'tac-turret-shadow',60)
# wheel tracks: same weave as track-marks (assets2d.py), block tread in two ribs either side of a clean centre groove
rng=np.random.default_rng(3); W,H=320,1920; yy=np.arange(H); xs=.035*W*np.sin(2*np.pi*yy/H); X=np.arange(W)[None]-(W/2+xs[:,None]); al=np.zeros((H,W)); N=120; pitch=H/N
wear=np.asarray(Image.fromarray(rng.random((24,5)).astype('f4')).resize((W,H//2),Image.BICUBIC)); wear=np.concatenate([wear,wear[::-1]])
for s in(-1,1):
    u=(X-s*.303*W)/(.042*W); ph=((yy[:,None]+np.abs(u)*pitch*.55)%pitch)/pitch; ins=np.clip((1-np.abs(u))*7,0,1); lug=(ph<.62)&(np.abs(u)>.14); al=np.maximum(al,ins*(.16+.40*lug)*(.5+.7*wear))
out=np.dstack([np.full((H,W),9),np.full((H,W),8),np.full((H,W),6),np.clip(al,0,1)*255]); save(Image.fromarray(out.astype('u1')),'tyre-marks',70)
P=O+'props2/'
save(Image.open(P+'bare.png'),'barrier',86)
B=(138,82,186,140); [save(Image.open(P+f'head{k}.png').crop(B),f'beacon-head-{k}',90) for k in(0,1)]; [save(Image.open(P+f'top{k}.png'),f'beacon-top-{k}',90) for k in(0,1)]
