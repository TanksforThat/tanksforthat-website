"""The Chieftain driving over a car: a scroll film that takes over from the road tank. It opens looking straight down, exactly as the road
shows the tank, swings down to a side view as the tank climbs the car, and swings back up to hand the tank back to the road.
The tank stays in the middle of a square picture 15 m across; only the road strip, the tank, the car and their shadows are drawn (the rest is see-through).
Usage: python3 crush3d.py look            a few test pictures of the scene
       python3 crush3d.py film N W H SPP  N frames into work/crush3d/  (TF_GPU=1 for the graphics card)"""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from chieftain import *
from mathutils import Vector as V, Matrix
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; __import__('tfgpu').use(S); S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.use_persistent_data=False   # the car's shape changes every frame
from sprite_light import light; so=light(S)
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); S.collection.objects.link(CAM); S.camera=CAM
def look(p,t,lens=50): CAM.location=p; CAM.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
def shot(path,w_,h_,spp):
    S.render.resolution_x=w_; S.render.resolution_y=h_; S.cycles.samples=__import__('tfgpu').spp(spp); S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.file_format='PNG'; S.render.filepath=path; bpy.ops.render.render(write_still=True)
O=os.environ.get('TF_OUT','/home/user/tanksforthat-website/work/crush3d/'); os.makedirs(O,exist_ok=True)
mode=sys.argv[1] if len(sys.argv)>1 else 'look'
ss=lambda x:max(0.,min(1.,x))**2*(3-2*max(0.,min(1.,x)))

# ---------------- the tank gets real running gear: from above the slab and plain discs were enough, from the side they are not
def bb(o):
    c=[o.matrix_world@V(q) for q in o.bound_box]; lo=V((min(q.x for q in c),min(q.y for q in c),min(q.z for q in c))); hi=V((max(q.x for q in c),max(q.y for q in c),max(q.z for q in c))); return (lo+hi)/2,hi-lo
bpy.context.view_layer.update()
for o in list(COL['hull']):
    m=o.data.materials[0].name if o.data.materials else ''; c,d=bb(o)
    if (m=='track' and d.y>7) or (m=='rubber' and abs(c.z-.945)<.02 and d.y<.2) or (m=='cdeck' and abs(abs(c.x)-1.05)<.06 and c.z<.75 and d.x<.4):
        COL['hull'].remove(o); bpy.data.objects.remove(o)
def lowmud(mt):
    """road dirt thrown up the lower hull: brown below about a metre, thinning upward, broken up by noise"""
    t=mt.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); src=b.inputs['Base Color'].links[0].from_socket; N_=t.nodes.new; L_=t.links.new
    g=N_('ShaderNodeNewGeometry'); sp=N_('ShaderNodeSeparateXYZ'); L_(g.outputs['Position'],sp.inputs[0]); h=N_('ShaderNodeMapRange'); h.clamp=True; h.inputs[1].default_value=1.55; h.inputs[2].default_value=.45; L_(sp.outputs[2],h.inputs[0])
    nz_=N_('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value=3.2; nz_.inputs['Detail'].default_value=8; L_(g.outputs['Position'],nz_.inputs['Vector']); nr=N_('ShaderNodeMapRange'); nr.clamp=True; nr.inputs[1].default_value=.32; nr.inputs[2].default_value=.62; L_(nz_.outputs[0],nr.inputs[0])
    f_=N_('ShaderNodeMath'); f_.operation='MULTIPLY'; L_(h.outputs[0],f_.inputs[0]); L_(nr.outputs[0],f_.inputs[1]); f2=N_('ShaderNodeMath'); f2.operation='MULTIPLY'; L_(f_.outputs[0],f2.inputs[0]); f2.inputs[1].default_value=.9
    x_=N_('ShaderNodeMix'); x_.data_type='RGBA'; L_(f2.outputs[0],x_.inputs[0]); c_=[q for q in x_.inputs if q.type=='RGBA']; L_(src,c_[0]); c_[1].default_value=lin('#4d3a29'); L_(next(o for o in x_.outputs if o.type=='RGBA'),b.inputs['Base Color'])
for k_ in('cpaint','croof','cbarrel'): lowmud(MATS[k_])
import chieftain; chieftain.CUR='hull'      # new parts join the hull (the helpers read the model's own setting)
simple('hubs','#3c3a33',.8,.2); simple('belly','#2c2b27',.9)
def hull2(pts):
    pts=sorted(set(pts)); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); lo=[]; up=[]
    for p_ in pts:
        while len(lo)>1 and cr(lo[-2],lo[-1],p_)<=0: lo.pop()
        lo.append(p_)
    for p_ in reversed(pts):
        while len(up)>1 and cr(up[-2],up[-1],p_)<=0: up.pop()
        up.append(p_)
    return lo[:-1]+up[:-1]
