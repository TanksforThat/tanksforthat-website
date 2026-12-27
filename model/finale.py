import sys
from render import *
O=os.environ.get('FIN_O','/home/user/tanksforthat-website/work/fin/'); os.makedirs(O,exist_ok=True)
# FIN_N frames spread over the first FIN_T of the move (the camera, lights and headlamps have all settled by t=.88)
N=int(os.environ.get('FIN_N','40')); TMAX=float(os.environ.get('FIN_T','1')); S.render.use_persistent_data=True; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.04; a,b,WW,HH,SPP=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
finish('fresh'); 
for x in AER: x.hide_render=True
# painted workshop floor
m,t,bs=nodes('floor'); MATS['floor']=m; NN=t.nodes.new; L=t.links.new; geo=NN('ShaderNodeNewGeometry')
def ns(sc,d=8,r=.62):
    n=NN('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L(geo.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
def mr(src,a_,z_,lo=0,hi=1):
    x=NN('ShaderNodeMapRange'); x.clamp=True; x.inputs[1].default_value=a_; x.inputs[2].default_value=z_; x.inputs[3].default_value=lo; x.inputs[4].default_value=hi; L(src,x.inputs[0]); return x.outputs[0]
def mt(op,a_,c_):
    x=NN('ShaderNodeMath'); x.operation=op; x.use_clamp=True
    for s_,v_ in zip(x.inputs,(a_,c_)):
        if hasattr(v_,'links'): L(v_,s_)
        else: s_.default_value=v_
    return x.outputs[0]
def mx(fac,a_,c_):
    x=NN('ShaderNodeMix'); x.data_type='RGBA'; L(fac,x.inputs[0])
    for s_,v_ in zip([q for q in x.inputs if q.type=='RGBA'],(a_,c_)):
        if hasattr(v_,'links'): L(v_,s_)
        else: s_.default_value=v_
    return next(o for o in x.outputs if o.type=='RGBA')
def warp(sc,amt):
    n=NN('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=5; L(geo.outputs['Position'],n.inputs['Vector']); v=NN('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs['Scale'].default_value=amt; L(n.outputs['Color'],v.inputs[0]); a_=NN('ShaderNodeVectorMath'); a_.operation='ADD'; L(geo.outputs['Position'],a_.inputs[0]); L(v.outputs[0],a_.inputs[1]); return a_.outputs[0]
def vor(sc,feat,w_=None):
    v=NN('ShaderNodeTexVoronoi'); v.feature=feat; v.inputs['Scale'].default_value=sc; L(w_ or geo.outputs['Position'],v.inputs['Vector']); return v.outputs['Distance']
# power-floated concrete: near-flat tone, fine grit, trowel arcs, pits, hairline cracks, oil, scuffs
c_=mx(mr(ns(.45,3,.5),.3,.7),lin('#6a6965'),lin('#74736e')); c_=mx(mr(ns(7,9,.75),.40,.68,0,.55),c_,lin('#55544f')); c_=mx(mr(ns(28,4,.85),.46,.66,0,.45),c_,lin('#84827a')); c_=mx(mr(ns(95,3,.8),.45,.70,0,.65),c_,lin('#8d8b84')); c_=mx(mr(ns(150,2,.7),.56,.66,0,.7),c_,lin('#3e3d3a'))
pit=mr(vor(9,'F1'),.035,.05,1,0); c_=mx(mt('MULTIPLY',pit,.7),c_,lin('#2a2926'))
crk=mt('MULTIPLY',mr(vor(.26,'DISTANCE_TO_EDGE',warp(1.6,.55)),.0007,.0020,1,0),mr(ns(.5,2),.55,.60)); c_=mx(mt('MULTIPLY',crk,.6),c_,lin('#1c1b19'))
oil=mt('MULTIPLY',mr(vor(.75,'F1',warp(3.2,.35)),.10,.24,1,0),mr(ns(.8,2),.46,.56)); c_=mx(mt('MULTIPLY',oil,.72),c_,lin('#1b1916'))
drip=mt('MULTIPLY',mr(vor(6,'F1',warp(9,.05)),.07,.13,1,0),mr(ns(1.1,2),.55,.62)); c_=mx(mt('MULTIPLY',drip,.6),c_,lin('#211f1b'))
# track scuffs, running in and out of the bay at the real gauge
sp_=NN('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sp_.inputs[0]); ax=mt('ABSOLUTE',sp_.outputs[0],0); ax.node.use_clamp=False
band=mt('MULTIPLY',mr(ax,1.092-.19,1.092-.15),mr(ax,1.092+.15,1.092+.19,1,0)); wv=NN('ShaderNodeMath'); wv.operation='FRACT'; dv=NN('ShaderNodeMath'); dv.operation='DIVIDE'; L(sp_.outputs[1],dv.inputs[0]); dv.inputs[1].default_value=.1166; L(dv.outputs[0],wv.inputs[0]); lk=mr(wv.outputs[0],.45,.6,1,.25)
c_=mx(mt('MULTIPLY',mt('MULTIPLY',band,lk),mr(ns(3,8,.7),.40,.66,0,.55)),c_,lin('#22201d')); L(c_,bs.inputs['Base Color'])
ro_=mt('SUBTRACT',mr(ns(5,7,.7),.35,.65,.52,.78),mt('MULTIPLY',oil,.36)); L(ro_,bs.inputs['Roughness'])
hh=mt('SUBTRACT',mt('MULTIPLY',ns(110,4,.7),.6),mt('MAXIMUM',crk,mt('MULTIPLY',pit,.6))); bp=NN('ShaderNodeBump'); bp.inputs['Strength'].default_value=.22; bp.inputs['Distance'].default_value=.004; L(hh,bp.inputs['Height']); L(bp.outputs[0],bs.inputs['Normal'])
CUR='hull'
FL=[mesh([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],'floor')]
simple('joint','#0d0d0d',.9); weathered_y=simple('yl','#b98717',.62)
_t=weathered_y.node_tree; _b=next(n for n in _t.nodes if n.type=='BSDF_PRINCIPLED'); _g=_t.nodes.new('ShaderNodeNewGeometry'); _n=_t.nodes.new('ShaderNodeTexNoise'); _n.inputs['Scale'].default_value=16; _n.inputs['Detail'].default_value=10; _n.inputs['Roughness'].default_value=.78; _t.links.new(_g.outputs['Position'],_n.inputs['Vector']); _m=_t.nodes.new('ShaderNodeMapRange'); _m.inputs[1].default_value=.53; _m.inputs[2].default_value=.58; _m.inputs[3].default_value=1; _m.inputs[4].default_value=0; _t.links.new(_n.outputs[0],_m.inputs[0]); _t.links.new(_m.outputs[0],_b.inputs['Alpha'])
for x in(-6.3,-2.1,2.1,6.3): FL.append(box((x,0,.001),(.010,60,.003),'joint',0))
for y in(-8,-3.9,3.4,8): FL.append(box((0,y,.001),(60,.010,.003),'joint',0))
for x in(-1.80,1.80): FL.append(box((x,0,.002),(.10,6.9,.003),'yl',0))
for y in(-3.45,3.45): FL.append(box((0,y,.002),(3.70,.10,.003),'yl',0))
# dim hangar behind: wall ribs and ceiling strip lights
simple('wall','#1c2022',.7); simple('tubeL','#ffffff',.5,0,7)
FL.append(box((0,13,3.5),(90,.2,9),'wall',0)); [FL.append(box((x*1.3,12.85,3.5),(.12,.12,7),'wall',.02)) for x in range(-30,31)]
TB=[box((x,y,6.2),(.16,3.4,.08),'tubeL',0) for x in(-5.4,-1.8,1.8,5.4) for y in(2.5,8)]

for o in TB: o.visible_camera=False; o.visible_shadow=False
for o in FL[1:]: o.visible_shadow=False      # the walls do not shade the floor: the low sun of the opening would otherwise put half the bay in shadow, which the road sprite cannot show
E0,B0=float(os.environ.get('FIN_E','4.17')),float(os.environ.get('FIN_B','.47'))   # the opening's sun and sky, set so the floor keeps the tone of the road's workshop tile
# daylight through the open door at the start: the road sprites' own sun (sprite_light.py), so the tank looks the same at the hand-off
SUN.data.energy=4.2; SUN.data.color=(1,.93,.80); SUN.data.angle=.022; SUN.rotation_euler=[math.radians(q) for q in(-54,-38,0)]; bg.inputs[0].default_value=(.50,.64,.90,1)
def spot(p,t_,e,ang,bl,col,sz=.05):
    l=bpy.data.lights.new('sp','SPOT'); l.energy=e; l.spot_size=math.radians(ang); l.spot_blend=bl; l.color=col; l.shadow_soft_size=sz; o=bpy.data.objects.new('sp',l); o.location=p; o.rotation_euler=(V(t_)-V(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return l
def area(p,t_,e,sx,sy,col):
    l=bpy.data.lights.new('ar','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=col; o=bpy.data.objects.new('ar',l); o.location=p; o.rotation_euler=(V(t_)-V(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); o.visible_camera=False; return l
KEY=area((-5,-3.5,5.5),(0,-.5,1),1,2.2,4,(1,.94,.85)); RIM=area((5,5.5,4.8),(0,0,1.2),1,2,5,(.72,.84,1)); FILL=area((4.5,-7,2.2),(0,-1,1),1,3,2,(.8,.88,1))
HL=[spot((x,F-.14,.90),(x*1.4,F-9,.25),1,46,.7,(1,.93,.80)) for x,_ in LAMPS]
LM=next(n for n in MATS['lamp'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'); LM.inputs['Emission Color'].default_value=(1,.92,.78,1)
BU=next(n for n in MATS['bulb'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'); BU.inputs['Emission Color'].default_value=(1,.92,.78,1)
ss=lambda x:max(0,min(1,x))**2*(3-2*max(0,min(1,x)))
cam.sensor_fit='VERTICAL'; cam.clip_end=300
def setf(t):
    k=ss(t/.86); el=math.radians(90-79.5*k); az=math.radians(-90-33*ss((t-.12)/.76)); H=7.308+(4.05-7.308)*k; d=60*(1-ss(t/.5))+9.2*ss(t/.5) if t<.5 else 9.2
    d=math.exp(math.log(60)+(math.log(8.8)-math.log(60))*ss(t/.7)); T_=V((0,-.35*k,1.20*k)); az=az if t>0 else math.radians(-90)
    p=T_+V((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)))*d; CAM.location=p
    f=(T_-p).normalized(); r=V((-math.sin(az),math.cos(az),0)); u=r.cross(f); CAM.rotation_euler=Matrix((r,u,-f)).transposed().to_euler()
    cam.angle=2*math.atan(H/2/d)
    n=ss((t-.12)/.6); SUN.data.energy=E0*(1-n); bg.inputs[1].default_value=B0*(1-n)+.05; KEY.energy=620*n; RIM.energy=700*n; FILL.energy=110*n
    on=ss((t-.80)/.06); 
    for l in HL: l.energy=520*on
    LM.inputs['Emission Strength'].default_value=2.2*on; BU.inputs['Emission Strength'].default_value=60*on
if a<0:
    for k in COL:
        for o in COL[k]:
            if o not in FL and o not in TB: o.hide_render=True
    for l in HL: l.energy=0
    setf(0); shot(O+'floor.png',WW,HH,SPP)
else:
    for i in range(a,b): 
        if os.path.exists(O+f'f{i:02d}.png'): continue
        if len(sys.argv)>6 and i not in map(int,sys.argv[6].split(',')): continue
        setf(i/(N-1)*TMAX); shot(O+f'f{i:02d}.png',WW,HH,SPP)
