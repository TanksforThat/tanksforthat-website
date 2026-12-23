"""Owner's drone footage -> site media.
  orbit/NN.webp : the film Chieftain circled by the drone (fleet feature card, scrubbed by scroll)
  images/car-pile.jpeg, images/yard-top-down.jpeg : two gallery stills from the yard flight
Frames are re-encoded from pixels, so no container metadata survives. The DJI overlay sits in the
sky above the band that is kept."""
import os, subprocess, sys, tempfile
from PIL import Image, ImageFilter
U='/home/user/tanksforthat-website/work/uploads/'
SITE='/home/user/tanksforthat-website/site/'
CHIEF=U+'14cde31f-1792266841424.mp4'
YARD=U+'65fa91dd-dji_export_20230407_201448_1680894888260_editor.mp4'
N=96; T0,T1=1.9,15.3; BAND=(0,370,720,850)          # 720 x 480 of the 720 x 1280 clip, 3:2
SIZE=(960,640)
STILLS={'car-pile':(YARD,52.2),'yard-top-down':(YARD,63.8)}
KEY={'car-pile':'carPile','yard-top-down':'yardTopDown'}

def grab(src,t):
    with tempfile.TemporaryDirectory() as d:
        p=os.path.join(d,'f.png')
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.3f}','-i',src,'-frames:v','1',p],check=True)
        a=Image.open(p).convert('RGB'); return Image.frombytes('RGB',a.size,a.tobytes())

def film():
    """96 frames, six to a sheet (3 x 2) plus a small stand-in grid: ORBIT in ui.js must match."""
    from sheets import pack, proxy
    os.makedirs(f'{SITE}orbit',exist_ok=True); F=[]
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{T0:.3f}','-t',f'{T1-T0:.3f}','-i',CHIEF,'-vf',f'fps={N/(T1-T0):.6f}',d+'/%03d.png'],check=True)
        for i in range(N):
            p=f'{d}/{i+1:03d}.png'; a=Image.open(p if os.path.exists(p) else f'{d}/{len(os.listdir(d)):03d}.png').convert('RGB').crop(BAND); F.append(a.resize(SIZE,Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.1,percent=65,threshold=2)))
    tot=pack(F,lambda s:f'{SITE}orbit/{s:02d}.webp',6,3,68); lo=proxy(F,f'{SITE}orbit/lo.webp',(180,120),12,58); print('orbit',N,'frames',tot//1024,'KB; proxy',lo//1024,'KB')

def stills():
    for n,(src,t) in STILLS.items():
        a=grab(src,t).filter(ImageFilter.UnsharpMask(radius=0.8,percent=40,threshold=2))
        p=f'{SITE}images/{n}.jpeg'; a.save(p,quality=86,optimize=True,progressive=True)
        print(n,a.size,os.path.getsize(p)//1024,'KB')

def apply(s):
    """Add the two stills to the bundle's image map (no large variants exist, so they stay out of the -lg list)."""
    a='fleetYard:`${Qt}/fleet-yard.jpeg`,'; assert s.count(a)==1,s.count(a)
    return s.replace(a,a+''.join(f'{KEY[n]}:`${{Qt}}/{n}.jpeg`,' for n in STILLS))

if __name__=='__main__':
    w=sys.argv[1:] or ['film','stills']
    if 'film' in w: film()
    if 'stills' in w: stills()
