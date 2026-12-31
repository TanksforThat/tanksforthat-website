"""Track ruts pressed into the ground behind every tracked vehicle: site/tank/track-marks.webp, one weave period (6 tank widths long).
Built as a height map and lit by the sprites' sun (low, from the upper left), so the ruts read as pressed in: a trough with the pads' prints in it,
churned soil pushed up along both edges, and clods thrown clear. It is a see-through picture of shade and highlight only, so the same one works on
grass, mud, cobbles and tarmac (TK_GROUND.mark in stage.js sets how strongly each ground takes it). Gauge and track width are from the drawing."""
import numpy as np, os
from PIL import Image, ImageFilter
T='/home/user/tanksforthat-website/site/tank/'; rng=np.random.default_rng(11)
W,H=320,1920
def noise(n_oct=5,base=4,p=.55):
    a=np.zeros((H,W),'f4'); amp=1; tot=0
    for k in range(n_oct):
        g=rng.random((base*2**k*6+1,base*2**k+1)).astype('f4'); g[-1]=g[0]      # wraps top to bottom, so the period tiles
        a+=amp*np.asarray(Image.fromarray(g).resize((W,H),Image.BICUBIC)); tot+=amp; amp*=p
    return a/tot
yy=np.arange(H)[:,None]; xs=.035*W*np.sin(2*np.pi*yy/H); X=np.arange(W)[None]-(W/2+xs)
N=165; pitch=H/N; ph=(yy%pitch)/pitch
n1,n2,n3,n4=noise(),noise(6,6),noise(4,12),noise(3,26); n4=(n4-n4.min())/np.ptp(n4); n1=(n1-n1.min())/np.ptp(n1); n2=(n2-n2.min())/np.ptp(n2); n3=(n3-n3.min())/np.ptp(n3)
h=np.zeros((H,W),'f4'); wet=np.zeros((H,W),'f4'); soil=np.zeros((H,W),'f4')
for s in(-1,1):
    u=(X-s*.3397*W)/(.0524*W)+(n2-.5)*.22                    # 1 at the track's edge; the edge wanders a little
    a=np.abs(u)
    trough=np.clip((1.05-a)*5,0,1)                            # pressed flat
    pad=trough*((ph<.5)&(np.abs(a-.52)<.36))                  # the two pads of each link bite deeper
    gut=np.clip((.11-a)*12,0,1)                               # the horn groove down the middle
    berm=np.exp(-((a-1.3)/.22)**2)*np.clip(n1*2.2-.5,0,1.4)*np.clip(n4*3.2-.9,0,1.5)   # soil squeezed out along both edges, broken up
    spill=np.exp(-((a-2.0)/.7)**2)*np.clip(n4*5-3.1,0,1)*np.clip(n3*2.4-.6,0,1)      # clods thrown clear
    h+=-.9*trough*(.75+.25*n2)-.5*pad+.35*gut*trough+1.15*berm+.8*spill
    wet=np.maximum(wet,trough*(.5+.5*n1))
    soil=np.maximum(soil,np.maximum(trough*(.7+.3*n2),np.clip(berm*1.3+spill*1.6,0,1)))
kern=np.array([.18,.64,.18],'f4'); hb=sum(k*np.roll(h,i-1,0) for i,k in enumerate(kern)); hb=sum(k*np.roll(hb,i-1,1) for i,k in enumerate(kern))   # a light blur, wrapped
gy,gx=np.gradient(np.concatenate([hb[-2:],hb,hb[:2]]))        # wrapped, so shading tiles too
gy,gx=gy[2:-2],gx[2:-2]
lit=(gx*.72+gy*.69)*2.1                                       # sun from the upper left: slopes facing it go light, the others dark
dark=np.clip(-lit,0,1)*.85+wet*.34; light=np.clip(lit,0,1)*.6
al=np.clip(np.maximum(dark,light),0,1); k=light>dark
out=np.zeros((H,W,4),'f4'); out[...,0]=np.where(k,226,14); out[...,1]=np.where(k,208,10); out[...,2]=np.where(k,176,7); out[...,3]=al*255
Image.fromarray(out.astype('u1')).save(T+'track-marks.webp',quality=80,method=6,alpha_quality=92); print('track-marks',(W,H),os.path.getsize(T+'track-marks.webp')//1024,'KB')
# on grass the tracks cut through to bare earth: a second picture of soil only, laid under the shading (TK_GROUND.soil in stage.js says which grounds get it)
tone=.75+.5*n4; so=np.zeros((H,W,4),'f4'); so[...,0]=np.clip(74*tone,0,255); so[...,1]=np.clip(52*tone,0,255); so[...,2]=np.clip(33*tone,0,255); so[...,3]=np.clip(soil,0,1)*235
Image.fromarray(so.astype('u1')).save(T+'track-soil.webp',quality=70,method=6,alpha_quality=85); print('track-soil',os.path.getsize(T+'track-soil.webp')//1024,'KB')