CIR=[(-3.30,.62,.37),(-2.55,.43,.43),(1.98,.43,.43),(3.32,.62,.38)]
PATH=hull2([(round(cy+r*math.cos(a*math.pi/60),4),round(cz+r*math.sin(a*math.pi/60),4)) for cy,cz,r in CIR for a in range(120)])
def along(path,step):
    out=[]; n=len(path); acc=0
    for i in range(n):
        a=V(path[i]); b=V(path[(i+1)%n]); L=(b-a).length
        while acc<=L: p_=a+(b-a)*(acc/L); out.append((p_.x,p_.y,math.atan2(b.y-a.y,b.x-a.x))); acc+=step
        acc-=L
    return out
LINKS=along(PATH,.153)
for s_ in(-1,1):
    x=s_*1.36
    for y,z,a in LINKS:
        box((x,y,z),(.60,.135,.045),'track',.008,(a,0,0)); box((x,y-.03*math.sin(a),z+.03*math.cos(a)) if False else (x,y,z),(.50,.06,.075),'rubber',.006,(a,0,0))
        for q in(-1,1): box((x+q*.27,y,z),(.05,.150,.06),'track',.006,(a,0,0))
    for y in(-2.55,-1.62,-.72,.18,1.08,1.98):
        for off in(-.14,.14): cyl((x+off,y,.43),(1,0,0),.40,.22,'rubber',n=40); cyl((x+off+s_*.06,y,.43),(s_,0,0),.31,.12,'hubs',n=32)
        cyl((x+s_*.26,y,.43),(s_,0,0),.10,.10,'hubs',n=20)
        for k in range(10): t=k*math.pi/5; cyl((x+s_*.275,y+.20*math.cos(t),.43+.20*math.sin(t)),(s_,0,0),.016,.03,'steel',n=6)
    for y,z,r in((-3.30,.62,.34),(3.32,.62,.35)):
        cyl((x,y,z),(1,0,0),r,.50,'hubs',n=36); cyl((x+s_*.27,y,z),(s_,0,0),.12,.08,'hubs',n=20)
        if y>0:
            for k in range(12): t=k*math.pi/6; box((x+s_*.20,y+(r+.01)*math.cos(t),z+(r+.01)*math.sin(t)),(.06,.07,.09),'hubs',.01,(t,0,0))
prism([(-3.62,1.02),(-3.40,.58),(-2.9,.46),(3.2,.46),(3.62,.9),(3.62,1.02)],-1.05,1.05,'belly',.02)
# every part of the tank rides on one handle
RIG=bpy.data.objects.new('rig',None); S.collection.objects.link(RIG); bpy.context.view_layer.update()
for o in COL['hull']+[PV]:
    if o.parent is None: o.parent=RIG; o.matrix_parent_inverse=RIG.matrix_world.inverted()

