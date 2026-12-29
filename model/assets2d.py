import numpy as np, glob, os, sys, random
from PIL import Image, ImageFilter, ImageDraw
O='/home/user/tanksforthat-website/work/'; T='/home/user/tanksforthat-website/site/tank/'; rng=np.random.default_rng(7); random.seed(7)
def fbm(n,o=6,p=.55,base=3):
    a=np.zeros((n,n));amp=1;tot=0
    for k in range(o):
        g=rng.random((base*2**k+1,)*2).astype('f4'); a+=amp*np.asarray(Image.fromarray(g).resize((n,n),Image.BICUBIC)); tot+=amp; amp*=p
    return a/tot
from assets_chief import ds
def save(im,n,q=84): im.save(T+n+'.webp',quality=q,method=6,alpha_quality=90); print(n,im.size,os.path.getsize(T+n+'.webp')//1024,'KB')
if 'tanks' not in sys.argv:   # python3 assets2d.py tanks: only the Abbot sprites
    # smoke: 4 lit billows
    at=Image.new('RGBA',(1024,256)); y,x=np.mgrid[-1:1:256j,-1:1:256j]
    for i in range(4):
        n=fbm(256); n=(n-n.min())/(n.max()-n.min()); m=fbm(256,3); r=np.hypot(x,y)+(m-m.mean())*1.1
        a=np.clip((1-r)*1.5,0,1)**1.3*np.clip(n*1.9-.35,0,1); a*=np.clip((1-np.hypot(x,y))*6,0,1)
        d=np.asarray(Image.fromarray((a*255).astype('u1')).filter(ImageFilter.GaussianBlur(5)),'f4')/255; gy,gx=np.gradient(d); li=np.clip(.80+(gx+gy)*14,.45,1)*(.8+.2*n)
        at.paste(Image.fromarray(np.dstack([li*255]*3+[a*255]).astype('u1')),(256*i,0))
    save(at,'smoke',80)
    # track marks: one weave period, 6 tank widths long. gauge/width from the drawing
    W,H=320,1920; yy=np.arange(H); xs=.035*W*np.sin(2*np.pi*yy/H); out=np.zeros((H,W,4),'f4'); N=165; pitch=H/N; wear=np.asarray(Image.fromarray(fbm(512,5).astype('f4')).resize((W,H))); wear=np.concatenate([wear[:H//2],wear[:H//2][::-1]]); wear=(wear-wear.min())/(wear.max()-wear.min())
    X=np.arange(W)[None]-(W/2+xs[:,None]); ph=(yy[:,None]%pitch)/pitch
    for s in(-1,1):
        u=(X-s*.3397*W)/(.0524*W); ins=np.clip((1-np.abs(u))*8,0,1); bar=(ph<.52)&(np.abs(np.abs(u)-.5)<.40); edge=(ph>=.52)&(ph<.68); gut=np.abs(u)<.09
        al=ins*(.34+.42*bar)*(.45+.75*wear); lum=np.where(edge,.62,.05); lum=np.where(gut,.02,lum); al=np.where(edge,ins*.22*wear,al); al=np.where(gut&~edge,ins*.6,al)
        k=al>out[...,3]; out[k,0]=(lum*150)[k]; out[k,1]=(lum*128)[k]; out[k,2]=(lum*96)[k]; out[...,3]=np.maximum(out[...,3],np.clip(al,0,1))
    out[...,3]*=255; save(Image.fromarray(out.astype('u1')),'track-marks',70)
    # rotating-beacon beam: two soft opposed lobes from a hot core
    n=640; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; r=np.hypot(x,y); th=np.arctan2(y,x); lobe=np.exp(-(np.minimum(np.abs(th),np.pi-np.abs(th))/.20)**2)+.35*np.exp(-(np.minimum(np.abs(th),np.pi-np.abs(th))/.5)**2)
    a=np.clip(lobe,0,1)*np.clip(1-r,0,1)**1.6*.95+np.exp(-(r/.07)**2)*.5; hot=np.exp(-(r/.16)**1.5)[...,None]; rgb=np.array([255,26,10])*(1-hot)+np.array([255,150,110])*hot
    save(Image.fromarray(np.dstack([rgb,np.clip(a,0,1)*255]).astype('u1')),'beam',78)
    # headlight pools
    w,h=640,520; y,x=np.mgrid[0:1:h*1j,-1:1:w*1j]; a=0
    for c in(-.10,.17): a=a+np.exp(-((x-c*(1+y*.8))/(.10+.42*y))**2)*np.clip(y/.05,0,1)*np.exp(-(y/.55)**2)*(1-y)*.55
    save(Image.fromarray(np.dstack([np.full((h,w),255),np.full((h,w),238),np.full((h,w),200),np.clip(a,0,1)*255]).astype('u1')),'headlights',75)
    # crushed-car debris field: cubed glass, plastic, trim, fluid stain
    S=900; im=Image.new('RGBA',(S,int(S*.76))); w,h=im.size; st=fbm(512,4); st=np.asarray(Image.fromarray(st.astype('f4')).resize((w,h))); y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; a=np.clip(1.05-np.hypot(x*1.15,y*1.5)+(st-.5)*1.7,0,1)**2*.62; im=Image.fromarray(np.dstack([np.full((h,w),16),np.full((h,w),13),np.full((h,w),10),a*255]).astype('u1')); sh=Image.new('RGBA',im.size); hi=Image.new('RGBA',im.size); ds,dh=ImageDraw.Draw(sh),ImageDraw.Draw(hi)
    for i in range(2100):
        px,py=random.gauss(0,.40),random.gauss(0,.36)
        if abs(px)>.96 or abs(py)>.94: continue
        kind=random.random(); s=random.uniform(1.6,4.2) if kind<.86 else random.uniform(5,20); X_,Y_=(px+1)/2*w,(py+1)/2*h; t=random.random()*6.28
        pts=[(X_+s*random.uniform(.55,1.1)*np.cos(t+j*1.57),Y_+s*random.uniform(.4,1)*np.sin(t+j*1.57)) for j in range(4)]
        c=random.choice([(188,214,216,215),(146,176,178,200),(226,240,240,235),(96,118,120,210)]) if kind<.86 else random.choice([(24,24,26,255),(38,38,40,255),(150,153,156,255),(128,20,16,255),(196,120,30,255),(70,72,74,255)])
        ds.polygon([(a_+s*.35,b_+s*.45) for a_,b_ in pts],fill=(0,0,0,120)); dh.polygon(pts,fill=c); 
        if kind<.3: dh.point((X_-1,Y_-1),fill=(255,255,255,255))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.6))); im.alpha_composite(hi); save(im,'debris',78)
    # props
    C=[Image.open(O+f'props/cam{i}.png') for i in range(13)] if os.path.exists(O+'props/cam12.png') else []
    if C:
        s=Image.new('RGBA',(320*13,320)); [s.paste(c,(320*i,0)) for i,c in enumerate(C)]; save(s,'cine-camera',84)
    for k,nm in((0,'off'),(1,'on')): save(Image.open(O+f'props/beacon{k}.png'),'beacon-'+nm,86)
    save(Image.open(O+'props/gantry.png'),'gantry',86)
# tank sprites, graded to match the finale lighting
ref=None
def grade(a,sat,gam,mul):
    p=np.asarray(a,'f4').copy(); c=(p[...,:3]/255)**gam*mul; l=c.mean(-1,keepdims=True); p[...,:3]=np.clip(l+(c-l)*sat,0,1)*255; o=Image.fromarray(p.astype('u1')); al=o.getchannel('A'); o=o.convert('RGB').filter(ImageFilter.UnsharpMask(14,22,0)).filter(ImageFilter.UnsharpMask(1.2,70,2)).convert('RGBA'); o.putalpha(al); return o   # sharpened a little: the page shows these several times smaller
def amber(a):
    """The render's orange pushed to the golden amber of the real promotional Abbot (hue about 33); greys do not move."""
    p=np.asarray(a,'f4').copy(); d=np.clip(p[...,0]-p[...,2],0,None); p[...,1]+=.20*d; p[...,2]-=.08*d; p[...,:3]=np.clip(p[...,:3],0,255); return Image.fromarray(p.astype('u1'))
# fitted to the film's first frame under the low sun (sprite_light.py, finale.py): only 'fresh' is measured against it (it is the finish at the hand-off); the others are set by eye for the open road
CAST=.66   # how dark the cast shadow is, matched by eye and by number to the film's first frame
G={'orange':(1.12,1.22,.93),'clean':(1.0,1.10,1.02),'mud':(1.02,1.10,.93),'primer':(1.08,1.02,.97),'fresh':(1.0,.90,.88)}
for f in G:
    if not os.path.exists(O+f'spr/turret-{f}.png'): print('not rendered yet:',f); continue
    for q in('hull','turret'):
        a=grade(ds(Image.open(O+f'spr/{q}-{f}.png').convert('RGBA')),*G[f]); a=amber(a) if f=='orange' else a; save(a,f'tank-{q}-{f}',86)
        if f!='fresh': from assets_chief import small; small(a,f'tank-{q}-{f}')   # fresh stays whole: it grows into the hangar film
        if f=='fresh':
            from assets_chief import shadow,cast
            if q=='turret': save(shadow(a,q).resize((360,736)),'turret-shadow',60)
            else: cast('cast-hull.png','tank-shadow',480)   # lighter than the last-stretch one, which has to match the film
            if q=='hull' and os.path.exists(O+'spr/cast.png'):   # the true shadow under the sprite sun (sprites_cast.py), shown over the last stretch so it matches the film's first frame
                c=np.asarray(Image.open(O+'spr/cast.png'),'f4')[...,3]; z=np.zeros(c.shape+(4,),'u1'); z[...,:3]=(14,13,11); z[...,3]=np.clip(c*CAST,0,255); save(Image.fromarray(z).resize((480,737),Image.LANCZOS),'tank-cast',60)
