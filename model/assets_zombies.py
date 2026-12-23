"""Packs the zombie renders into one sheet: 8 columns; each zombie has a walking row and a falling row. ZED in stage.js must match."""
from PIL import Image
O='/home/user/tanksforthat-website/work/zed/'; C=224
r=Image.new('RGBA',(C*8,C*8),(0,0,0,0)); cut=[]
for w in range(4):
    for k in range(16):
        a=Image.open(f'{O}final{w}_{k:02d}.png').convert('RGBA'); al=a.getchannel('A').point(lambda v:0 if v<5 else v); a.putalpha(al)
        W=a.width; e=max(max(al.crop(b).getdata()) for b in((0,0,W,2),(0,W-2,W,W),(0,0,2,W),(W-2,0,W,W))); e>60 and cut.append((w,k,e))
        r.paste(a.resize((C,C),Image.LANCZOS),(k%8*C,(w*2+k//8)*C))
p='/home/user/tanksforthat-website/site/tank/zombies-3d.webp'; r.save(p,quality=82,method=6,alpha_quality=88); import os; print(r.size,os.path.getsize(p)//1024,'KB; touching the cell edge:',cut)
