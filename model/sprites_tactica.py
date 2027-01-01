"""Overhead sprites of the Tactica, lit like the Abbot sprites. Usage: python3 sprites_tactica.py [preview|final]"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from tactica import *
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; __import__('tfgpu').use(S); S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.use_persistent_data=True
os.environ.setdefault('TF_SKY','.66'); os.environ.setdefault('TF_EXP','1.0')   # more sky fill and exposure than the other vehicles: black paint on black asphalt
from sprite_light import light,part as light_part; so=light(S)
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); S.collection.objects.link(CAM); S.camera=CAM
x0,x1,y0,y1=BOX; cam.type='ORTHO'; cam.ortho_scale=y1-y0; CAM.location=((x0+x1)/2,(y0+y1)/2,30); CAM.rotation_euler=(0,0,0)
def shot(path,w_,h_,spp,alpha=True):
    SS_=int(os.environ.get('TF_SS','1')) if alpha else 1; S.render.resolution_x=w_*SS_; S.render.resolution_y=h_*SS_; S.cycles.samples=__import__('tfgpu').spp(spp); S.render.film_transparent=alpha; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=path; bpy.ops.render.render(write_still=True)
O='/home/user/tanksforthat-website/work/spr/'; os.makedirs(O,exist_ok=True)
mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
PXM=150; W_=round((x1-x0)*PXM); H_=round((y1-y0)*PXM)
if mode=='preview':
    shot(O+'tac-preview.png',W_,H_,12)
    CAM.location=(0,-9,11); CAM.rotation_euler=(math.radians(39),0,0); cam.ortho_scale=6.6; shot(O+"tac-oblique.png",900,1000,12)
elif mode=='final':
    for part in [p for p in COL if p in os.environ.get('TF_PARTS',','.join(COL)).split(',')]:
        k_=1
        for k in COL:
            for o in COL[k]: o.visible_camera=(k==part); o.hide_render=(k!=part)
        light_part(S,so,part); shot(O+f'tac-{part}.png',W_*k_,H_*k_,48 if k_==1 else 40)
if mode=='cast':   # the hull's true shadow on the ground under the sprite sun (the turret turns, so it keeps its own): twice the sprite's width, one and a half times its height
    for k in COL:
        for o in COL[k]: o.visible_camera=False; o.hide_render=(k!='hull')
    light_part(S,so,'hull'); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,0)); bpy.context.object.is_shadow_catcher=True
    cam.ortho_scale*=1.5; shot(O+'tac-cast.png',W_*2,round(H_*1.5),40)
if mode=='lights':   # the vehicle lit only by its own beacons, one picture per pair (they take turns): the page lays these over the sprite and pulses them with the lamps
    so.data.energy=0; S.world.node_tree.nodes['Background'].inputs[1].default_value=0; S.view_settings.exposure=0
    for k in COL:
        for o in COL[k]: o.visible_camera=True; o.hide_render=False
    SL=[(-.52,-.03),(.52,-.03),(-.36,2.17),(.36,2.17)]; L=[]       # TK_TAC.slots in stage.js, in metres
    for x,y in SL:
        d=bpy.data.lights.new('b','POINT'); d.energy=float(os.environ.get('TF_LAMP','260')); d.color=(1,.10,.06); d.shadow_soft_size=.05; o=bpy.data.objects.new('b',d); o.location=(x,y,2.62); S.collection.objects.link(o); L.append(o)
    for n,ids in(('a',(0,3)),('b',(1,2))):
        for i,o in enumerate(L): o.hide_render=i not in ids
        shot(O+f'tac-light-{n}.png',W_,H_,48)
print('DONE',mode,W_,H_)
