"""The Kettenkrad picture used on tiles, cards and the form: one still from the turntable model, 4:3 -> edited/kettenkrad.png
usage: python3 kett_still.py OUT.png [frame] [samples] [WxH]"""
import sys, os
import numpy as np
from PIL import Image
import turn_kett as T, bpy
out=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 3; spp=int(sys.argv[3]) if len(sys.argv)>3 else 64; W,H=(int(x) for x in (sys.argv[4] if len(sys.argv)>4 else '2000x1500').split('x'))
T.DIST=6.9; T.AIM=.40; T.POOL=(62,57,49)
e=T.setup(spp,4,(W,H)); S=bpy.context.scene; e.rotation_euler=(0,0,np.radians(45-360*n/T.N)); f=[]
for v in S.view_layers: 
    for k in S.view_layers: k.use=k==v
    S.render.resolution_percentage=100 if v.name=='vehicle' else 40; p=f'{out}.{v.name}.png'; S.render.filepath=p; bpy.ops.render.render(write_still=True); f.append(p)
try: T.comp(*f,out)
except AssertionError: pass      # only the scroll film needs its edge to be the exact page colour
[os.remove(p) for p in f]; print(Image.open(out).size)
