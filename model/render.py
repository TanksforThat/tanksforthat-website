import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from abbot import *
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; __import__('tfgpu').use(S); S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform='Standard' if 0 else 'AgX'; S.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value=(.62,.72,.85,1); bg.inputs[1].default_value=.75; S.view_settings.exposure=.55
def sun(rot,e,col=(1,.95,.86),ang=.06):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=col; l.angle=ang; o=bpy.data.objects.new('s',l); o.rotation_euler=[math.radians(a) for a in rot]; S.collection.objects.link(o); return o
SUN=sun((-38,-35,0),4.2)      # from the upper left of the page, like the old sprites
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); S.collection.objects.link(CAM); S.camera=CAM
def look(p,t): CAM.location=p; CAM.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
def shot(path,w_,h_,spp,alpha=False):
    SS_=int(os.environ.get('TF_SS','1')) if alpha else 1; S.render.resolution_x=w_*SS_; S.render.resolution_y=h_*SS_; S.cycles.samples=__import__('tfgpu').spp(spp); S.render.film_transparent=alpha; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA' if alpha else 'RGB'; S.render.filepath=path; bpy.ops.render.render(write_still=True)
