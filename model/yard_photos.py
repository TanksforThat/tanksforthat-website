"""The owner's Chieftain-in-the-field, yard and drone photos -> edited/*.png (photos.py turns those into the site's sizes),
and the two silent clips at the top of the Tank Tours and Team Building pages.
Crops leave out plates and passers-by where they can; the one legible number plate is painted blank."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
U='/home/user/tanksforthat-website/work/uploads/'; H=os.path.dirname(os.path.abspath(__file__))+'/edited/'; S=os.path.dirname(H[:-1])+'/../site/images/'
CROP={'chieftain-field':('1f0800bc',(170,330,2000,1500)),'chieftain-grass':('af48314c',(90,280,1960,1440)),'yard-landrovers':('d3bb493e',(0,640,1480,1500)),
      'yard-autumn':('fb0f75ec',(0,560,828,1420)),'yard-rows':('e520291c',(0,372,920,1500))}
SEEN={'chieftain-field':2000,'chieftain-grass':2000,'yard-landrovers':1500,'yard-autumn':828,'yard-rows':920}   # width the boxes were measured at
PLATE={'yard-landrovers':[(495,999),(565,997),(566,1017),(496,1019)]}
def photos():
    for n,(f,b) in CROP.items():
        a=ImageOps.exif_transpose(Image.open(f'{U}{f}-image.jpg')).convert('RGB'); k=a.width/SEEN[n]
        if n in PLATE:
            m=Image.new('L',a.size,0); ImageDraw.Draw(m).polygon([(x*k,y*k) for x,y in PLATE[n]],fill=255); a.paste((206,208,206),(0,0),m.filter(ImageFilter.GaussianBlur(1)))
        a=a.crop(tuple(round(v*k) for v in b)); a.thumbnail((2000,2000),3); a=Image.frombytes('RGB',a.size,a.tobytes())
        if n=='yard-landrovers': a=ImageEnhance.Contrast(ImageEnhance.Brightness(a).enhance(1.06)).enhance(1.05)
        a.save(H+n+'.png'); print(n,a.size)
CLIP={'tour':('489007f0-DJI_20250525141338_0026_D.mp4',21.9,7.2,'scale=960:540'),'gvozdika-drive':('606e5bb2-IMG_1904.mov',15.4,6.8,'scale=1280:720,crop=1152:648:0:60,scale=960:540')}
def clips():
    for n,(f,t,d,v) in CLIP.items():
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-t',str(d),'-i',U+f,'-an','-map_metadata','-1','-vf',v+',fps=30,format=yuv420p','-c:v','libx264','-preset','slow','-crf','27','-movflags','+faststart',S+n+'.mp4'],check=True)
        subprocess.run(['ffmpeg','-v','error','-y','-i',S+n+'.mp4','-frames:v','1',H+'_p.png'],check=True); Image.open(H+'_p.png').save(S+n+'.webp',quality=80,method=6); os.remove(H+'_p.png'); print(n,os.path.getsize(S+n+'.mp4')//1024,'KB')
if __name__=='__main__': photos(); clips()
