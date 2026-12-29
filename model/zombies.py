"""Overhead 3D zombies for the Tactica's road: one jointed figure, four outfits, posed and rendered frame by frame.
Usage: python3 zombies.py <who 0-3> preview|sheet|final     Facing up the page, +x right, metres, sun as the vehicle sprites."""
import sys,os,math,random
import numpy as np, bpy
from mathutils import noise as NZ, Vector
WHO=int(sys.argv[1]); MODE=sys.argv[2]; O=os.environ.get('TF_OUT','/home/user/tanksforthat-website/work/zed/'); os.makedirs(O,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
A=np.array
LOOK=[dict(shirt=(.035,.080,.17),shirt2=(.060,.105,.19),legs=(.085,.050,.030),hair=(.022,.016,.011),bald=.25,skin=(.17,.20,.125),build=1.05,long=0,vest=0),
      dict(shirt=(.33,.27,.15),shirt2=(.20,.16,.085),legs=(.035,.050,.095),hair=(.05,.040,.028),bald=.75,skin=(.21,.27,.17),build=1.0,long=0,vest=0),
      dict(shirt=(.27,.25,.22),shirt2=(.15,.13,.11),legs=(.030,.030,.034),hair=(.050,.022,.012),bald=0,skin=(.24,.27,.20),build=.90,long=1,vest=0),
      dict(shirt=(.050,.055,.050),shirt2=(.08,.08,.07),legs=(.045,.050,.040),hair=(.016,.014,.012),bald=0,skin=(.18,.22,.15),build=1.10,long=0,vest=1)][WHO]
B=LOOK['build']; rnd=random.Random(WHO+5)
# ---------- skeleton, T-pose
J={'pelvis':(None,(0,0,.95),(0,0,1.10)),'chest':('pelvis',(0,0,1.10),(0,0,1.45)),'head':('chest',(0,.0,1.47),(0,.02,1.74))}
for s,n in((1,'R'),(-1,'L')):
    J['ua'+n]=('chest',(.19*s*B,0,1.42),(.47*s,0,1.42)); J['fa'+n]=('ua'+n,(.47*s,0,1.42),(.73*s,0,1.42)); J['ha'+n]=('fa'+n,(.73*s,0,1.42),(.91*s,0,1.42))
    J['th'+n]=('pelvis',(.10*s,0,.93),(.10*s,0,.50)); J['sh'+n]=('th'+n,(.10*s,0,.50),(.10*s,0,.09)); J['ft'+n]=('sh'+n,(.10*s,0,.09),(.10*s,.17,.04))
BN=list(J)
# ---------- geometry helpers: overlapping blobs, fused by a voxel remesh
def blob(c,r,nu=18,nv=12,rot=0):
    c=A(c,float); r=A(r if hasattr(r,'__len__') else(r,)*3,float); u=np.linspace(0,2*math.pi,nu,endpoint=False); v=np.linspace(0,math.pi,nv+1)[1:-1]
    p=[(0,0,1)]+[(math.sin(b)*math.cos(a),math.sin(b)*math.sin(a),math.cos(b)) for b in v for a in u]+[(0,0,-1)]; P=A(p)*r
    if rot: k,q=math.cos(rot),math.sin(rot); P=P@A([[k,q,0],[-q,k,0],[0,0,1]])
    P=P+c; F=[(0,1+i,1+(i+1)%nu) for i in range(nu)]
    for j in range(nv-2): F+=[(1+j*nu+i,1+(j+1)*nu+i,1+(j+1)*nu+(i+1)%nu,1+j*nu+(i+1)%nu) for i in range(nu)]
    e=len(P)-1; b=1+(nv-2)*nu; F+=[(b+(i+1)%nu,b+i,e) for i in range(nu)]; return P,F
def chain(a,b,ra,rb,flat=(1,1,1)):
    a,b=A(a,float),A(b,float); L=np.linalg.norm(b-a); n=max(2,int(L/(min(ra,rb)*.30))+1); return [blob(a+(b-a)*t,A(flat)*(ra+(rb-ra)*t),14,9) for t in np.linspace(0,1,n)]
def fuse(name,parts,mat,vox,smooth=4,disp=None):
    V=[];F=[];o=0
    for P,f in parts: V.append(P); F+=[tuple(i+o for i in q) for q in f]; o+=len(P)
    m=bpy.data.meshes.new(name); m.from_pydata(np.concatenate(V).tolist(),[],F); ob=bpy.data.objects.new(name,m); S.collection.objects.link(ob)
    k=ob.modifiers.new('r','REMESH'); k.mode='VOXEL'; k.voxel_size=vox; k.use_smooth_shade=True; k=ob.modifiers.new('s','SMOOTH'); k.factor=.5; k.iterations=smooth
    e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2=bpy.data.meshes.new_from_object(e); ob.modifiers.clear(); ob.data=m2; m2.materials.clear(); m2.materials.append(mat)
    n=len(m2.vertices); R=np.empty(n*3,'f4'); m2.vertices.foreach_get('co',R); R=R.reshape(-1,3).astype(float)
    if disp:
        N=np.empty(n*3,'f4'); m2.vertices.foreach_get('normal',N); N=N.reshape(-1,3); R=R+N*A([disp(p) for p in R])[:,None]
    at=m2.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',R.astype('f4').ravel()); m2.polygons.foreach_set('use_smooth',[True]*len(m2.polygons)); PARTS.append((ob,R,weights(R))); return ob
def weights(P):
    W=np.zeros((len(P),len(BN)))
    for i,n in enumerate(BN):
        a,b=A(J[n][1]),A(J[n][2]); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); D=np.linalg.norm(P-(a+t[:,None]*d),axis=1); w=1/(D**2+2e-4)**2.6
        x=P[:,0]*(1 if n[-1]=='R' else -1)
        if n[:2]in('th','sh','ft'): w*=np.clip((x+.02)/.04,0,1)*np.clip((1.10-P[:,2])/.14,0,1)
        if n[:2]in('ua','fa','ha'): w*=np.clip((x-.13)/.09,0,1)
        if n=='head': w*=np.clip((P[:,2]-1.44)/.06,0,1)*(abs(P[:,0])<.17)
        if n in('chest','pelvis'): w*=np.where(abs(P[:,0])>.33,0,1)*np.where((P[:,2]<.80),0,1)
        W[:,i]=w
    if LOOK['long']: pass
    s=W.sum(1,keepdims=True); s[s==0]=1; return W/s
