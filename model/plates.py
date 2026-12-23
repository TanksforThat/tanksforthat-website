"""Blanks the bystander car's number plate in the three Zombie Response Vehicle photos: the lettering becomes plain plate yellow."""
import numpy as np, os
from PIL import Image, ImageFilter
D='/home/user/tanksforthat-website/site/images/'; SRC='/home/user/tanksforthat-website/work/zv_orig/'
for f in('zombie-vehicle-lg.webp','zombie-vehicle-tall.webp','zombie-vehicle.jpeg'):
    im=Image.open(SRC+f).convert('RGB'); a=np.asarray(im).astype('i4'); H,W=a.shape[:2]; oy,oz,ox=int(H*.45),int(H*.72),int(W*.88); s=a[oy:oz,ox:]
    m=(s[...,0]>140)&(s[...,1]>105)&(s[...,2]<110)&(s[...,0]-s[...,2]>80)
    # keep the densest patch only
    b=np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.BoxBlur(W//160)),'f4'); cy,cx=np.unravel_index(b.argmax(),b.shape); R=int(W*.045); yy,xx=np.mgrid[:m.shape[0],:m.shape[1]]; m&=(abs(yy-cy)<R*.45)&(abs(xx-cx)<R)
    k=2*(W//150)+1; z=Image.fromarray((m*255).astype('u1')).filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k)).filter(ImageFilter.MaxFilter(3)); p=np.asarray(z.filter(ImageFilter.GaussianBlur(W/2560)),'f4')[...,None]/255
    ys,xs=np.where(m); col=np.median(s[m],0); print(f,(W,H),'plate',xs.min()+ox,ys.min()+oy,xs.max()+ox,ys.max()+oy,col)
    out=a.astype('f4'); out[oy:oz,ox:]=s*(1-p)+(col+np.random.default_rng(1).normal(0,3,m.shape)[...,None])*p; im2=Image.fromarray(np.clip(out,0,255).astype('u1'))
    im2.save(D+f,**({'quality':86,'method':6} if f.endswith('webp') else {'quality':88,'optimize':True,'progressive':True})); im2.crop((ox,oy,W,oz)).save('/home/user/tanksforthat-website/work/pl_'+f.split('.')[0]+'.png')
