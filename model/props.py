import sys
from render import *
from bpy_extras.object_utils import world_to_camera_view as w2c
O='/home/user/tanksforthat-website/work/props/'; os.makedirs(O,exist_ok=True)
for k in COL:
    for o in COL[k]: o.hide_render=True
simple('body','#17181a',.42); simple('alu','#8d9296',.32,.9); simple('orange','#d9641a',.45); simple('lensg','#20344e',.04); simple('carbon','#202124',.35); simple('scr','#5f86a6',.3); simple('tally','#ff1a0c',.3); simple('galv','#8b8f90',.45,.8); simple('redp','#b3180f',.4); simple('whitep','#dcdcd6',.45); simple('hose','#111214',.5); simple('brass','#b98a3a',.3,.9); simple('yel','#d7a411',.45)
E_=next(n for n in MATS['tally'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'); E_.inputs['Emission Color'].default_value=(1,.03,.01,1); E_.inputs['Emission Strength'].default_value=6
g=mesh([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],'dark'); g.is_shadow_catcher=True
S.view_settings.exposure=.45; SUN.rotation_euler=(math.radians(-20),math.radians(-20),0)
def oblique(sc,tgt,el=50):
    e=math.radians(el); cam.type='ORTHO'; cam.ortho_scale=sc; look((tgt[0],tgt[1]-20*math.cos(e),tgt[2]+20*math.sin(e)),tgt); bpy.context.view_layer.update()
what=sys.argv[1]
if what=='camera':
    CUR_=[]
    n0=set(bpy.data.objects)
    # tripod
    top=V((0,0,1.32))
    for a in(20,140,260):
        d=V((math.cos(math.radians(a)),math.sin(math.radians(a)),0)); foot=d*.62
        sd=d.cross(V((0,0,1)))
        for s in(-1,1): tube([top+d*.07+sd*s*.045,foot*.52+V((0,0,.66))+sd*s*.045],.018,'carbon')
        tube([foot*.45+V((0,0,.76)),foot+V((0,0,.03))],.021,'alu'); box(foot*.52+V((0,0,.66)),(.12,.12,.07),'orange',.01,(0,0,math.radians(a))); cyl(foot,(0,0,1),.045,.03,'rubber')
        tube([V((0,0,.42)),foot*.62+V((0,0,.50))],.010,'body')
    cyl((0,0,1.28),(0,0,1),.10,.07,'body')
    fixed=set(bpy.data.objects); 
    # head + camera, pointing +X
    cyl((0,0,1.35),(0,0,1),.085,.07,'alu'); box((0,0,1.46),(.20,.13,.10),'body',.02); cyl((0,-.09,1.46),(0,1,0),.055,.18,'alu'); tube([(-.08,-.10,1.46),(-.42,-.20,1.34)],.012,'alu'); cyl((-.40,-.195,1.345),(-.96,-.28,-.33),.02,.13,'rubber')
    box((0,0,1.525),(.42,.12,.025),'alu',.005)
    box((-.02,0,1.66),(.40,.20,.24),'body',.025); box((.06,-.105,1.66),(.22,.012,.17),'carbon',.004); box((.02,-.112,1.70),(.09,.004,.045),'scr',0); [cyl((.10+.035*i,-.112,1.63),(0,-1,0),.011,.008,'alu') for i in range(3)]
    # 400 ft film magazine: two round chambers
    for x,r in((-.12,.155),(-.40,.155)): cyl((x,-.055,1.915),(0,1,0),r,.11,'body',56); cyl((x,-.066,1.915),(0,1,0),r*.80,.132,'carbon',56); cyl((x,-.075,1.915),(0,1,0),.035,.15,'alu')
    box((-.26,0,1.84),(.30,.11,.18),'body',.015); box((-.26,-.058,1.93),(.10,.006,.05),'yel',.002)
    # top handle, viewfinder, monitor
    tube([(.02,0,1.79),(.02,0,1.88),(.24,0,1.88),(.24,0,1.76)],.015,'orange')
    tube([(.05,-.13,1.76),(.05,-.20,1.80)],.02,'alu'); lathe((.12,-.21,1.81),(-1,0,0),[(0,.032),(.22,.032),(.24,.045),(.30,.048),(.31,.03)],'body')
    box((.10,.24,1.86),(.02,.24,.15),'body',.008,(0,0,.35)); box((.088,.236,1.86),(.006,.21,.12),'scr',0,(0,0,.35)); tube([(.10,.08,1.77),(.10,.2,1.80)],.01,'alu')
    # lens
    lathe((.18,0,1.66),(1,0,0),[(0,.06),(.03,.06),(.035,.078),(.09,.078),(.095,.070),(.14,.070),(.145,.084),(.20,.084),(.205,.076),(.27,.076),(.28,.092),(.36,.092)],'body',56)
    for x in(.235,.35): lathe((x,0,1.66),(1,0,0),[(0,.086),(.012,.086)],'alu',56)
    cyl((.34,-.115,1.60),(1,0,0),.028,.09,'alu')
    for s in(-1,1): cyl((-.1,s*.05,1.57),(1,0,0),.010,.78,'alu')
    # matte box with flags
    loft([(.54,-.11,1.57),(.54,.11,1.57),(.54,.11,1.75),(.54,-.11,1.75)],[(.68,-.17,1.53),(.68,.17,1.53),(.68,.17,1.79),(.68,-.17,1.79)],'body',.004); box((.683,0,1.66),(.004,.30,.22),'lensg',0)
    box((.77,0,1.835),(.20,.35,.008),'body',.002,(0,-.45,0)); 
    for s in(-1,1): box((.75,s*.205,1.66),(.17,.006,.24),'body',.002,(0,0,s*.45))
    cyl((.19,-.07,1.80),(0,0,1),.022,.022,'tally'); 
    tube([(-.18,.10,1.70),(-.35,.18,1.40),(-.30,.22,.9),(-.24,.30,.35),(-.4,.42,.02),(-.9,.5,.02)],.009,'hose')
    H=bpy.data.objects.new('head',None); S.collection.objects.link(H)
    for o in set(bpy.data.objects)-fixed-{H}: o.parent=H
    oblique(2.45,(.05,0,.93),42)
    for i in range(13): H.rotation_euler=(0,0,math.radians(-54+9*i)); shot(O+f'cam{i}.png',320,320,64,True)
if what=='beacon':
    # police-style road barrier with a rotating beacon on a post, battery box and lead
    for s in(-1,1):
        x=s*.62; tube([(x,-.30,.02),(x,0,.98)],.022,'galv'); tube([(x,.30,.02),(x,0,.98)],.022,'galv'); tube([(x,-.18,.40),(x,.18,.40)],.014,'galv')
        box((x,0,.02),(.12,.72,.03),'galv',.004)
    for z in(.84,.52):
        n=8
        for i in range(n): a=-.74+1.48*i/n; b=a+1.48/n; k=.05; prism([(-.022,z-.095),(.022,z-.095),(.022,z+.095),(-.022,z+.095)],a,b,'redp' if i%2 else 'whitep',.002)
    tube([(0,.0,.92),(0,0,1.18)],.026,'galv'); cyl((0,0,1.18),(0,0,1),.125,.05,'body',48); cyl((0,0,1.23),(0,0,1),.108,.03,'alu',48)
    dome=bpy.data.materials.new('dome'); dome.use_nodes=True; b_=next(n for n in dome.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=(.75,.012,.006,1); b_.inputs['Roughness'].default_value=.12; b_.inputs['Emission Color'].default_value=(1,.05,.02,1); MATS['dome']=dome
    lathe((0,0,1.26),(0,0,1),[(0,.10),(.12,.098),(.17,.085),(.20,.055),(.212,.01)],'dome',56)
    box((.36,.26,.14),(.36,.22,.26),'yel',.02); box((.36,.26,.285),(.30,.05,.03),'body',.01); tube([(.0,.03,1.16),(.06,.12,.8),(.12,.24,.30),(.2,.30,.05),(.3,.26,.27)],.011,'hose')
    oblique(2.3,(.12,0,.60),50); p=w2c(S,CAM,V((0,0,1.36))); print('LAMP',p.x,1-p.y)
    l=bpy.data.lights.new('b','POINT'); l.color=(1,.04,.01); l.shadow_soft_size=.1; lo=bpy.data.objects.new('b',l); lo.location=(0,0,1.62); S.collection.objects.link(lo)
    for k,e in((0,0),(1,1)): b_.inputs['Emission Strength'].default_value=e*1.5; l.energy=e*140; shot(O+f'beacon{k}.png',360,360,64,True)
if what=='gantry':
    L=2.35
    for s in(-1,1): cyl((-L,s*.10,2.9),(1,0,0),.035,2*L,'galv'); box((s*L,0,2.7),(.42,.62,.5),'yel',.03); box((s*L,0,2.96),(.30,.40,.05),'body',.01); cyl((s*L,0,2.98),(0,0,1),.10,.06,'alu'); [box((s*L-.14+.14*i,0,2.985),(.05,.42,.008),'body',0,(0,0,.5)) for i in range(3)] 
    n=18
    for i in range(n): a=-L+2*L*i/n; b=a+2*L/n; tube([(a,-.10 if i%2 else .10,2.9),(b,.10 if i%2 else -.10,2.9)],.016,'galv')
    tube([(-L+.1*i,.02+.03*math.sin(i*.8),2.98) for i in range(int(2*L/.1)+1)],.028,'hose')
    for i in range(7): x=-1.35+.45*i; box((x,-.05,2.95),(.09,.16,.07),'brass',.01); cyl((x,-.13,2.94),(0,-1,0),.028,.09,'brass'); tube([(x,.02,2.99),(x,-.03,3.01)],.012,'hose')
    g.hide_render=True; cam.type='ORTHO'; cam.ortho_scale=5.3; CAM.location=(0,0,20); CAM.rotation_euler=(0,0,0); shot(O+'gantry.png',960,140,64,True)
