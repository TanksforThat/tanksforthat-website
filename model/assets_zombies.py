"""Packs the zombie renders into one sheet: 8 columns; each zombie has a walking row and a falling row. ZED in stage.js must match."""
from PIL import Image
O='/home/user/tanksforthat-website/work/zed/'; C=224
import numpy as np
def toon(a,w):
    """Cartoon green skin and no work vest, so nobody reads them as real people: skin is the only yellow-green in the render."""
    v=np.asarray(a).astype(float)/255; q=v[...,:3]; hi=q.max(-1); lo=q.min(-1); d=np.maximum(hi-lo,1e-4); R,G,B=q[...,0],q[...,1],q[...,2]
    hue=np.where(hi==R,((G-B)/d)%6,np.where(hi==G,(B-R)/d+2,(R-G)/d+4))*60; sat=d/np.maximum(hi,1e-4)
    skin=np.clip((hue-58)/12,0,1)*np.clip((165-hue)/15,0,1)*np.clip((hi-(.44 if w==3 else .20))/.12,0,1)*np.clip((sat-.05)/.05,0,1)
    vest=(w==3)*np.clip((44-hue)/8,0,1)*np.clip((sat-.22)/.08,0,1)
    green=np.stack([hi*.56,np.minimum(hi*1.12,1),hi*.34],-1); plum=np.stack([hi*.50,hi*.30,hi*.62],-1)
    q=q*(1-skin[...,None])+green*skin[...,None]; q=q*(1-vest[...,None])+plum*vest[...,None]
    return Image.fromarray((np.dstack([q,v[...,3]])*255).round().astype('uint8'),'RGBA')
r=Image.new('RGBA',(C*8,C*8),(0,0,0,0)); cut=[]
for w in range(4):
    for k in range(16):
        a=Image.open(f'{O}final{w}_{k:02d}.png').convert('RGBA'); al=a.getchannel('A').point(lambda v:0 if v<5 else v); a.putalpha(al); a=toon(a,w)
        W=a.width; e=max(max(al.crop(b).getdata()) for b in((0,0,W,2),(0,W-2,W,W),(0,0,2,W),(W-2,0,W,W))); e>60 and cut.append((w,k,e))
        r.paste(a.resize((C,C),Image.LANCZOS),(k%8*C,(w*2+k//8)*C))
p='/home/user/tanksforthat-website/site/tank/zombies-3d.webp'; r.save(p,quality=82,method=6,alpha_quality=88); import os; print(r.size,os.path.getsize(p)//1024,'KB; touching the cell edge:',cut)
