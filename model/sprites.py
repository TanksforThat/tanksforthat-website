from render import *
import sys; S.render.use_persistent_data=True
O='/home/user/tanksforthat-website/work/spr/'; os.makedirs(O,exist_ok=True)
for a in AER: a.hide_render=True
from sprite_light import relight,part as light_part; relight(S,SUN,bg)
cam.type='ORTHO'; cam.ortho_scale=982/149.3; CAM.location=(0,0,20); CAM.rotation_euler=(0,0,0)
for f in sys.argv[1:]:
    finish(f)
    for part in os.environ.get('TF_PARTS','hull,turret').split(','):
        for k in COL:
            for o in COL[k]:
                if o not in AER: o.visible_camera=(k==part); o.hide_render=(k!=part)
        light_part(S,SUN,part,keep=f=='fresh'); shot(O+f'{part}-{f}.png',720,1473,32,True)
