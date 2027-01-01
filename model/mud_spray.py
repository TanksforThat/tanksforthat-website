"""Mud thrown up behind the tracks, as a short film that loops: python3 mud_spray.py [preview|final]  ->  work/mud/fNN.png (mud_pack.py packs them).
Every clod is followed through its own flight (thrown back and up from the rear of a track, pulled down by gravity, lands and sinks away), and each
starts at its own moment in the loop and has finished before the loop comes round to it again, so the last frame runs into the first with no jump.
Seen from straight above under the sprites' sun: height shows as the gap between a clod and its shadow. Front of the vehicle is -Y, as in the sprites."""
import sys,os,math,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from mathutils import Vector
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; __import__('tfgpu').use(S); S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.use_persistent_data=True
from sprite_light import light; light(S)
N=24; T=1.0                              # frames in the loop, and its length in seconds
BOX=(-2.2,2.2,-.6,4.4)                   # metres: a little of the vehicle's rear at the top, 4.4 m of ground behind it
GAUGE=1.05; TRACK=.38                    # track centre from the middle, and its width (the Abbot; the page scales the film to each vehicle)
random.seed(4)
def mat(name,col,rough,spec=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value=spec
    return m
MUD=[mat('mud0',(.070,.040,.020),.55,.35),mat('mud1',(.105,.062,.030),.7,.3),mat('mud2',(.045,.028,.016),.45,.45)]      # damp, with a little shine
def clod(r):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r); o=bpy.context.object
    for v in o.data.vertices: v.co*=random.uniform(.72,1.2)
    o.scale=(random.uniform(.8,1.5),random.uniform(.8,1.5),random.uniform(.5,.9)); o.rotation_euler=[random.uniform(0,6.3) for _ in range(3)]
    o.data.materials.append(random.choice(MUD)); bpy.ops.object.shade_smooth(); return o
P=[]
for s in(-1,1):
    for i in range(250):
        big=random.random()<.24; r=random.uniform(.07,.14) if big else random.uniform(.025,.06)      # larger than life: the page shows a metre as about 50 pixels, and true-size clods would be specks
        x0=s*GAUGE+random.uniform(-TRACK/2,TRACK/2); out=random.gauss(0,.55)+s*.35
        v=Vector((out,random.uniform(1.2,4.6),random.uniform(1.4,4.2)))*(.8 if big else 1)
        air=2*v.z/9.81; P.append(dict(o=clod(r),p0=Vector((x0,random.uniform(-.1,.1),.05)),v=v,air=air,life=min(.95*T,air+random.uniform(.12,.3)),born=random.random(),spin=[random.uniform(-9,9) for _ in range(3)],r=r))
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,0)); g=bpy.context.object; g.is_shadow_catcher=True
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); S.collection.objects.link(CAM); S.camera=CAM
x0,x1,y0,y1=BOX; cam.type='ORTHO'; cam.ortho_scale=max(x1-x0,y1-y0); CAM.location=((x0+x1)/2,(y0+y1)/2,30)
def pose(f):
    for q in P:
        age=((f/N-q['born'])%1)*T; o=q['o']
        if age>=q['life']: o.hide_render=True; continue
        o.hide_render=False; t=min(age,q['air']); p=q['p0']+q['v']*t; p.z=max(q['r']*.5,q['p0'].z+q['v'].z*t-4.905*t*t)
        left=(q['life']-age)/max(1e-3,q['life']-q['air']); k=min(1,left) if age>q['air'] else min(1,age/.04)     # grows out of the track, sinks away once landed
        o.location=p; o.scale=[c*max(.02,k) for c in o.get('s0',o.scale)] if 's0' in o else o.scale; o.rotation_euler=[a+w*t for a,w in zip(o.get('r0',o.rotation_euler),q['spin'])]
for q in P: q['o']['s0']=list(q['o'].scale); q['o']['r0']=list(q['o'].rotation_euler)
mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
O=os.environ.get('TF_OUT','/home/user/tanksforthat-website/work/mud/'); os.makedirs(O,exist_ok=True)
W_=220*(1 if mode=='preview' else 2*int(os.environ.get('TF_SS','1'))); H_=round(W_*(y1-y0)/(x1-x0))
S.render.resolution_x=W_; S.render.resolution_y=H_; S.render.film_transparent=True; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
S.cycles.samples=__import__('tfgpu').spp(10 if mode=='preview' else 64)
for f in ((0,8,16) if mode=='preview' else range(N)):
    pose(f); S.render.filepath=O+f'f{f:02d}.png'; bpy.ops.render.render(write_still=True)
print('DONE',mode,W_,H_)