# ---------------- the car: a small silver hatchback lying across the road
simple('carpaint',os.environ.get('TF_CARCOL','#c4c9cc'),.3,.3); simple('carglass','#0d1114',.08,.2); simple('cartrim','#17181a',.6); simple('alloy','#8f9498',.35,.8); simple('tail','#b0481a',.3); simple('headl','#d9dde0',.15,.3)
n0=len(COL['hull'])
CARA=float(os.environ.get('TF_CARA','97')); CARX=float(os.environ.get('TF_CARX','0'))     # how far off the road's middle the road's own car picture sits, in metres
prism([(-2.05,.34),(-2.05,.60),(-1.96,.78),(-1.15,.90),(-1.00,.95),(1.74,.95),(2.00,.90),(2.05,.56),(2.05,.34)],-.86,.86,'carpaint',.05)     # body to the waistline
bot_=[(-.82,-1.04,.945),(.82,-1.04,.945),(.82,1.72,.945),(-.82,1.72,.945)]; top_=[(-.66,-.40,1.42),(.66,-.40,1.42),(.66,1.14,1.44),(-.66,1.14,1.44)]
loft(bot_,top_,'carglass',.01)                                                                       # glass all round
box((0,.37,1.445),(1.34,1.58,.035),'carpaint',.014)                                                  # roof
for s_ in(-1,1): box((s_*.74,.41,1.19),(.05,.07,.52),'carpaint',.01,(0,-s_*.31,0))                     # door pillars
box((0,-1.56,.915),(1.5,.012,.012),'cartrim',.002); box((0,-2.06,.50),(1.5,.05,.20),'cartrim',.02); box((0,2.06,.50),(1.6,.05,.20),'cartrim',.02); box((0,2.07,.78),(.52,.02,.12),'headl',.006)
for s_ in(-1,1):
    box((s_*.62,-2.01,.72),(.36,.10,.13),'headl',.03); box((s_*.70,2.03,.86),(.26,.08,.20),'tail',.03)
    for y_ in(-1.32,1.30): cyl((s_*.80,y_,.31),(s_,0,0),.31,.22,'cartrim',n=36); cyl((s_*.86,y_,.31),(s_,0,0),.21,.12,'alloy',n=28)
    box((s_*.93,-.72,1.00),(.12,.20,.13),'carpaint',.03)
CAR=COL['hull'][n0:]; del COL['hull'][n0:]; bpy.context.view_layer.update()   # so each part knows where it stands before it is turned into place
for o in CAR:      # enough points to crumple, and turned to lie across the road
    for m in list(o.modifiers): o.modifiers.remove(m)
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); 
    for k in range(4):
        long_=[e for e in bm.edges if e.calc_length()>.14]
        if not long_: break
        bmesh.ops.subdivide_edges(bm,edges=long_,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); o.select_set(False)
    # the road draws its car about 5.4 m long with its tail to the right, so this one is the same
    rot=Matrix.Translation((CARX,0,0))@Matrix.Rotation(math.radians(-CARA),4,'Z')@Matrix.Diagonal((1.3,1.3,1.15,1)); o.data.transform(rot@o.matrix_world); o.matrix_world=Matrix()
    for c_ in COL.values():
        if o in c_: c_.remove(o)
    for p_ in o.data.polygons: p_.use_smooth=False
REST=[[v.co.copy() for v in o.data.vertices] for o in CAR]
print('car',[tuple(round(q,2) for q in bb(o)[1]) for o in CAR[:2]],len(CAR),sum(len(r) for r in REST))
import random; random.seed(4)
def nz(x,y): return math.sin(x*7.1+y*3.3)*.5+math.sin(x*13.7-y*9.1+1.3)*.3+math.sin(x*3.1+y*17.3+2.1)*.2
def crush(yf):
    """yf: where the tank's leading track edge is. Everything it has passed is pressed down to what fits under it."""
    for o,R in zip(CAR,REST):
        glass=o.data.materials[0].name=='carglass'
        for v,r in zip(o.data.vertices,R):
            c=ss((r.y-yf)/1.5+.08); ax=abs(r.x-CARX*0)
            cap=.26 if 1.02<ax<1.70 else .50+.30*(1-ss((r.y-yf-2.0)/2.6)) if ax<=1.02 else .26+(ax-1.70)*1.5
            cap+=.035*nz(r.x*2,r.y*2)*c
            z=r.z if r.z<=cap else cap+(r.z-cap)*(.07 if not glass else .0)
            v.co=(r.x+c*.03*nz(r.y*3,r.z*4), r.y*(1+.10*c)+c*.03*nz(r.x*3,r.z*5), r.z+(z-r.z)*c)
        o.data.update()

