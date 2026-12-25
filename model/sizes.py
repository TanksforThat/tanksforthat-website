"""Smaller copies of the site's photos, so a small tile is not sent a big file: python3 model/sizes.py name ... (or: all, to remake the ones there are)
Only for photos shown as tiles or cards; one without copies still works, at full size (TF_SM and TF_MID are filled in by build.py).
NAME-640.webp for tiles and NAME-1280.webp for cards and phone screens (kept only where it saves a third or more: the preview holds 512 files), both cut from the largest copy there is. The page picks one by srcSet (tfPic in stage.js)."""
import glob,os,sys
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/../site/images/'
for f in sorted(glob.glob(D+'*.jpeg')):
    n=os.path.basename(f)[:-5]
    if n not in sys.argv[1:] and not (sys.argv[1:]==['all'] and os.path.exists(D+n+'-640.webp')): continue
    small=Image.open(f); big=D+n+'-lg.webp'; a=Image.open(big) if os.path.exists(big) else small
    if abs(a.width/a.height-small.width/small.height)>.01: a=small   # not the same crop
    a=a.convert('RGB')
    for w,q in((640,78),(1280,80)):
        b=a if a.width<=w else a.resize((w,round(a.height*w/a.width)),3); b.save(D+f'{n}-{w}.webp',quality=q,method=6)
    if os.path.getsize(D+n+'-1280.webp')>.66*os.path.getsize(f): os.remove(D+n+'-1280.webp')
    print(n,*(os.path.getsize(D+n+x)//1024 if os.path.exists(D+n+x) else '-' for x in('.jpeg','-640.webp','-1280.webp')),'KB')
