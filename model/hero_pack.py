"""Top film: hero_pack.py <owner's 60 fps clip> -> site/hero/{d,m}/00.webp... Real frames only, every second one of the clip, none blended.
Ten frames to a file, in the coarse-to-fine order tkSequence asks for them. Each file is an ordinary animated WebP, so any host serves it;
tkSequence cuts the frames out of it. HERO_N and HERO_PER in ui.js must match. 001.webp in each folder is the still behind the film."""
import sys,os,io,struct,subprocess,glob
from multiprocessing import Pool
from PIL import Image
N,PER,FIRST,STEP=280,10,3,2
OUT='/home/user/tanksforthat-website/site/hero/';RAW='/home/user/tanksforthat-website/work/crush/full/'
KIND={'d':((0,0,1920,1080),(1920,1080),64),'m':((80,0,1520,1080),(1200,900),62)}
def order():
    o=[]
    for s in(16,8,4,2,1):o+=[i for i in range(0,N,s) if i not in o]
    return o
def u24(v):return struct.pack('<I',v)[:3]
def chunk(k,b):return k+struct.pack('<I',len(b))+b+(b'\0' if len(b)&1 else b'')
def frame(a):
    k,i=a;box,size,q=KIND[k];im=Image.open(f'{RAW}{FIRST+i*STEP:03d}.png').convert('RGB').crop(box)
    if im.size!=size:im=im.resize(size,Image.LANCZOS)
    f=io.BytesIO();im.save(f,'WEBP',quality=q,method=6);b=f.getvalue();assert b[12:16]==b'VP8 ',b[12:16]
    return b[12:]
if __name__=='__main__':
    os.makedirs(RAW,exist_ok=True)
    if len(glob.glob(RAW+'*.png'))<N*STEP:subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-fps_mode','passthrough','-frames:v',str(FIRST+N*STEP),'-compression_level','1',RAW+'%03d.png'],check=True)
    O=order()
    for k,(box,(w,h),q) in KIND.items():
        with Pool(4) as p:fr=p.map(frame,[(k,i) for i in O],8)
        for f in glob.glob(f'{OUT}{k}/*.webp'):
            if not f.endswith('/001.webp'):os.remove(f)
        tot=0
        for j in range(0,N,PER):
            b=chunk(b'VP8X',b'\x02\0\0\0'+u24(w-1)+u24(h-1))+chunk(b'ANIM',b'\0\0\0\xff\0\0')
            for c in fr[j:j+PER]:b+=chunk(b'ANMF',u24(0)+u24(0)+u24(w-1)+u24(h-1)+u24(33)+b'\x02'+c)
            b=b'RIFF'+struct.pack('<I',len(b)+4)+b'WEBP'+b;tot+=len(b);open(f'{OUT}{k}/{j//PER:02d}.webp','wb').write(b)
        print(k,round(tot/1e6,1),'MB')