PARTS=[]
# ---------- materials, painted in rest space so nothing swims between frames
def mat(name,c1,c2,rough,scale,bump,bs,stain=None,stripes=None,strand=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=rough
    at=N.new('ShaderNodeAttribute'); at.attribute_name='rest'; co=at.outputs['Vector']
    def nz(sc,det=5,vec=co,rg=.6):
        q=N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=det; q.inputs['Roughness'].default_value=rg; L.new(vec,q.inputs['Vector']); return q.outputs[0]
    def ramp(x,a,z):
        r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=z; L.new(x,r.inputs[0]); return r.outputs[0]
    def mix(f,a,z):
        q=N.new('ShaderNodeMix'); q.data_type='RGBA'; L.new(f,q.inputs[0])
        for i,c in((6,a),(7,z)):
            if isinstance(c,tuple): q.inputs[i].default_value=(*c,1)
            else: L.new(c,q.inputs[i])
        return q.outputs[2]
    v=co
    if strand: mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,.7,1.2); L.new(co,mp.inputs['Vector']); v=mp.outputs[0]
    c=mix(ramp(nz(scale,vec=v),.36,.64),c1,c2)
    if stripes:
        sp=N.new('ShaderNodeSeparateXYZ'); L.new(co,sp.inputs[0])
        def band(o,lo,hi,ab=True):
            x=sp.outputs[o]
            if ab: q=N.new('ShaderNodeMath'); q.operation='ABSOLUTE'; L.new(x,q.inputs[0]); x=q.outputs[0]
            g=N.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=lo; L.new(x,g.inputs[0]); l=N.new('ShaderNodeMath'); l.operation='LESS_THAN'; l.inputs[1].default_value=hi; L.new(x,l.inputs[0]); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(g.outputs[0],k.inputs[0]); L.new(l.outputs[0],k.inputs[1]); return k.outputs[0]
        c=mix(band(0,.085,.130),c,(.62,.62,.56)); c=mix(band(2,1.10,1.15,False),c,(.62,.62,.56))
    if stain:
        c=mix(ramp(nz(4.2,6,rg=.7),.47,.62),c,stain); c=mix(ramp(nz(9.5,6,rg=.75),.60,.68),c,tuple(x*.35 for x in stain))
    L.new(c,b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.012; L.new(nz(bs,6,vec=v),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
sk=LOOK['skin']; dirt=(.034,.022,.014)
sk=tuple(x*.74 for x in sk)
SKIN=mat('skin',sk,tuple(x*y for x,y in zip(sk,(.62,.66,.70))),.55,11,.5,38,(sk[0]*.62,sk[1]*.40,sk[2]*.38))
SHIRT=mat('shirt',LOOK['shirt'],LOOK['shirt2'],.85,6,.75,17,dirt); LEGS=mat('legs',LOOK['legs'],tuple(x*1.7 for x in LOOK['legs']),.85,7,.7,18,dirt)
HAIR=mat('hair',LOOK['hair'],tuple(x*2.4 for x in LOOK['hair']),.45,42,1,60,strand=True); BOOT=mat('boot',(.022,.018,.014),(.045,.036,.028),.5,14,.5,30); EYE=mat('eye',(.72,.70,.55),(.55,.50,.36),.25,20,0,5); DARK=mat('dark',(.018,.010,.008),(.030,.012,.010),.4,20,0,5)
VEST=mat('vest',(.68,.135,.012),(.46,.085,.010),.7,6,.7,17,(.10,.055,.025),stripes=True)
# ---------- body
def fold(k,s): return lambda p: k*(1-2.4*abs(NZ.noise(Vector((p[0]*s,p[1]*s,p[2]*s*.8+p[0]*s*.7+WHO*7)))))
hx,hy,hz=0,.040,1.622
head=[blob((hx,hy-.012,hz+.012),(.079,.098,.098),28,20),blob((hx,hy+.030,hz-.055),(.058,.066,.060)),blob((hx,hy+.052,hz-.098),(.036,.036,.026)),blob((hx,hy+.099,hz-.022),(.013,.022,.024)),blob((hx,hy+.084,hz+.022),(.052,.020,.013))]
for s in(1,-1): head+=[blob((s*.081,hy-.008,hz-.015),(.013,.024,.032)),blob((s*.047,hy+.062,hz-.036),(.020,.022,.017))]
neck=chain((0,.0,1.42),(0,.012,1.56),.060,.055)
fuse('head',head+neck,SKIN,.0065,3)
fuse('eyes',[blob((s*.030,hy+.085,hz-.006),.0145) for s in(1,-1)],EYE,.003,1); fuse('mouth',[blob((0,hy+.086,hz-.068),(.026,.016,.012))]+[blob((s*.030,hy+.081,hz-.007),(.022,.014,.015)) for s in(1,-1)],DARK,.003,1)
if LOOK['bald']<.7:
    cap=[blob((0,hy-.024,hz+.030),(.087,.100,.094),28,20)]
    if LOOK['long']: cap+=[blob((0,hy-.075,hz-.04),(.082,.052,.10)),blob((.05,hy-.085,hz-.14),(.045,.032,.11)),blob((-.055,hy-.080,hz-.13),(.042,.034,.12)),blob((.078,hy-.012,hz-.05),(.018,.05,.095)),blob((-.078,hy-.012,hz-.05),(.018,.05,.085))]
    fuse('hair',cap,HAIR,.006,2,lambda p: .010*NZ.noise(Vector((p[0]*70,p[1]*16,p[2]*22)))-(.020 if LOOK['bald'] and NZ.noise(Vector((p[0]*17,p[1]*17,4)))>.12 else 0))
else: fuse('fringe',[blob((0,hy-.050,hz-.012),(.084,.070,.050),24,14)],HAIR,.006,2,lambda p:.007*NZ.noise(Vector((p[0]*60,p[1]*30,p[2]*30))))
arms=[]
for s in(1,-1):
    arms+=chain((s*.30,0,1.42),(s*.47,0,1.42),.044*B,.038*B)+chain((s*.47,0,1.42),(s*.56,-.002,1.42),.040*B,.041*B)+chain((s*.56,0,1.42),(s*.735,0,1.42),.041*B,.026)
    arms+=chain((s*.74,0,1.42),(s*.815,.002,1.418),.026,.036,(1,1.05,.55))
    for i,(y,l,a) in enumerate(((.032,.076,.20),(.012,.088,.06),(-.010,.082,-.08),(-.031,.064,-.24))):
        p=(s*.825,y,1.418); q=(s*(.825+l*.55*math.cos(a)),y+l*.55*math.sin(a),1.412); e=(s*(.825+l*math.cos(a)),y+l*math.sin(a)*1.05,1.392); arms+=chain(p,q,.0115,.0105)+chain(q,e,.0105,.008)
    arms+=chain((s*.765,.030,1.415),(s*.800,.066,1.405),.014,.012)+chain((s*.800,.066,1.405),(s*.835,.082,1.395),.012,.009)
fuse('arms',arms,SKIN,.0055,2,lambda p:.0025*NZ.noise(Vector((p[0]*24,p[1]*60,p[2]*60))))
tor=[]
def rings(t,k=0,dz=.02,h=.062):
    t=A(t); return [blob((0,np.interp(z,t[:,0],t[:,3]),z),(np.interp(z,t[:,0],t[:,1])*B+k,np.interp(z,t[:,0],t[:,2])*B+k,h),26,14) for z in np.arange(t[0,0],t[-1,0]+.001,dz)]
tor+=rings(((.90,.150,.105,0),(.96,.155,.108,0),(1.02,.150,.105,0),(1.08,.146,.102,0),(1.14,.150,.105,0),(1.20,.158,.110,0),(1.26,.168,.114,0),(1.32,.176,.114,-.004),(1.38,.176,.104,-.008)))
tor+=[blob((0,-.018,1.43),(.115*B,.075,.045))]
sl=.40 if not LOOK['long'] else .56
for s in(1,-1): tor+=chain((s*.15*B,-.006,1.405),(s*.24*B,0,1.418),.074*B,.066*B)+chain((s*.24*B,0,1.418),(s*sl,0,1.418),.064*B,.060*B)
hem=lambda p:(-.03 if (p[2]<.90 and NZ.noise(Vector((p[0]*16,p[1]*16,2+WHO)))>.0) or (abs(p[0])>sl+.01 and NZ.noise(Vector((p[1]*30,p[2]*30,WHO)))>.0) else 0)
ff=fold(.013,9); fuse('shirt',tor,SHIRT,.0085,3,lambda p:ff(p)+hem(p))
if LOOK['vest']:
    v=rings(((.98,.155,.108,0),(1.04,.152,.107,0),(1.10,.150,.106,0),(1.16,.152,.107,0),(1.22,.160,.111,0),(1.28,.170,.114,0),(1.34,.176,.112,-.005),(1.39,.166,.100,-.008)),.018)
    v+=[blob((s*.115*B,-.006,1.435),(.060,.088,.050)) for s in(1,-1)]; f2=fold(.009,8); fuse('vest',v,VEST,.0085,3,f2)
leg=[blob((0,0,.90),(.150*B,.108,.085),24,14)]
for s in(1,-1): leg+=chain((s*.085,0,.86),(s*.10,0,.50),.086*B,.064*B)+chain((s*.10,0,.50),(s*.10,-.004,.13),.066*B,.062*B)
f3=fold(.012,10); fuse('legs',leg,LEGS,.0085,3,f3)
bt=[]
for s in(1,-1): bt+=chain((s*.10,-.03,.055),(s*.105,.15,.045),.050,.046,(1,1,.95))+chain((s*.10,-.01,.06),(s*.10,-.01,.16),.050,.050)
fuse('boots',bt,BOOT,.008,2)
# ---------- posing: rotations relative to the parent, linear blend skinning, feet or back always on the ground
def rx(a): c,s=math.cos(a),math.sin(a); return A([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return A([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return A([[c,-s,0],[s,c,0],[0,0,1]])
D=math.radians
def arc(a,b):
    a,b=A(a,float),A(b,float); a/=np.linalg.norm(a); b/=np.linalg.norm(b); v=np.cross(a,b); c=a@b
    if c<-.999: return rz(math.pi)
    K=A([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def pose(P):
    T={}
    for n in BN:
        par,h,_=J[n]; h=A(h,float)
        if par is None: R=P['root']@P.get(n,np.eye(3)); T[n]=(R,A([0,0,1.0])); continue
        Rp,tp=T[par]; ph=A(J[par][1],float); T[n]=(Rp@P.get(n,np.eye(3)),tp+Rp@(h-ph))
    lo=9; out=[]
    for ob,R,W in PARTS:
        Q=np.zeros_like(R)
        for i,n in enumerate(BN):
            w=W[:,i]
            if w.max()<1e-4: continue
            r,t=T[n]; Q+=w[:,None]*((R-A(J[n][1]))@r.T+t)
        out.append((ob,Q)); lo=min(lo,np.percentile(Q[:,2],.05))
    al=np.concatenate([q for _,q in out]); c=A([*P.get('at',(0,0)),0.]); 
    if P.get('centre'): m=(al.min(0)+al.max(0))/2; c[:2]+=-m[:2]*P['centre']
    for ob,Q in out: ob.data.vertices.foreach_set('co',(Q+A([c[0],c[1],P.get('up',0)-lo])).astype('f4').ravel()); ob.data.update()
def armdir(s,fwd,out,up): return arc((s,0,0),(s*out,fwd,up))
def el(s,bend,tw=0): return rz(s*bend)@rx(tw)
SX=(1,-1)
ST=[dict(l=(1,.10,-.10),r=(.95,.28,-.22),drag=1,lean=17,tilt=6),dict(l=(.9,.35,-.35),r=(1,.05,.02),drag=-1,lean=21,tilt=-8),dict(l=(1,.22,-.05),r=(.9,.30,-.45),drag=1,lean=14,tilt=9),dict(l=(1,.16,-.28),r=(1,.18,-.08),drag=-1,lean=19,tilt=-5)][WHO]
def walk(p):
    a=2*math.pi*p; s=math.sin(a); c=math.cos(a); d=ST['drag']; P={'root':rz(D(3.5*s*d))@ry(D(4*s))}
    P['chest']=rz(D(-9*s))@rx(D(-ST['lean']-2.5*math.cos(2*a)))@ry(D(ST['tilt']*.5+3*c)); P['head']=ry(D(ST['tilt']+5*math.sin(a+.7)))@rx(D(ST['lean']*.45+3*c))@rz(D(-ST['tilt']+6*s))
    for g,n,k,q in((1,'R',ST['r'],0),(-1,'L',ST['l'],1.9)):
        P['ua'+n]=armdir(g,k[0],k[1]+.05*math.sin(a+q),k[2]+.10*math.sin(a+q+.6)+.16); P['fa'+n]=rz(D(g*(9+5*math.sin(a+q))))@ry(D(g*(-8+6*math.cos(a+q)))); P['ha'+n]=ry(D(g*(14+9*math.sin(a+q+1.2))))@rz(D(-g*8))
        w=s*g; amp=25 if g==d else 17; kn=max(0,math.cos(a)*g)*(38 if g==d else 14)+6; P['th'+n]=rx(D(amp*w+4))@ry(D(-g*3)); P['sh'+n]=rx(D(-kn)); P['ft'+n]=rx(D(kn*.4-amp*w*.5))@rz(D(-g*(8 if g==d else 24)))
    P['at']=(.022*s,-.10); return P
SIDE=(-1,1,-1,1)[WHO]    # which verge this one is thrown to
YAW=(34,-28,20,-40)[WHO]
#        lean  up  turn  chest head | arms: (fwd,out,up) R, L | thighs R,L knee R,L | splay
FALL=[(  6,.00,.05, 10, 14,(.75,.7,.35),(.8,.6,.30),( 18, -8),(20,16), 4),
      ( 32,.06,.25, 16, 22,(.95,.5,.60),(.9,.7,.45),( 42, 30),(34,48), 7),
      ( 62,.17,.55, 14, 20,(1.0,.6,.55),(.95,.75,.7),( 58, 44),(46,62),10),
      ( 84,.13,.85,  4,  6,(.8,.9,.75),(.7,.9,.9),( 40, 56),(40,58),13),
      ( 90,.00,1.0, -3, -5,(.35,.9,.62),(.35,1,.75),( 26, 34),(30,48),15),
      ( 90,.00,1.0,  0, -8,(.06,1,.45),(.05,.9,.82),( 11, 20),(14,36),17),
      ( 90,.00,1.0,  0,-10,(-.03,1,.30),(-.03,.85,.95),(  4, 13),( 6,28),18),
      ( 90,.00,1.0,  1, -8,(.10,1,.36),(-.03,.85,.90),(  4, 17),( 6,36),18)]
def fall(i):
    le,up,tn,ch,hd,ar,al,th,kn,sp=FALL[i]; m=(WHO%2)*2-1; k=min(1,i/4)
    if m>0: ar,al=al,ar; th=th[::-1]; kn=kn[::-1]
    P={'root':rz(D(SIDE*YAW*SIDE*tn))@rx(D(le)),'chest':rx(D(ch-(ST['lean'] if i==0 else 0)))@rz(D(m*5*k)),'head':rz(D(-m*24*k))@rx(D(hd-4)),'up':up,'centre':min(1,i/3),'at':(0,-.10*(1-k))}
    for g,n,a,t,q in((1,'R',ar,th[0],kn[0]),(-1,'L',al,th[1],kn[1])):
        P['ua'+n]=armdir(g,*a); P['fa'+n]=rz(D(g*(12+18*(1-k))))@ry(D(-g*(22 if a[2]>.6 else -10)*k)); P['ha'+n]=ry(D(g*10)); out=sp+(16 if q>20 and i>=4 else 0)
        P['th'+n]=rx(D(t))@ry(D(-g*out)); P['sh'+n]=rx(D(-q))@ry(D(g*(26 if q>20 and i>=4 else 0))); P['ft'+n]=rx(D(-38*k))@rz(D(-g*(16+26*k)))
    return P
# ---------- scene as the vehicle sprites
S.render.engine='CYCLES'; S.cycles.device='CPU'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); __import__('tfgpu').use(S); S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.threads_mode='FIXED'; S.render.threads=1
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.62,.72,.85,1); bg.inputs[1].default_value=.75; S.view_settings.exposure=.25
l=bpy.data.lights.new('s','SUN'); l.energy=4.6; l.color=(1,.95,.86); l.angle=.06; so=bpy.data.objects.new('s',l); so.rotation_euler=[D(a) for a in(-20,-18,0)]   # same direction as the vehicles, steeper, so a standing figure's shadow stays inside its cell
S.collection.objects.link(so)
g=bpy.data.meshes.new('g'); g.from_pydata([(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[],[(0,1,2,3)]); go=bpy.data.objects.new('g',g); S.collection.objects.link(go); go.is_shadow_catcher=True
cam=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',cam); S.collection.objects.link(CAM); S.camera=CAM; cam.type='ORTHO'; CELL=2.75; cam.ortho_scale=CELL; CAM.location=(0,0,20)
S.render.film_transparent=True; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
def shot(f,px,spp): S.render.resolution_x=S.render.resolution_y=px*int(os.environ.get('TF_SS','1')); S.cycles.samples=__import__('tfgpu').spp(spp); S.render.filepath=O+f; bpy.ops.render.render(write_still=True)
frames=[('w',i) for i in range(8)]+[('f',i) for i in range(8)]
if MODE=='preview':
    for k,(a,i) in enumerate((('w',1),('w',5),('f',2),('f',6))): pose(walk(i/8) if a=='w' else fall(i)); shot(f'p{WHO}_{k}.png',420,20)
    pose(walk(.125)); CAM.location=(6,9,6.5); CAM.rotation_euler=(D(60),0,D(146)); shot(f'p{WHO}_4.png',420,20)
else:
    for k,(a,i) in enumerate(frames): pose(walk(i/8) if a=='w' else fall(i)); shot(f'{MODE}{WHO}_{k:02d}.png',288 if MODE=='final' else 160,48 if MODE=='final' else 12)
print('DONE',WHO,MODE,[len(p[1]) for p in PARTS])
