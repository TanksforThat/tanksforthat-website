"""The Abbot's true shadow on the ground under the sprite sun, for the last stretch of the road: the hangar film opens on this same shadow, so the two agree where one hands over to the other.
Twice the sprite's width, one and a half times its height, tank in the middle. Writes work/spr/cast.png (black, alpha = shadow)."""
from render import *
import sys
O='/home/user/tanksforthat-website/work/spr/'
for a in AER: a.hide_render=True
from sprite_light import relight; relight(S,SUN,bg)
cam.type='ORTHO'; cam.ortho_scale=982/149.3*2210/1473; CAM.location=(0,0,20); CAM.rotation_euler=(0,0,0)
finish('fresh')
for k in COL:
    for o in COL[k]:
        if o not in AER: o.visible_camera=False; o.hide_render=False
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); pl=bpy.context.object; pl.is_shadow_catcher=True
for o in list(S.objects):
    if o.type=='MESH' and o is not pl and not any(o in COL[k] for k in COL): o.hide_render=True     # the hangar or yard floor of the film scene, if any
shot(O+'cast.png',1440,2210,48,True)
for o in COL['turret']: o.hide_render=True      # the road's everyday shadow: hull only, because the turret turns and keeps its own
shot(O+'cast-hull.png',1440,2210,48,True)