# ---------------- ground, sky, where the tank is at each moment
LANE=4.02   # the road's width in metres at the scale the road tank is drawn
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m,t,bs=nodes('mud'); NN=t.nodes.new; L=t.links.new
img=bpy.data.images.load(os.path.join(ROOT,'site','tank','ground-mud.webp')); tx=NN('ShaderNodeTexImage'); tx.image=img; geo=NN('ShaderNodeNewGeometry'); mp=NN('ShaderNodeMapping'); L(geo.outputs['Position'],mp.inputs[0])
mp.inputs['Location'].default_value=(.5,0,0); mp.inputs['Scale'].default_value=(1/LANE,-1/(LANE*2),1); L(mp.outputs[0],tx.inputs[0])
gain=NN('ShaderNodeMix'); gain.data_type='RGBA'; gain.blend_type='MULTIPLY'; gain.inputs[0].default_value=1; ci=[q for q in gain.inputs if q.type=='RGBA']; L(tx.outputs[0],ci[0]); ci[1].default_value=tuple(float(q) for q in os.environ.get('TF_MUD','.207,.203,.172').split(','))+(1,)
def val(v=0):
    n=NN('ShaderNodeValue'); n.outputs[0].default_value=v; return n
def mth(op,a,b=None):
    n=NN('ShaderNodeMath'); n.operation=op
    for i_,q in enumerate((a,b)):
        if q is None: continue
        if hasattr(q,'links'): L(q,n.inputs[i_])
        else: n.inputs[i_].default_value=q
    return n.outputs[0]
def rng(src,a,z,lo=1,hi=0):
    n=NN('ShaderNodeMapRange'); n.clamp=True; n.interpolation_type='SMOOTHSTEP'; n.inputs[1].default_value=a; n.inputs[2].default_value=z; n.inputs[3].default_value=lo; n.inputs[4].default_value=hi; L(src,n.inputs[0]); return n.outputs[0]
