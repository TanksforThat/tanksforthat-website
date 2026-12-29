"""Chieftain sprites for the drive: graded like the Abbot sprites, with ground and turret shadows derived from the alpha."""
import numpy as np, os
from PIL import Image, ImageFilter, ImageEnhance
O='/home/user/tanksforthat-website/work/'; T='/home/user/tanksforthat-website/site/tank/'
def save(im,n,q=84): im.save(T+n+'.webp',quality=min(95,q+6 if q>80 else q),method=6,alpha_quality=92); print(n,im.size,os.path.getsize(T+n+'.webp')//1024,'KB')
def cast(src,n,w,k=.52):
    """a ground shadow picture from a shadow-catcher render (sprites*.py cast): black, alpha = how much sun the ground loses there"""
    c=np.asarray(Image.open(O+'spr/'+src),'f4')[...,3]; z=np.zeros(c.shape+(4,),'u1'); z[...,:3]=(14,13,11); z[...,3]=np.clip(c*k,0,255); save(Image.fromarray(z).resize((w,round(w*c.shape[0]/c.shape[1])),Image.LANCZOS),n,60)
def small(im,n,k=.4):
    """the copy phones get (TK_SMALL in stage.js): two fifths the size (half for the narrower ones), with edges and shadows pushed first, because a phone shows the vehicle about 70 px wide and fine detail turns to mush there"""
    al=im.getchannel('A'); o=ImageEnhance.Contrast(im.convert('RGB')).enhance(1.12).filter(ImageFilter.UnsharpMask(4,70,2)); o=o.convert('RGBA'); o.putalpha(al)
    w=round(im.width*k); o=o.resize((w,round(im.height*k)),Image.LANCZOS); al=o.getchannel('A'); o=o.convert('RGB').filter(ImageFilter.UnsharpMask(.8,50,1)).convert('RGBA'); o.putalpha(al); save(o,n+'-s',82)
def ds(im):
    """renders made at TF_SS times the size come back down here, which is what makes edges and small parts clean"""
    k=int(os.environ.get('TF_SS','1')); return im if k==1 else im.resize((im.width//k,im.height//k),Image.LANCZOS)
def grade(a,sat,gam,mul):
    p=np.asarray(a,'f4').copy(); c=(p[...,:3]/255)**gam*mul; l=c.mean(-1,keepdims=True); p[...,:3]=np.clip(l+(c-l)*sat,0,1)*255; o=Image.fromarray(p.astype('u1')); al=o.getchannel('A'); o=o.convert('RGB').filter(ImageFilter.UnsharpMask(14,22,0)).filter(ImageFilter.UnsharpMask(1.2,70,2)).convert('RGBA'); o.putalpha(al); return o   # sharpened a little: the page shows these several times smaller
def duck(a):
    """blue-grey pulled toward the grey-green of the real bodywork (see images/chieftain.jpeg); browns and blacks hardly move"""
    p=np.asarray(a,'f4').copy(); d=np.clip(p[...,2]-p[...,0],0,None); p[...,2]-=.55*d; p[...,1]+=.10*d; p[...,0]+=.06*d; p[...,:3]=np.clip(p[...,:3],0,255); return Image.fromarray(p.astype('u1'))
def shadow(a,q):
    """a vehicle's shadow from its outline: 'hull' on the ground, 'turret' on the hull. Contact: tight and dark. Cast: the outline moved down and a little right, softer and lighter."""
    al=a.getchannel('A'); W=a.size[0]; hull=q=='hull'
    con=np.asarray(al.filter(ImageFilter.GaussianBlur(W/240 if hull else W/300)),'f4')*(.80 if hull else .58)
    dx,dy=(round(W*.03),round(W*.075)) if hull else (round(W*.012),round(W*.03)); c=Image.new('L',a.size,0); c.paste(al,(dx,dy)); cast=np.asarray(c.filter(ImageFilter.GaussianBlur(W/110 if hull else W/200)),'f4')*(.50 if hull else .36)
    z=Image.new('RGBA',a.size,(4,4,2,0)); z.putalpha(Image.fromarray(np.clip(np.maximum(con,cast),0,255).astype('u1'))); return z
def rows(a):
    al=np.asarray(a.getchannel('A')); ys=np.where(al.max(1)>24)[0]; xs=np.where(al.max(0)>24)[0]; return ys[0]/al.shape[0],(ys[-1]+1)/al.shape[0],xs[0]/al.shape[1],(xs[-1]+1)/al.shape[1]
if __name__=="__main__":
  for q in("hull","turret"):
      a=duck(grade(ds(Image.open(O+f'spr/chief-{q}.png').convert('RGBA')),.62,1.24,.97)); save(a,f'chief-{q}',86); small(a,f'chief-{q}'); print(' ',q,'top %.4f bottom %.4f left %.4f right %.4f'%rows(a))
      z=shadow(a,q)
      save(z.resize((300,848)),'chief-turret-shadow',60) if q=='turret' else cast('chief-cast.png','chief-shadow',420)
  for n in('tank-hull-clean','tank-turret-clean'):
      a=Image.open(T+n+'.webp').convert('RGBA'); print(n,a.size,'top %.4f bottom %.4f left %.4f right %.4f'%rows(a))
