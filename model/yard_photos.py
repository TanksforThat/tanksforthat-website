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
if __name__=='__main__': photos()
