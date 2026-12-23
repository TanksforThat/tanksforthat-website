"""Chieftain sprites for the drive: graded like the Abbot sprites, with ground and turret shadows derived from the alpha."""
import numpy as np, os
from PIL import Image, ImageFilter
O='/home/user/tanksforthat-website/work/'; T='/home/user/tanksforthat-website/site/tank/'
def save(im,n,q=84): im.save(T+n+'.webp',quality=q,method=6,alpha_quality=90); print(n,im.size,os.path.getsize(T+n+'.webp')//1024,'KB')
def grade(a,sat,gam,mul):
    p=np.asarray(a,'f4').copy(); c=(p[...,:3]/255)**gam*mul; l=c.mean(-1,keepdims=True); p[...,:3]=np.clip(l+(c-l)*sat,0,1)*255; return Image.fromarray(p.astype('u1'))
def rows(a):
    al=np.asarray(a.getchannel('A')); ys=np.where(al.max(1)>24)[0]; xs=np.where(al.max(0)>24)[0]; return ys[0]/al.shape[0],(ys[-1]+1)/al.shape[0],xs[0]/al.shape[1],(xs[-1]+1)/al.shape[1]
if __name__=="__main__":
  for q in("hull","turret"):
      a=grade(Image.open(O+f'spr/chief-{q}.png').convert('RGBA'),1.0,1.24,.97); save(a,f'chief-{q}',86); print(' ',q,'top %.4f bottom %.4f left %.4f right %.4f'%rows(a))
      al=a.getchannel('A').filter(ImageFilter.GaussianBlur(10 if q=='hull' else 6)).point(lambda v:int(v*(.82 if q=='hull' else .72))); z=Image.new('RGBA',a.size,(4,4,2,0)); z.putalpha(al)
      save(z.resize((300,848)),'chief-shadow' if q=='hull' else 'chief-turret-shadow',60)
  for n in('tank-hull-clean','tank-turret-clean'):
      a=Image.open(T+n+'.webp').convert('RGBA'); print(n,a.size,'top %.4f bottom %.4f left %.4f right %.4f'%rows(a))
