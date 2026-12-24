"""Scroll films kept as single frames, for tkSequence. hero_pack.py NAME CLIP -> site/<folder>/{d,m}/00.webp...
Real frames only, none blended. `per` frames to a file, in the coarse-to-fine order tkSequence asks for them. Each file is an ordinary
animated WebP, so any host serves it; tkSequence cuts the frames out of it.
hero: HERO_N and HERO_PER in ui.js must match, and 001.webp in each folder is the still behind the film. The others: ST_FILM in story.js."""
import sys,os,io,struct,subprocess,glob
from multiprocessing import Pool
from PIL import Image
# name: frames, per file, first frame and step in the clip, sizes: crop box, size, quality
FILMS={'hero':(280,10,3,2,{'d':((0,0,1920,1080),(1920,1080),64),'m':((80,0,1520,1080),(1200,900),62)}),
 'roll':(240,20,285,1,{'d':((240,0,1680,1080),(1024,768),34),'m':((240,0,1680,1080),(700,525),34)}),        # IMG_1904, the 1080p copy: a Gvozdika pulls away
 'team':(300,20,121,1,{'d':((100,60,980,720),(880,660),62),'m':((100,60,980,720),(760,570),56)}),            # the 360 camera on the field; the crop leaves its mark out
 'drone':(216,20,1313,2,{'d':((160,0,1120,720),(960,720),60),'m':((160,0,1120,720),(760,570),54)}),          # DJI 0026: low along the track, past an Abbot
 'tiger':(216,20,1,1,{'d':((120,0,840,540),(720,540),66),'m':((120,0,840,540),(720,540),56)}),               # site/images/tiger.mp4
 'mud':(120,20,1,1,{'d':((107,0,1173,800),(1066,800),62),'m':((107,0,1173,800),(760,570),56)})}              # site/images/drive.mp4: the FV432
NAME=sys.argv[1];N,PER,FIRST,STEP,KIND=FILMS[NAME]
OUT=f'/home/user/tanksforthat-website/site/{NAME}/';RAW=f'/home/user/tanksforthat-website/work/packs/{NAME}/'
def order():
    o=[]
    for s in(16,8,4,2,1):o+=[i for i in range(0,N,s) if i not in o]
    return o
def u24(v):return struct.pack('<I',v)[:3]
def chunk(k,b):return k+struct.pack('<I',len(b))+b+(b'\0' if len(b)&1 else b'')
def frame(a):
    k,i=a;box,size,q=KIND[k];im=Image.open(f'{RAW}{i+1:04d}.png').convert('RGB').crop(box)
    if im.size!=size:im=im.resize(size,Image.LANCZOS)
    f=io.BytesIO();im.save(f,'WEBP',quality=q,method=6);b=f.getvalue();assert b[12:16]==b'VP8 ',b[12:16]
    return b[12:]
if __name__=='__main__':
    os.makedirs(RAW,exist_ok=True)
    if len(glob.glob(RAW+'*.png'))<N:subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-vf',f"select='between(n,{FIRST-1},{FIRST-2+N*STEP})*not(mod(n-{FIRST-1},{STEP}))'",'-fps_mode','passthrough','-compression_level','1',RAW+'%04d.png'],check=True)
    O=order()
    if NAME!='hero':k='m';box,size,_=KIND[k];os.makedirs(OUT,exist_ok=True);Image.open(RAW+'0001.png').convert('RGB').crop(box).resize(size,Image.LANCZOS).save(OUT+'still.webp',quality=70,method=6)   # behind the film while it loads
    for k,(box,(w,h),q) in KIND.items():
        os.makedirs(OUT+k,exist_ok=True)
        with Pool(4) as p:fr=p.map(frame,[(k,i) for i in O],8)
        for f in glob.glob(f'{OUT}{k}/*.webp'):
            if not f.endswith('/001.webp'):os.remove(f)
        tot=0
        for j in range(0,N,PER):
            b=chunk(b'VP8X',b'\x02\0\0\0'+u24(w-1)+u24(h-1))+chunk(b'ANIM',b'\0\0\0\xff\0\0')
            for c in fr[j:j+PER]:b+=chunk(b'ANMF',u24(0)+u24(0)+u24(w-1)+u24(h-1)+u24(33)+b'\x02'+c)
            b=b'RIFF'+struct.pack('<I',len(b)+4)+b'WEBP'+b;tot+=len(b);open(f'{OUT}{k}/{j//PER:02d}.webp','wb').write(b)
        print(k,round(tot/1e6,1),'MB')
