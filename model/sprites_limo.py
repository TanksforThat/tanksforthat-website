"""Overhead sprites of the Tank Limo, lit like the Abbot sprites. Usage: python3 sprites_limo.py [preview|final]"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from limo import *
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.use_persistent_data=True
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value=(.62,.72,.85,1); bg.inputs[1].default_value=.75; S.view_settings.exposure=.55
l=bpy.data.lights.new('s','SUN'); l.energy=4.2; l.color=(1,.95,.86); l.angle=.06; so=bpy.data.objects.new('s',l); so.rotation_euler=[math.radians(a) for a in(-38,-35,0)]; S.collection.objects.link(so)
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); S.collection.objects.link(CAM); S.camera=CAM
x0,x1,y0,y1=BOX; cam.type='ORTHO'; cam.ortho_scale=y1-y0; CAM.location=((x0+x1)/2,(y0+y1)/2,30); CAM.rotation_euler=(0,0,0)
def shot(path,w_,h_,spp,alpha=True):
    S.render.resolution_x=w_; S.render.resolution_y=h_; S.cycles.samples=spp; S.render.film_transparent=alpha; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=path; bpy.ops.render.render(write_still=True)
O='/home/user/tanksforthat-website/work/spr/'; os.makedirs(O,exist_ok=True)
mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
PXM=150; W_=round((x1-x0)*PXM); H_=round((y1-y0)*PXM)
if mode=='preview':
    shot(O+'limo-preview.png',W_,H_,12)
    CAM.location=(0,BY-.02,30); cam.ortho_scale=2.6; shot(O+'limo-bride-close.png',640,640,12)
else:
    for part in COL:
        k_=1 if part in('hull','turret') else 2      # the bride is small, so her layers are drawn at twice the scale
        for k in COL:
            for o in COL[k]: o.visible_camera=(k==part); o.hide_render=(k!=part)
        shot(O+f'limo-{part}.png',W_*k_,H_*k_,48 if k_==1 else 40)
print('DONE',mode,W_,H_)
