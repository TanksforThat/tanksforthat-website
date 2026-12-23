"""Tanks-Alot's listing photo of the Fury stunt Sherman -> edited/fury-sherman.png, with the two QR stickers painted out in the hull colour (they lead off the site)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
a=Image.open(sys.argv[1]).convert('RGB'); A=np.asarray(a).astype(float); r=np.random.default_rng(2)
def fill(poly,side):
    global A
    m=Image.new('L',a.size,0); ImageDraw.Draw(m).polygon([(180+x/3,380+y/3) for x,y in poly],fill=255); M=np.asarray(m)>0; O=A.copy(); ys=np.where(M.any(1))[0]; L=[]; R=[]
    for y in ys:
        xs=np.where(M[y])[0]; L.append(np.median(A[y,xs[0]-9:xs[0]-3],0)); R.append(np.median(A[y,xs[-1]+4:xs[-1]+10],0))
    R=np.array(R); g=R.mean(1); ok=g<np.median(g)+12; t0=np.arange(len(ys)); R=np.stack([np.polyval(np.polyfit(t0[ok],R[ok,c],3),t0) for c in range(3)],1) if side=='right' else R   # the painted letters next to it are not hull colour
    k=np.hanning(15); k/=k.sum(); s=lambda V:np.stack([np.convolve(np.pad(np.array(V)[:,c],7,'edge'),k,'valid') for c in range(3)],1); L=s(L); R=s(R); L=R if side=='right' else L
    for i,y in enumerate(ys):
        xs=np.where(M[y])[0]; t=((xs-xs[0])/max(1,len(xs)-1))[:,None]; O[y,xs]=L[i]*(1-t)+R[i]*t
    n=np.asarray(Image.fromarray((r.random(A.shape[:2])*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))).astype(float); O+=((n-127)*.10)[...,None]*M[...,None]
    w=(np.asarray(m.filter(ImageFilter.GaussianBlur(.8))).astype(float)/255)[...,None]; A=A*(1-w)+O*w
fill([(632,140),(868,116),(908,662),(670,636)],'both'); fill([(147,260),(239,246),(279,640),(148,634),(128,420),(147,330)],'right')
Image.fromarray(np.clip(A,0,255).astype('uint8')).save('edited/fury-sherman.png')
