# Road barrier and its magnetic beacon as separate passes, so the beacon can leave the barrier and sit on a roof.
# usage: python3 props2.py   -> scratchpad/props2/{bare,head0,head1,top0,top1}.png + info.json
import sys, json
from render import *
from bpy_extras.object_utils import world_to_camera_view as w2c
O='/home/user/tanksforthat-website/work/props2/'; os.makedirs(O,exist_ok=True)
for k in COL:
    for o in COL[k]: o.hide_render=True
simple('body','#17181a',.42); simple('alu','#8d9296',.32,.9); simple('galv','#8b8f90',.45,.8); simple('redp','#b3180f',.4); simple('whitep','#dcdcd6',.45); simple('hose','#111214',.5); simple('yel','#d7a411',.45)
g=mesh([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],'dark'); g.is_shadow_catcher=True
S.view_settings.exposure=.45; SUN.rotation_euler=(math.radians(-20),math.radians(-20),0)
def oblique(sc,tgt,el=50):
    e=math.radians(el); cam.type='ORTHO'; cam.ortho_scale=sc; look((tgt[0],tgt[1]-20*math.cos(e),tgt[2]+20*math.sin(e)),tgt); bpy.context.view_layer.update()
n0=set(bpy.data.objects)
# barrier, post, battery box and lead (as props.py)
for s in(-1,1):
    x=s*.62; tube([(x,-.30,.02),(x,0,.98)],.022,'galv'); tube([(x,.30,.02),(x,0,.98)],.022,'galv'); tube([(x,-.18,.40),(x,.18,.40)],.014,'galv')
    box((x,0,.02),(.12,.72,.03),'galv',.004)
for z in(.84,.52):
    n=8
    for i in range(n): a=-.74+1.48*i/n; b=a+1.48/n; prism([(-.022,z-.095),(.022,z-.095),(.022,z+.095),(-.022,z+.095)],a,b,'redp' if i%2 else 'whitep',.002)
tube([(0,.0,.92),(0,0,1.155)],.026,'galv'); cyl((0,0,1.155),(0,0,1),.07,.012,'galv',32)       # post with a bare steel plate the magnet sits on
box((.36,.26,.14),(.36,.22,.26),'yel',.02); box((.36,.26,.285),(.30,.05,.03),'body',.01); tube([(.0,.03,1.12),(.06,.12,.8),(.12,.24,.30),(.2,.30,.05),(.3,.26,.27)],.011,'hose')
BAR=set(bpy.data.objects)-n0
# the beacon head: magnetic base, bright ring, red dome
n1=set(bpy.data.objects)
cyl((0,0,1.18),(0,0,1),.125,.05,'body',48); cyl((0,0,1.23),(0,0,1),.108,.03,'alu',48)
dome=bpy.data.materials.new('dome'); dome.use_nodes=True; b_=next(n for n in dome.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=(.75,.012,.006,1); b_.inputs['Roughness'].default_value=.12; b_.inputs['Emission Color'].default_value=(1,.05,.02,1); MATS['dome']=dome
lathe((0,0,1.26),(0,0,1),[(0,.10),(.12,.098),(.17,.085),(.20,.055),(.212,.01)],'dome',56)
HEAD=set(bpy.data.objects)-n1
l=bpy.data.lights.new('b','POINT'); l.color=(1,.04,.01); l.shadow_soft_size=.1; lo=bpy.data.objects.new('b',l); lo.location=(0,0,1.62); S.collection.objects.link(lo); l.energy=0
def show(objs,on):
    for o in objs: o.hide_render=not on
info={}
oblique(2.3,(.12,0,.60),50); p=w2c(S,CAM,V((0,0,1.36))); info['dome']=[p.x,1-p.y]; p=w2c(S,CAM,V((0,0,1.155))); info['seat']=[p.x,1-p.y]
# 1 the barrier without its beacon
show(BAR,True); show(HEAD,False); g.hide_render=False; shot(O+'bare.png',360,360,64,True)
# 2 the head alone from the same camera, dark and lit
show(BAR,False); show(HEAD,True); g.hide_render=True
for k,e in((0,0),(1,1)): b_.inputs['Emission Strength'].default_value=e*1.5; l.energy=e*140; shot(O+f'head{k}.png',360,360,64,True)
# 3 the head from straight above, sitting on a surface that only takes its shadow (a roof)
roof=mesh([(-2,-2,1.155),(2,-2,1.155),(2,2,1.155),(-2,2,1.155)],[(0,1,2,3)],'dark'); roof.is_shadow_catcher=True
SUN.rotation_euler=(math.radians(-38),math.radians(-35),0)       # the sprite sun
cam.type='ORTHO'; cam.ortho_scale=.56; CAM.location=(0,0,20); CAM.rotation_euler=(0,0,0); bpy.context.view_layer.update()
for k,e in((0,0),(1,1)): b_.inputs['Emission Strength'].default_value=e*1.5; l.energy=e*60; shot(O+f'top{k}.png',128,128,96,True)
info['top_m']=.56
json.dump(info,open(O+'info.json','w')); print('INFO',info)
