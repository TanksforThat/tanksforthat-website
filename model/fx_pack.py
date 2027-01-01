"""Packs the effect renders for the road: the looping mud film (mud_spray.py) and the light passes (`lights` mode of sprites_tactica.py / sprites_chief.py).
  mud-spray.webp: 24 frames, 6 across and 4 down (TK_MUD in stage.js must match)
  tac-light-a/b.webp, chief-light-muzzle.webp, chief-light-l/r.webp: the vehicle lit by one light only, laid over the sprite with `plus-lighter` and faded in by the page"""
import os
from PIL import Image
W='/home/user/tanksforthat-website/work/'; T='/home/user/tanksforthat-website/site/tank/'
def save(im,n,q): im.save(T+n+'.webp',quality=q,method=6,alpha_quality=80); print(n,im.size,os.path.getsize(T+n+'.webp')//1024,'KB')
C=(220,250); N=24; sheet=Image.new('RGBA',(C[0]*6,C[1]*4),(0,0,0,0))
for i in range(N): sheet.paste(Image.open(f'{W}mud/f{i:02d}.png').convert('RGBA').resize(C,Image.LANCZOS),(i%6*C[0],i//6*C[1]))
save(sheet,'mud-spray',72)
for n,size in(('tac-light-a',(420,915)),('tac-light-b',(420,915)),('chief-light-muzzle',(600,1695)),('chief-light-l',(600,1695)),('chief-light-r',(600,1695))):
    a=Image.open(f'{W}spr/{n}.png').convert('RGBA'); save(a.resize(size,Image.LANCZOS) if a.size!=size else a,n,70)
