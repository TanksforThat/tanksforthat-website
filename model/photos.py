"""Owner's new photos -> gallery. Re-encoded from pixels so no EXIF/GPS survives."""
import os
from PIL import Image, ImageOps
U='/home/user/tanksforthat-website/work/uploads/'; D='/home/user/tanksforthat-website/site/images/'
P={'sherman-rear':'2ba2e990','bv206':'a32c6e6a','chieftain-yard':'f08153be','tracked-carriers':'002b9572','abbot-gun-view':'e6018eca',
   'wedding-dodge':'b0403ee3','gvozdika':'ebc8bbaa','abbot-field':'d1304788','yard-360':'62259828','bentley':'a0e4de14','kettenkrad':'7a8604bf',
   'gvozdika-melisa':'','gvozdika-pair':'','fv432-mud':'','tank-limo-side':'','gvozdika-project':'','centurion-shed':'','tiger-replica':'','fury-sherman':'','stormer':'',
   'chieftain-field':'','chieftain-grass':'','yard-landrovers':'','yard-autumn':'','yard-rows':'','tank-driving':''}   # no upload id: in edited/ only
KEY={'sherman-rear':'shermanRear','bv206':'bv206','chieftain-yard':'chieftainYard','tracked-carriers':'trackedCarriers','abbot-gun-view':'abbotGunView',
     'wedding-dodge':'weddingDodge','gvozdika':'gvozdika','abbot-field':'abbotField','yard-360':'yard360','bentley':'bentley','kettenkrad':'kettenkrad',
     'gvozdika-melisa':'gvozdikaMelisa','gvozdika-pair':'gvozdikaPair','fv432-mud':'fv432Mud','tank-limo-side':'tankLimoSide','gvozdika-project':'gvozdikaProject','centurion-shed':'centurionShed','tiger-replica':'tigerReplica','fury-sherman':'furySherman','stormer':'stormer',
     'chieftain-field':'chieftainField','chieftain-grass':'chieftainGrass','yard-landrovers':'yardLandrovers','yard-autumn':'yardAutumn','yard-rows':'yardRows','tank-driving':'tankDriving'}
# number plates are painted blank before anything is written (polygon over the characters, in source pixels)
PLATE={'bentley':[(262,904),(297,910),(300,930),(298,958),(289,963),(265,953)]}
E=os.path.dirname(os.path.abspath(__file__))+'/edited/'   # finished edits (tone pass) replace the upload as the source
def source(n,f):
    from PIL import ImageFilter
    if os.path.exists(E+n+'.png'): return Image.open(E+n+'.png').convert('RGB')
    a=ImageOps.exif_transpose(Image.open(U+f+'-image.jpg')).convert('RGB')
    if n in PLATE:
        import numpy as np; from PIL import ImageDraw
        m=Image.new('L',a.size,0); ImageDraw.Draw(m).polygon(PLATE[n],fill=255); px=np.asarray(a)[np.asarray(m)>0].astype(float); lum=px.sum(1)
        col=tuple(int(v) for v in np.median(px[lum>=np.percentile(lum,70)],0)); a.paste(Image.new('RGB',a.size,col),(0,0),m.filter(ImageFilter.GaussianBlur(1.2)))
    return a
def make(only=None):
    for n,f in P.items():
        if only and n not in only: continue
        a=source(n,f); a=Image.frombytes('RGB',a.size,a.tobytes())
        b=a.copy(); b.thumbnail((1280,1280),3); b.save(D+n+'.jpeg',quality=84,optimize=True,progressive=True)
        b=a.copy(); b.thumbnail((2000,2000),3); b.save(D+n+'-lg.webp',quality=82,method=6)
        print(n,os.path.getsize(D+n+'.jpeg')//1024,os.path.getsize(D+n+'-lg.webp')//1024,'KB')
def apply(s):
    def r(s,a,b): assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
    s=r(s,'fleetYard:`${Qt}/fleet-yard.jpeg`}','fleetYard:`${Qt}/fleet-yard.jpeg`,'+','.join(f'{KEY[n]}:`${{Qt}}/{n}.jpeg`' for n in P)+'}')
    s=r(s,'|sherman-tanks|','|sherman-tanks|'+'|'.join(P)+'|')
    return r(s,'Fe.sasJeep,Fe.fleetAerial,Fe.blackFv432]','Fe.sasJeep,Fe.fleetAerial,Fe.blackFv432,'+','.join('Fe.'+k for k in KEY.values())+']')
if __name__=='__main__':
    import sys; make(sys.argv[1:] or None)
