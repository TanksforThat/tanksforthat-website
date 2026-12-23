"""Top-down lane tiles made from the owner's own photos: rectify the foreground, flatten light, quilt into a seamless strip."""
import numpy as np
from PIL import Image, ImageFilter
U='/home/user/tanksforthat-website/work/uploads/'; O='/home/user/tanksforthat-website/work/gr/'
import os; os.makedirs(O,exist_ok=True)
PX=201; W,H=704,1408
def rect(f,yh,fl,hc,x0,x1,d0,d1):
    a=np.asarray(Image.open(U+f).convert('RGB'),'f4'); h,w,_=a.shape; X=np.arange(x0,x1,1/PX); D=np.arange(d1,d0,-1/PX); XX,DD=np.meshgrid(X,D); u=XX*fl/DD+w/2; v=yh+hc*fl/DD; ok=(u>1)&(u<w-2)&(v<h-2); u=np.clip(u,0,w-2);v=np.clip(v,0,h-2); i=u.astype(int);j=v.astype(int);fu=(u-i)[...,None];fv=(v-j)[...,None]
    return (a[j,i]*(1-fu)+a[j,i+1]*fu)*(1-fv)+(a[j+1,i]*(1-fu)+a[j+1,i+1]*fu)*fv,ok
def flat(a,k,s): 
    im=Image.fromarray(a.clip(0,255).astype('u1')); b=np.asarray(im.filter(ImageFilter.GaussianBlur(k)),'f4'); m=a.mean((0,1)); return a-(b-m)*s
def quilt(src,seed,P=230,V=80,mir=True):
    r=np.random.default_rng(seed); src=[a for q in src for a in((q,q[:,::-1]) if mir else (q,))]; out=np.zeros((H+V+P,W+2*P,3),'f4'); st=P-V; ny=round(H/st); st_y=H/ny; nx=int(np.ceil((W+V)/st))
    for y in range(ny+1):
        for x in range(nx):
            Y,X=int(round(y*st_y)),x*st; cand=[]
            tgt=out[Y:Y+P,X:X+P].copy()
            if y==ny: p=out[0:P,X:X+P].copy()                      # close the loop so the strip repeats
            else:
                for _ in range(200):
                    s=src[r.integers(2)]; a,b=r.integers(s.shape[0]-P),r.integers(s.shape[1]-P); q=s[a:a+P,b:b+P]; e=0
                    if y: e+=((q[:V]-tgt[:V])**2).mean()
                    if x: e+=((q[:,:V]-tgt[:,:V])**2).mean()
                    cand.append((e,len(cand),q))
                cand.sort(key=lambda c:c[:2]); p=cand[r.integers(8)][2].copy()   # vary the pick so tufts do not repeat
            m=np.ones((P,P),'f4')
            def cut(E):
                C=E.copy()
                for i in range(1,len(C)): l=np.pad(C[i-1],1,constant_values=1e12); C[i]+=np.minimum(np.minimum(l[:-2],l[1:-1]),l[2:])
                k=[int(C[-1].argmin())]
                for i in range(len(C)-2,-1,-1): a=max(0,k[-1]-1); k.append(a+int(C[i][a:k[-1]+2].argmin()))
                return k[::-1]
            if x:
                for i,k in enumerate(cut(((p[:,:V]-tgt[:,:V])**2).sum(-1))): m[i,:V]=np.minimum(m[i,:V],np.clip((np.arange(V)-k)/5+.5,0,1))
            if y:
                for i,k in enumerate(cut(((p[:V]-tgt[:V])**2).sum(-1).T)): m[:V,i]=np.minimum(m[:V,i],np.clip((np.arange(V)-k)/5+.5,0,1))
            out[Y:Y+P,X:X+P]=tgt*(1-m[...,None])+p*m[...,None]
    t=out[:H,:W].copy(); t[:V]=out[H:H+V,:W]; return t

def load(names,box,sc):
    out=[]
    for n in names:
        im=Image.open('/home/user/tanksforthat-website/work/dr/'+n+'.png').convert('RGB').crop(box); im=im.resize((int(im.width*sc),int(im.height*sc)),3).filter(ImageFilter.UnsharpMask(1.4,70,2)); out.append(flat(np.asarray(im,'f4'),70,.8))
    m=np.mean([a.mean((0,1)) for a in out],0); return [a-a.mean((0,1))+m for a in out]
def job(k):
    if k=='mud': f=load(['c11','c12','c13','c14','c15','c17','c18','c19'],(60,150,700,440),1.15); m=quilt(f,1)
    else: f=load(['a20','a21','b20','b21','b11'] [:4],(30,120,690,470),1.15); m=quilt(f,2,mir=False)
    g=m.mean((0,1)); m=(m-g)*1.12+g; Image.fromarray(m.clip(0,255).astype('u1')).save(O+k+'_real.png')
from multiprocessing import Pool
if __name__=='__main__': Pool(2).map(job,['mud','grass'])
