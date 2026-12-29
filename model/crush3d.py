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
import chieftain; chieftain.CUR='hull'      # new parts join the hull (the helpers read the model's own setting)
simple('hubs','#59605c',.6,.4); simple('belly','#3b3f3c',.8)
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
simple('carpaint','#c4c9cc',.3,.3); simple('carglass','#0d1114',.08,.2); simple('cartrim','#17181a',.6); simple('alloy','#8f9498',.35,.8); simple('tail','#8e1410',.3); simple('headl','#d9dde0',.15,.3)
n0=len(COL['hull'])
prism([(-2.05,.34),(-2.05,.62),(-1.93,.80),(-1.10,.93),(-.55,1.40),(.90,1.46),(1.72,1.22),(2.00,.96),(2.05,.56),(2.05,.34)],-.86,.86,'carpaint',.05)
prism([(-1.02,.95),(-.53,1.375),(.88,1.435),(1.66,1.21),(1.70,.97)],-.868,.868,'carglass',.01)
for y_ in(-.50,.22,.95): box((0,y_,1.16),(1.75,.09,.50),'carpaint',.02,(.0 if y_>-.4 else -.72,0,0))
box((0,-.80,1.165),(1.52,.012,.62),'carglass',.004,(-.705+math.pi/2,0,0)); box((0,1.31,1.33),(1.50,.012,.50),'carglass',.004,(.29+math.pi/2,0,0))
box((0,-2.06,.50),(1.5,.04,.20),'cartrim',.02); box((0,2.06,.50),(1.6,.04,.20),'cartrim',.02); box((0,2.065,.78),(.52,.02,.12),'headl',.006)
for s_ in(-1,1):
    box((s_*.62,-2.0,.72),(.36,.10,.13),'headl',.03); box((s_*.70,2.02,.92),(.26,.08,.26),'tail',.03)
    for y_ in(-1.32,1.30): cyl((s_*.80,y_,.31),(s_,0,0),.31,.22,'cartrim',n=36); cyl((s_*.86,y_,.31),(s_,0,0),.21,.12,'alloy',n=28)
    box((s_*.93,-.62,1.02),(.12,.20,.13),'carpaint',.03)
CAR=COL['hull'][n0:]; del COL['hull'][n0:]
for o in CAR:      # enough points to crumple, and turned to lie across the road
    for m in list(o.modifiers): o.modifiers.remove(m)
    bpy.context.view_layer.objects.active=o; o.select_set(True)
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); 
    for k in range(4):
        long_=[e for e in bm.edges if e.calc_length()>.14]
        if not long_: break
        bmesh.ops.subdivide_edges(bm,edges=long_,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); o.select_set(False)
    rot=Matrix.Rotation(math.radians(97),4,'Z'); o.data.transform(rot@o.matrix_world); o.matrix_world=Matrix(); 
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
            c=ss((r.y-yf)/.55+.15); ax=abs(r.x)
            cap=.26 if 1.02<ax<1.70 else .50 if ax<=1.02 else .26+(ax-1.70)*1.5
            cap+=.05*nz(r.x*2,r.y*2)*c
            z=r.z if r.z<=cap else cap+(r.z-cap)*(.07 if not glass else .0)
            v.co=(r.x+c*.05*nz(r.y*3,r.z*4), r.y*(1+.10*c)+c*.04*nz(r.x*3,r.z*5), r.z+(z-r.z)*c)
        o.data.update()

# ---------------- ground, sky, where the tank is at each moment
LANE=4.02   # the road's width in metres at the scale the road tank is drawn
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m,t,bs=nodes('mud'); NN=t.nodes.new; L=t.links.new
img=bpy.data.images.load(os.path.join(ROOT,'site','tank','ground-mud.webp')); tx=NN('ShaderNodeTexImage'); tx.image=img; geo=NN('ShaderNodeNewGeometry'); mp=NN('ShaderNodeMapping'); L(geo.outputs['Position'],mp.inputs[0])
mp.inputs['Location'].default_value=(.5,0,0); mp.inputs['Scale'].default_value=(1/LANE,-1/(LANE*2),1); L(mp.outputs[0],tx.inputs[0])
gain=NN('ShaderNodeMix'); gain.data_type='RGBA'; gain.blend_type='MULTIPLY'; gain.inputs[0].default_value=1; ci=[q for q in gain.inputs if q.type=='RGBA']; L(tx.outputs[0],ci[0]); ci[1].default_value=tuple(float(q) for q in os.environ.get('TF_MUD','.207,.203,.172').split(','))+(1,)
L(next(o for o in gain.outputs if o.type=='RGBA'),bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.95
simple('soil','#2a1d13',.95)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-.2)); G=bpy.context.object; G.scale=(LANE,400,.4); G.data.materials.append(m); G.data.materials.append(MATS['soil'])
for f_ in G.data.polygons: f_.material_index=0 if f_.normal.z>.5 else 1
HX=3.5    # centre to the hull's leading edge, as the road measures it (TK_CHIEF.front)
def pose(p):
    """p 0..1: the tank drives from well before the car to well past it, rearing up over it and dropping off the far side"""
    Ty=4.0+HX-14.2*p; yf=Ty-HX; A=Ty+3.2; B=Ty-3.2
    d=max(0,.9-yf); hc=.34+.85*math.exp(-d/1.3)
    u=ss((1.25-yf)/.7); v=ss((A+1.4)/.9); w=ss((.5-Ty)/1.0)
    s1=-hc/max(A,1.2); s2=-hc/min(B,-1.2)
    z=lambda y:u*v*((1-w)*s1*(y-A)+w*s2*(y-B)); sl=u*v*((1-w)*s1+w*s2)
    RIG.location=(0,Ty,max(0,z(Ty))); RIG.rotation_euler=(math.atan(sl),0,0); PV.rotation_euler=(0,0,math.radians(TUR0+(TUR1-TUR0)*p)); crush(yf); return Ty
TUR0,TUR1=[float(q) for q in os.environ.get('TF_TUR','15,15').split(',')]   # where the road has the turret pointing as the film takes over and hands back
cam.type='ORTHO'; cam.ortho_scale=15
def swing(p): return ss((p-.06)/.22)*(1-ss((p-.74)/.2))
def camera(p):
    """straight down with the page's own axes (right is +X, up is +Y) at both ends; in between it comes down on the tank's sunlit side until the tank is side-on, nose to the right"""
    k=swing(p); el=math.radians(90-78*k); Ty=4.0+HX-14.2*p; tgt=V((0,Ty,1.0*k))
    pos=tgt+V((-math.cos(el),0,math.sin(el)))*40; f=(tgt-pos).normalized(); a=k*math.pi/2; up0=V((0,math.cos(a),math.sin(a)))
    rt=f.cross(up0).normalized(); up=rt.cross(f); CAM.location=pos; CAM.rotation_euler=Matrix((rt,up,-f)).transposed().to_euler()
if mode=='look':
    for i,p in enumerate((0,.14,.22,.34,.5,.66,.84,1)):
        pose(p); camera(p); shot(O+'look%d.png'%i,512,512,8)
elif mode=='film':
    N,WW,HH,SPP=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
    for i in range(N):
        if len(sys.argv)>6 and i not in map(int,sys.argv[6].split(',')): continue
        p=i/(N-1); pose(p); camera(p); shot(O+'f%03d.png'%i,WW,HH,SPP)
print('DONE',mode)
