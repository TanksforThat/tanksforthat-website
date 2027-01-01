"""Overhead sprites of the film Chieftain, lit like the Abbot sprites. Usage: python3 sprites_chief.py [preview|final]"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from chieftain import *
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; __import__('tfgpu').use(S); S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.use_persistent_data=True
from sprite_light import light,part as light_part; so=light(S)
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); S.collection.objects.link(CAM); S.camera=CAM
x0,x1,y0,y1=BOX; cam.type='ORTHO'; cam.ortho_scale=y1-y0; CAM.location=((x0+x1)/2,(y0+y1)/2,30); CAM.rotation_euler=(0,0,0)
def shot(path,w_,h_,spp,alpha=True):
    SS_=int(os.environ.get('TF_SS','1')) if alpha else 1; S.render.resolution_x=w_*SS_; S.render.resolution_y=h_*SS_; S.cycles.samples=__import__('tfgpu').spp(spp); S.render.film_transparent=alpha; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=path; bpy.ops.render.render(write_still=True)
O='/home/user/tanksforthat-website/work/spr/'; os.makedirs(O,exist_ok=True)
mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
PXM=150; W_=round((x1-x0)*PXM); H_=round((y1-y0)*PXM)
if mode=='preview':
    shot(O+'chief-preview.png',W_,H_,16)
elif mode=='final':
    for part in os.environ.get('TF_PARTS','hull,turret').split(','):
        for k in COL:
            for o in COL[k]: o.visible_camera=(k==part); o.hide_render=(k!=part)
        light_part(S,so,part); shot(O+f'chief-{part}.png',W_,H_,40)
if mode=='cast':   # the hull's true shadow on the ground under the sprite sun (the turret turns, so it keeps its own): twice the sprite's width, one and a half times its height
    for k in COL:
        for o in COL[k]: o.visible_camera=False; o.hide_render=(k!='hull')
    light_part(S,so,'hull'); bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,0)); bpy.context.object.is_shadow_catcher=True
    cam.ortho_scale*=1.5; shot(O+'chief-cast.png',W_*2,round(H_*1.5),40)
if mode=='lights':   # the tank lit only by one passing light: its own muzzle flash (turret layer, so it turns with the gun) and a camera flash from each side
    so.data.energy=0; S.world.node_tree.nodes['Background'].inputs[1].default_value=0; S.view_settings.exposure=0
    def lamp(p,col,w,r=.12):
        d=bpy.data.lights.new('f','POINT'); d.energy=w; d.color=col; d.shadow_soft_size=r; o=bpy.data.objects.new('f',d); o.location=p; S.collection.objects.link(o); return o
    M=lamp((0,-7.45,2.15),(1,.72,.38),float(os.environ.get('TF_MUZ','4200')),.25); A=lamp((-7.5,-1.2,1.9),(1,.97,.92),float(os.environ.get('TF_CAM','5200'))); B=lamp((7.5,-1.2,1.9),(1,.97,.92),float(os.environ.get('TF_CAM','5200')))
    for n,on,vis in(('muzzle',M,('turret',)),('l',A,('hull','turret')),('r',B,('hull','turret'))):
        for o in(M,A,B): o.hide_render=o is not on
        for k in COL:
            for o in COL[k]: o.visible_camera=k in vis; o.hide_render=False
        shot(O+f'chief-light-{n}.png',W_,H_,48)
print('DONE',mode,W_,H_)