KV,KF,YC,TYV=val(),val(),val(),val(99); sp=NN('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sp.inputs[0]); ax=mth('ABSOLUTE',sp.outputs[0]); dy=mth('SUBTRACT',sp.outputs[1],YC.outputs[0])
dist=mth('SQRT',mth('ADD',mth('MULTIPLY',sp.outputs[0],sp.outputs[0]),mth('MULTIPLY',dy,dy))); rad=rng(dist,6.5,11.5); lane=rng(ax,LANE/2-.04,LANE/2+.06)
al=mth('ADD',mth('MULTIPLY',lane,mth('ADD',mth('SUBTRACT',1,KV.outputs[0]),mth('MULTIPLY',KV.outputs[0],rad))),mth('MULTIPLY',mth('MULTIPLY',mth('SUBTRACT',1,lane),rad),KF.outputs[0]))
# beside the road: the same earth, a little greener and darker. Behind the tank: two pressed bands where its tracks ran
fld=NN('ShaderNodeMix'); fld.data_type='RGBA'; fld.blend_type='MULTIPLY'; L(mth('SUBTRACT',1,lane),fld.inputs[0]); fi=[q for q in fld.inputs if q.type=='RGBA']; L(next(o for o in gain.outputs if o.type=='RGBA'),fi[0]); fi[1].default_value=(.78,.9,.62,1)
rut=mth('MULTIPLY',mth('MULTIPLY',rng(ax,1.02,1.10,0,1),rng(ax,1.62,1.70,1,0)),rng(mth('SUBTRACT',sp.outputs[1],TYV.outputs[0]),-3.3,-2.9,0,1))
rm=NN('ShaderNodeMix'); rm.data_type='RGBA'; rm.blend_type='MULTIPLY'; L(mth('MULTIPLY',rut,.9),rm.inputs[0]); ri=[q for q in rm.inputs if q.type=='RGBA']; L(next(o for o in fld.outputs if o.type=='RGBA'),ri[0]); ri[1].default_value=(.62,.6,.58,1)
L(next(o for o in rm.outputs if o.type=='RGBA'),bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.95
bp=NN('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.06; L(mth('MULTIPLY',rut,-1),bp.inputs['Height']); L(bp.outputs[0],bs.inputs['Normal'])
trg=NN('ShaderNodeBsdfTransparent'); mxg=NN('ShaderNodeMixShader'); L(al,mxg.inputs[0]); L(trg.outputs[0],mxg.inputs[1]); L(bs.outputs[0],mxg.inputs[2]); L(mxg.outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,0)); G=bpy.context.object; G.scale=(120,400,1); G.data.materials.append(m)
HX=3.5    # centre to the hull's leading edge, as the road measures it (TK_CHIEF.front)
def pose(p):
    """p 0..1: the tank drives from well before the car to well past it, rearing up over it and dropping off the far side"""
    Ty=4.0+HX-14.2*p; yf=Ty-HX; A=Ty+3.2; B=Ty-3.2
    d=max(0,.9-yf); hc=.36+1.0*math.exp(-d/1.7)
    u=ss((1.25-yf)/.7); v=ss((A+1.4)/.9); w=ss((.5-Ty)/1.0)
    s1=-hc/max(A,1.2); s2=-hc/min(B,-1.2)
    bo=max(0,-1.2-A); bn=.035*math.exp(-bo/1.1)*math.sin(bo*4.2) if A<-1.2 else 0
    z=lambda y:u*v*1.35*((1-w)*s1*(y-A)+w*s2*(y-B)); sl=u*v*1.35*((1-w)*s1+w*s2)+bn
    RIG.location=(0,Ty,max(0,z(Ty))+abs(bn)*1.2); RIG.rotation_euler=(math.atan(sl),0,0); PV.rotation_euler=(0,0,math.radians(TUR0+(TUR1-TUR0)*p)); crush(yf); fly(yf); k=swing(p); KV.outputs[0].default_value=k; KF.outputs[0].default_value=ss(k/.5); YC.outputs[0].default_value=Ty*(1-.55*k); TYV.outputs[0].default_value=Ty; return Ty
TUR0,TUR1=[float(q) for q in os.environ.get('TF_TUR','15,15').split(',')]   # where the road has the turret pointing as the film takes over and hands back
cam.type='ORTHO'; cam.ortho_scale=15
def swing(p): return ss((p-.06)/.22)*(1-ss((p-.74)/.2))
def camera(p):
    """straight down with the page's own axes (right is +X, up is +Y) at both ends; in between it comes down on the tank's sunlit side to a low front three-quarter view, level with the ground, drifting toward the car"""
    k=swing(p); el=math.radians(90-76*k); az=math.radians(35*k); Ty=4.0+HX-14.2*p; tgt=V((0,Ty*(1-.55*k),1.1*k)); cam.ortho_scale=15-4.4*k
    pos=tgt+V((-math.cos(el)*math.cos(az),-math.cos(el)*math.sin(az),math.sin(el)))*40; f=(tgt-pos).normalized(); a=k*math.pi/2; up0=V((0,math.cos(a),math.sin(a)))
    rt=f.cross(up0).normalized(); up=rt.cross(f); CAM.location=pos; CAM.rotation_euler=Matrix((rt,up,-f)).transposed().to_euler()
# ---------------- what flies off: shards on simple ballistic paths, and dust that swells and thins. Both depend only on where the tank is, so the film can be scrubbed either way
simple('shardglass','#9fb4b8',.1,.1); S.cycles.transparent_max_bounces=24
dm,dt_,db=nodes('dust'); DN=dt_.nodes.new; DL=dt_.links.new; oi=DN('ShaderNodeObjectInfo'); lw=DN('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5
inv=DN('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; DL(lw.outputs['Facing'],inv.inputs[1]); pw=DN('ShaderNodeMath'); pw.operation='POWER'; DL(inv.outputs[0],pw.inputs[0]); pw.inputs[1].default_value=1.6
mu=DN('ShaderNodeMath'); mu.operation='MULTIPLY'; DL(pw.outputs[0],mu.inputs[0]); DL(oi.outputs['Alpha'],mu.inputs[1]); db.inputs['Base Color'].default_value=lin('#6f6353'); db.inputs['Roughness'].default_value=1
tr=DN('ShaderNodeBsdfTransparent'); mxd=DN('ShaderNodeMixShader'); DL(mu.outputs[0],mxd.inputs[0]); DL(tr.outputs[0],mxd.inputs[1]); DL(db.outputs[0],mxd.inputs[2]); DL(mxd.outputs[0],next(n for n in dt_.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
SH=[]; PF=[]
for i_ in range(30):
    o_=V((random.uniform(-1.9,1.9)+CARX,random.uniform(-.75,.75),random.uniform(.45,1.3))); sx_=1 if o_.x>CARX else -1
    v_=V((sx_*random.uniform(.5,2.2),random.uniform(-1.0,.8),random.uniform(1.0,3.2))); sz=random.uniform(.08,.34)
    bpy.ops.mesh.primitive_cube_add(size=1); ob=bpy.context.object; ob.scale=(sz,sz*random.uniform(.5,1.6),sz*random.uniform(.08,.5)); ob.data.materials.append(MATS[random.choice(['shardglass','shardglass','carpaint','cartrim','tail','carpaint'])])
    SH.append((ob,o_,v_,V((random.random(),random.random(),random.random())).normalized(),random.uniform(4,11),random.uniform(-.2,.6)))
for i_ in range(34):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); ob=bpy.context.object; ob.data.materials.append(dm); [setattr(q,'use_smooth',True) for q in ob.data.polygons]; ob.visible_shadow=False
    PF.append((ob,V((random.choice((-1,1))*random.uniform(1.3,2.3)+CARX,random.uniform(-.9,.9),.25)),random.uniform(-.3,1.6),random.uniform(.7,1.3),V((random.uniform(-.5,.5),random.uniform(-.3,.6),random.uniform(.25,.6)))))
def fly(yf):
    for ob,o_,v_,ax,spin,lag in SH:
        tau=(o_.y+.55-yf)/2.0-lag*.25                     # seconds since the track reached this piece, at walking pace
        if tau<=0: ob.scale=(0,0,0); continue
        if ob.scale.x==0: ob.scale=ob.get('s') or (.1,.1,.03)
        tl=(v_.z+math.sqrt(v_.z*v_.z+2*9.8*o_.z))/9.8; t=min(tau,tl); pos=o_+v_*t+V((0,0,-4.9*t*t)); pos.z=max(pos.z,.02)
        ob.location=pos; ob.rotation_euler=Matrix.Rotation(spin*t,3,ax).to_euler()
    for ob,o_,lag,size,dr in PF:
        age=((o_.y+.6-yf)/2.0-lag)/2.4
        if age<=0 or age>=1: ob.scale=(0,0,0); continue
        r_=size*(.35+1.5*math.sqrt(age)); ob.scale=(r_,r_,r_*.75); ob.location=o_+dr*age*2.4+V((0,0,r_*.3)); ob.color=(1,1,1,.8*(1-age)**1.2*min(1,age*8))
for ob,*_ in SH: ob['s']=tuple(ob.scale)
if mode=='look':
    for i,p in enumerate((0,.14,.22,.34,.5,.66,.84,1)):
        pose(p); camera(p); shot(O+'look%d.png'%i,512,512,8)
elif mode=='sprite':
    for o in list(COL['hull'])+list(COL['turret'])+[q[0] for q in SH]+[q[0] for q in PF]: o.hide_render=True
    G.is_shadow_catcher=True; KV.outputs[0].default_value=1; KF.outputs[0].default_value=1; TYV.outputs[0].default_value=99
    cam.ortho_scale=6.87; CAM.location=(0,0,30); CAM.rotation_euler=(0,0,math.radians(-CARA)); name=sys.argv[2]
    for j_ in range(12):
        crush(.88-2.88*j_/10 if j_<11 else -14); S.render.resolution_x=300; S.render.resolution_y=577; S.cycles.samples=__import__('tfgpu').spp(24); S.render.filepath=O+'%s_%02d.png'%(name,j_); bpy.ops.render.render(write_still=True)
elif mode=='film':
    N,WW,HH,SPP=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
    for i in range(N):
        if len(sys.argv)>6 and i not in map(int,sys.argv[6].split(',')): continue
        p=i/(N-1); pose(p); camera(p); shot(O+'f%03d.png'%i,WW,HH,SPP)
print('DONE',mode)
