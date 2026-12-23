"""Kettenkrad (Sd.Kfz. 2), modelled from the owner's footage. Every side-view outline is written in the pixel coordinates of video
frame 569 and turned into metres by ref(): the same camera solve as the measuring study (18 m away, 3.00 m overall length, 2.4 deg
of ground slope), so the running gear, fork and body lines sit where they sit on the real vehicle. Front is -Y, vehicle right is
-X, metres. s = metres behind the front edge of the front tyre.
Not visible in the footage, so taken from the garage photo or inferred: rear end, cockpit interior, belly, left side (mirrored).
No plate, no insignia, no lettering."""
import bpy, bmesh, math, os, random
from mathutils import Vector as V, Matrix
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'abbot.py')).read()
exec(_src[:_src.index('# ---------------- hull')])
random.seed(2)
LEN=3.0
def Y(s): return s-1.5
# ---------------- frame 569 pixels -> (s,z)
PLANE=dict(C=0,W=.49,T=.41,RN=.46,G=.30,B=.25,F=.09)
def _c(u,v,p):
    k=1+PLANE[p]/18; return 870+(u-870)/k, 785+(v-785)/k
_ga=_c(300,1541,'T'); _al=math.atan2(_c(560,1552,'T')[1]-_ga[1],_c(560,1552,'T')[0]-_ga[0]); _PX=356.3
def _rot(u,v): du,dv=u-_ga[0],v-_ga[1]; return du*math.cos(_al)+dv*math.sin(_al), du*math.sin(_al)-dv*math.cos(_al)
_XF=_rot(*_c(930,1437,'C'))[0]+115
def ref(u,v,p='C'): x,z=_rot(*_c(u,v,p)); return (_XF-x)/_PX, z/_PX
def refs(l,p='C'): return [ref(u,v,p) for u,v in l]
def P(x,s,z): return V((x,Y(s),z))
# ---------------- curve helpers
def cr(pts,n=6):
    """smooth curve through the points (Catmull-Rom)"""
    p=[V(q) for q in pts]; p=[p[0]*2-p[1]]+p+[p[-1]*2-p[-2]]; o=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3]
        for k in range(n):
            t=k/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[p[-2]]
def fil(pts,r=.03,n=5):
    """polyline with rounded corners"""
    p=[V(q) for q in pts]; o=[p[0]]
    for a,b,c in zip(p,p[1:],p[2:]):
        q=min(r,(a-b).length*.45,(c-b).length*.45); s=b+(a-b).normalized()*q; e=b+(c-b).normalized()*q
        o+=[s.lerp(b,t/n).lerp(b.lerp(e,t/n),t/n) for t in range(n+1)]
    return o+[p[-1]]
def lerpc(pts,n):
    """n points evenly spaced along a polyline"""
    p=[V(q) for q in pts]; L=[0]
    for a,b in zip(p,p[1:]): L.append(L[-1]+(b-a).length)
    o=[];k=0
    for i in range(n):
        d=L[-1]*i/(n-1)
        while k<len(p)-2 and L[k+1]<d: k+=1
        o.append(p[k].lerp(p[k+1],(d-L[k])/max(1e-9,L[k+1]-L[k])))
    return o
def grid(rows,mat='body',th=0,split=.6,close=False):
    """skin through rows of equal length; th = plate thickness"""
    n=len(rows[0]); vs=[q for r in rows for q in r]; fs=[]
    for i in range(len(rows)-1):
        for j in range(n if close else n-1): k=(j+1)%n; fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    o=mesh(vs,fs,mat,0,True)
    if th: m=o.modifiers.new('s','SOLIDIFY'); m.thickness=th; m.offset=0
    m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=split; return o
def plate(prof,x0,x1,mat='body',bev=.002): return prism([(Y(s),z) for s,z in prof],x0,x1,mat,bev)
def rod(a,b,r,mat='body',n=16): a,b=V(a),V(b); return cyl(a,b-a,r,(b-a).length,mat,n,ch=min(.002,r*.3))
def hexb(p,axis,r=.007,h=.006,mat='bolt'): return cyl(p,axis,r,h,mat,6,ch=.0012)
def mir(f):
    for s in(-1,1): f(s)
def fuse(objs,name):
    """freeze modifiers and join into one mesh, ready to be instanced"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); mats=[]
    for o in objs:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); m=o.data.materials[0]
        if m not in mats: mats.append(m)
        k=mats.index(m); me.polygons.foreach_set('material_index',[k]*len(me.polygons)); bm.from_mesh(me)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for o in objs:
        COL[CUR].remove(o); bpy.data.objects.remove(o)
    return me
def inst(me,M): o=bpy.data.objects.new(me.name,me); o.matrix_world=M; bpy.context.collection.objects.link(o); COL[CUR].append(o); return o
class part:
    """with part('x') as p: ...  -> p.me holds everything built inside"""
    def __init__(s,n): s.n=n
    def __enter__(s): s.k=len(COL[CUR]); return s
    def __exit__(s,*a):
        if not a[0]: s.me=fuse(COL[CUR][s.k:],s.n)

# ---------------- materials
def paint(name,base,camo=0,dirt=.35,dust=.5,wear=.5,rough=.62,grime=.8,dustcol='#7c7267',steel='#5b5147',lowdust=.6,grease=None):
    """old paint: soft sprayed patches, sun fade, chipped edges, dirt in the corners, dust low down and on top faces"""
    m,t,b=nodes(name); N=t.nodes.new; L=t.links.new; geo=N('ShaderNodeNewGeometry')
    def setv(s,v): L(v,s) if hasattr(v,'links') else setattr(s,'default_value',v)
    def noise(sc,d=4,r=.55,vec=None,dist=0):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; n.inputs['Distortion'].default_value=dist
        L(vec or geo.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
    def rng(v,a,z,lo=0,hi=1):
        r=N('ShaderNodeMapRange'); r.clamp=True; L(v,r.inputs[0])
        for i,q in zip((1,2,3,4),(a,z,lo,hi)): r.inputs[i].default_value=q
        return r.outputs[0]
    def mth(op,a,c=0):
        x=N('ShaderNodeMath'); x.operation=op; setv(x.inputs[0],a); setv(x.inputs[1],c); return x.outputs[0]
    def mix(f,a,c):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; setv(x.inputs[0],f); i=[s for s in x.inputs if s.type=='RGBA']; setv(i[0],a); setv(i[1],c); return next(o for o in x.outputs if o.type=='RGBA')
    def shift(o,sc=(1,1,1)):
        mp=N('ShaderNodeMapping'); mp.inputs['Location'].default_value=o; mp.inputs['Scale'].default_value=sc; L(geo.outputs['Position'],mp.inputs['Vector']); return mp.outputs[0]
    c=lin(base)
    if camo:
        g=rng(noise(2.7,2,.5,shift((3.1,.35,1.7),(1,1,.8)),.25),.438,.530); r=rng(noise(2.5,2,.5,shift((7.7,4.2,5.3),(1,1,.75)),.25),.458,.550)
        c=mix(mth('MULTIPLY',g,.88*camo),c,lin('#373f30')); c=mix(mth('MULTIPLY',r,.90*camo),c,lin('#3c2a25'))
    c=mix(rng(noise(3.3,6,.62),.38,.72,0,.20),c,lin(dustcol)); c=mix(rng(noise(9,5,.6),.52,.74,0,.28),c,lin('#40382c'))
    ps=N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],ps.inputs[0]); ns=N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'],ns.inputs[0]); z=ps.outputs[2]
    ao=N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.05; ao.samples=1; cre=mth('SUBTRACT',1,ao.outputs['AO'])
    c=mix(mth('MULTIPLY',rng(cre,.30,.90),grime),c,lin('#2a231b'))
    n2=noise(26,6,.68)
    dst=mth('MULTIPLY',mth('ADD',mth('MULTIPLY',rng(ns.outputs[2],.35,.95),dust),mth('MULTIPLY',rng(z,.62,.18),lowdust)),rng(noise(6,7,.66),.30,.66)); c=mix(rng(dst,0,1,0,.85),c,lin(dustcol))
    md=mth('MULTIPLY',rng(noise(7.5,8,.72),.50,.64),rng(z,.95,.12,.15,1)); c=mix(mth('MULTIPLY',md,dirt),c,mix(rng(noise(40,3,.6),.4,.6),lin('#4a3c2b'),lin('#6f5e46')))
    streak=rng(noise(1,4,.6,shift((0,0,0),(34,34,2.4))),.54,.74,0,.18); c=mix(mth('MULTIPLY',streak,rng(ns.outputs[2],.5,.2)),c,lin('#3c3327'))
    bv=N('ShaderNodeBevel'); bv.samples=1; bv.inputs['Radius'].default_value=.005
    d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(bv.outputs[0],d.inputs[0]); L(geo.outputs['Normal'],d.inputs[1])
    ed=mth('MULTIPLY',rng(mth('SUBTRACT',1,d.outputs['Value']),.015,.12),rng(noise(31,5,.7),.46,.60,0,wear)); c=mix(ed,c,lin(steel))
    chip=mth('MULTIPLY',rng(noise(64,4,.7),.645,.665),rng(noise(5,3),.44,.58,0,wear)); c=mix(chip,c,lin('#3e3026'))
    c=mix(rng(noise(150,3,.7),.40,.66,0,.20),c,lin('#3a3126')); c=mix(rng(noise(95,3,.7),.62,.70,0,.10*wear),c,lin('#a39477'))
    if grease:                                                                                           # oily hub: darkens towards an axle at world (y,z)
        vd=N('ShaderNodeVectorMath'); vd.operation='LENGTH'; cb=N('ShaderNodeCombineXYZ'); L(mth('SUBTRACT',ps.outputs[1],grease[0]),cb.inputs[1]); L(mth('SUBTRACT',z,grease[1]),cb.inputs[2]); L(cb.outputs[0],vd.inputs[0])
        c=mix(rng(mth('ADD',vd.outputs['Value'],mth('MULTIPLY',mth('SUBTRACT',noise(38,5,.7),.5),.09)),grease[2],grease[2]*1.55,.93,0),c,lin('#17130f'))
    L(c,b.inputs['Base Color']); ro=N('ShaderNodeMapRange'); L(n2,ro.inputs[0]); ro.inputs[1].default_value=.3; ro.inputs[2].default_value=.7; ro.inputs[3].default_value=rough-.10; ro.inputs[4].default_value=min(.96,rough+.18); L(ro.outputs[0],b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value=.38
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.22; bp.inputs['Distance'].default_value=.0016; L(n2,bp.inputs['Height'])
    if camo: b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.35; b2.inputs['Distance'].default_value=.006; L(noise(4.5,2,.4),b2.inputs['Height']); L(b2.outputs[0],bp.inputs['Normal'])
    L(bp.outputs[0],b.inputs['Normal']); MATS[name]=m; return m
def worn(name,col,col2,rough,metal=0,sc=18,bump=.3,lo=.42,hi=.62,spec=.4):
    """two-tone material without the paint layers: rubber, steel, leather"""
    m,t,b=nodes(name); N=t.nodes.new; L=t.links.new; g=N('ShaderNodeNewGeometry')
    def noise(s,d,r): n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L(g.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
    n=noise(sc,6,.65); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; L(n,r.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; i=[s for s in x.inputs if s.type=='RGBA']; i[0].default_value=lin(col); i[1].default_value=lin(col2); L(r.outputs[0],x.inputs[0])
    L(next(o for o in x.outputs if o.type=='RGBA'),b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec
    p=N('ShaderNodeBump'); p.inputs['Strength'].default_value=bump; p.inputs['Distance'].default_value=.002; L(noise(sc*4,4,.6),p.inputs['Height']); L(p.outputs[0],b.inputs['Normal']); MATS[name]=m
TAN='#564f45'
paint('body',TAN,camo=1,wear=.8,dirt=.42,dust=.36,lowdust=.45); paint('tan','#686052',dust=.35,wear=.55,lowdust=.45); paint('wheel','#6d6358',dirt=.70,dust=.2,wear=.7,lowdust=.5,rough=.7); paint('fdisc','#5f5548',grease=(Y(.323),.323,.052),dirt=.7,dust=.2,wear=.6,lowdust=.35,rough=.72); paint('tub','#5a5145',dirt=.5,camo=.5,dust=.3,wear=.3,grime=.6,dustcol='#7f6d52',rough=.75)
paint('fork','#595143',camo=.7,dust=.4,wear=.7); paint('lampc','#625847',dust=.2,wear=1,grime=.9); paint('grim','#625a4d',dust=.3,wear=.8)
worn('tyre','#17181a','#2b2925',.82,sc=14); worn('rub','#1c1c1c','#4a4237',.88,sc=20,lo=.48,hi=.74); worn('pad','#1b1b1b','#4b4236',.85,sc=26,lo=.46,hi=.72)
worn('tsteel','#35302a','#5a4f41',.68,.35,sc=22); worn('bright','#8b8378','#5a5047',.40,.85,sc=40); worn('bolt','#6a5d4d','#3d3229',.55,.5,sc=60); worn('hub','#1f1914','#40301f',.75,.3,sc=45); worn('spring','#2b2925','#514739',.5,.5,sc=30)
worn('seatl','#212124','#2b2b2f',.88,0,sc=70,bump=.35,spec=.02); worn('saddle','#2a1d13','#443020',.6,0,sc=22,bump=.3,spec=.25); worn('ringst','#a49c92','#3a322a',.38,.85,sc=34,lo=.44,hi=.62); worn('void','#0a0a09','#12110f',.95); worn('knob','#0d0d0d','#1a1a19',.55); worn('gun','#26241f','#4a4236',.55,.5,sc=30); worn('gauge','#101110','#181917',.25); worn('red','#3a100d','#2b0d0b',.6); worn('needle','#c9c4b4','#a9a494',.5)

def hubmat(name):
    """sprocket face: oily bolt plate, grime spreading from it, dusty paint, then falling into shadow and dirt between the spokes"""
    m,t,b=nodes(name); N=t.nodes.new; L=t.links.new; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); cb=N('ShaderNodeCombineXYZ'); L(sp.outputs[1],cb.inputs[1]); L(sp.outputs[2],cb.inputs[2])
    ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(cb.outputs[0],ln.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=30; n.inputs['Detail'].default_value=6; n.inputs['Roughness'].default_value=.7; L(tc.outputs['Object'],n.inputs['Vector'])
    k=N('ShaderNodeMath'); k.operation='MULTIPLY_ADD'; L(n.outputs[0],k.inputs[0]); k.inputs[1].default_value=.055; L(ln.outputs['Value'],k.inputs[2]); d=N('ShaderNodeMath'); d.operation='MULTIPLY'; L(k.outputs[0],d.inputs[0]); d.inputs[1].default_value=5
    r=N('ShaderNodeValToRGB'); L(d.outputs[0],r.inputs[0]); e=r.color_ramp.elements; e[0].position=.36; e[0].color=lin('#15110d'); e[1].position=.86; e[1].color=lin('#241f19')
    for q,c in((.46,'#4a4034'),(.56,'#6f6456'),(.68,'#685d50'),(.77,'#453c32')): x=e.new(q); x.color=lin(c)
    L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75; b.inputs['Specular IOR Level'].default_value=.35; p=N('ShaderNodeBump'); p.inputs['Strength'].default_value=.3; p.inputs['Distance'].default_value=.002; L(n.outputs[0],p.inputs['Height']); L(p.outputs[0],b.inputs['Normal']); MATS[name]=m
worn('slat','#2c2a26','#4b463d',.6,.3,sc=40); worn('board','#1d1d1c','#2b2a27',.8,0,sc=24,spec=.25); hubmat('sphub'); paint('fdisc2','#6a5f51',dirt=.7,dust=.2,wear=.6,lowdust=.35,rough=.72); worn('oil','#14110e','#2e241c',.45,.2,sc=50,spec=.5)

# ---------------- track: 40 links a side on a real path round the sprocket, the wheels and the idler
SP=ref(746,1430,'T'); ID=ref(131,1421,'T'); RW=[ref(263,1433,'T'),ref(362,1437,'T'),ref(463.5,1443.5,'T'),ref(565,1446,'T')]
WZ=.2915; RW=[(s,WZ) for s,z in RW]; FW=(.323,.323); TX=.41; RR=.2225; PIN=.050; NL=40; RS=.213; RI=.226
def belt():
    pts=[]
    for (s,z),r in((SP,RS),(ID,RI),(RW[0],WZ-PIN),(RW[3],WZ-PIN)): pts+=[(s+r*math.cos(a),z+r*math.sin(a)) for a in [math.tau*i/720 for i in range(720)]]
    pts=sorted(set(pts)); cross=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); H=[]
    for seq in(pts,pts[::-1]):
        h=[]
        for p in seq:
            while len(h)>1 and cross(h[-2],h[-1],p)<=0: h.pop()
            h.append(p)
        H+=h[:-1]
    i=min(range(len(H)),key=lambda i:H[i][0]); return H[i:]+H[:i]                                    # from the nose, along the bottom, back over the top
def slack(H,sag):
    a=max((p for p in H if p[1]>.45 and p[0]>2),key=lambda p:p[1]); b=max((p for p in H if p[1]>.45 and p[0]<1.2),key=lambda p:p[1]); ia,ib=H.index(a),H.index(b)
    n=80; top=[]
    for i in range(1,n): t=i/n; top.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t-sag*4*t*(1-t)-.0035*math.sin(t*math.pi*4)**2))
    return H[:ia+1]+top+H[ib:] if ia<ib else H
def links(H,n,phase=0):
    p=[V(q) for q in H]+[V(H[0])]; L=[0]
    for a,b in zip(p,p[1:]): L.append(L[-1]+(b-a).length)
    o=[];k=0
    for i in range(n):
        d=(L[-1]*(i+phase)/n)%L[-1]; k=next(j for j in range(len(p)-1) if L[j+1]>=d); o.append(p[k].lerp(p[k+1],(d-L[k])/max(1e-9,L[k+1]-L[k])))
    return o,L[-1]
SAG=.012; H=slack(belt(),SAG); pins,TL=links(H,NL,.35)
print(f'track loop {TL:.3f} m, pitch {TL/NL*1000:.1f} mm')
with part('link') as LK:
    q=TL/NL                                                                                         # local: x across, y along the track, z outward (ground side)
    for e in(-1,1):
        box((e*.0735,q/2,-.011),(.017,q-.012,.013),'tsteel',.002); box((e*.030,q/2,-.012),(.022,q-.026,.009),'tsteel',.002)       # skeleton bars the wheels run on
        cyl((e*.0835-(.012 if e>0 else 0),0,0),(1,0,0),.0165,.012,'tsteel',20,ch=.002); hexb((e*.0835,0,0),(e,0,0),.0085,.006,'bolt')  # pin eye and lock bolt
        box((e*.0735,.016,-.004),(.017,.030,.020),'tsteel',.004)
    cyl((-.078,0,0),(1,0,0),.0135,.156,'tsteel',18); box((0,q-.026,-.010),(.140,.018,.014),'tsteel',.003); box((0,.020,-.008),(.140,.020,.018),'tsteel',.003)
    box((0,0,.0175),(.150,.064,.007),'tsteel',.002)                                                  # pad seat, rubber pad with chamfered shoulders
    loft([(-.071,-.0265,.0205),(.071,-.0265,.0205),(.071,.0265,.0205),(-.071,.0265,.0205)],[(-.067,-.0245,.049),(.067,-.0245,.049),(.067,.0245,.049),(-.067,.0245,.049)],'pad',.006)
    for e in(-1,1): box((e*.055,0,.012),(.014,.050,.010),'tsteel',.002)
    loft([(-.011,-.027,-.012),(.011,-.027,-.012),(.011,.030,-.012),(-.011,.030,-.012)],[(-.006,-.009,-.054),(.006,-.009,-.054),(.006,.012,-.054),(-.006,.012,-.054)],'tsteel',.004)     # guide tooth
def track(side,pins):
    for a,b in zip(pins,pins[1:]+pins[:1]):
        u=(b-a).normalized(); t=V((0,u.x,u.y)); n=V((0,u.y,-u.x))                                     # the loop runs nose -> bottom -> rear -> top, so the outside is on this side
        c=V((side*TX,Y(a.x),a.y)); x=t.cross(n); inst(LK.me,Matrix((( x.x,t.x,n.x,c.x),(x.y,t.y,n.y,c.y),(x.z,t.z,n.z,c.z),(0,0,0,1))))
mir(lambda s:track(s,pins))
# ---------------- wheels (axis +X = outward)
def ring(prof,mat,n=72): return lathe((0,0,0),(1,0,0),prof+prof[:1],mat,n,cap=False)
RIB=6
with part('disc') as DISC:
    ring([(-.015,.200),(-.016,.217),(-.011,.2225),(.011,.2225),(.016,.217),(.015,.200)],'rub')
    ring([(-.013,.194),(-.013,.2015),(.0135,.2015),(.0155,.199),(.0145,.194)],'wheel')
    rows=[]
    for i in range(23):
        r=.030+(.196-.030)*i/22; row=[]
        for j in range(144):
            a=math.tau*j/144; d=((a/math.tau*RIB+.5)%1-.5)*math.tau/RIB*r; w=.021-.010*r/.196
            h=.017*(1-r/.196)**1.2-.004+.0125*math.exp(-(d/w)**4)*min(1,(.193-r)/.03)*min(1,.35+r/.09); row.append((h+(.008 if i==22 else 0),r*math.cos(a),r*math.sin(a)))
        rows.append(row)
    web=grid(rows,'wheel',.004,.9,True); web.data.flip_normals()
    cut=[]
    for i in range(RIB): a=math.tau*(i+.5)/RIB; c=cyl((-.05,.146*math.cos(a),.146*math.sin(a)),(1,0,0),.0325,.1,'void',36); c.modifiers.clear(); cut.append(c); m=web.modifiers.new('c','BOOLEAN'); m.object=c; m.solver='EXACT'
    web.modifiers.move(web.modifiers.find('e'),len(web.modifiers)-1)
    for i in range(RIB):
        a=math.tau*(i+.5)/RIB; h=.017*(1-.146/.196)**1.2-.004; lathe((h-.002,.146*math.cos(a),.146*math.sin(a)),(1,0,0),[(-.004,.0325),(.0035,.0325),(.0045,.034),(.0025,.0365),(-.001,.0365)],'wheel',30,cap=False)
    cyl((-.010,0,0),(1,0,0),.047,.025,'wheel',32); cyl((.012,0,0),(1,0,0),.036,.009,'hub',32); cyl((.019,0,0),(1,0,0),.021,.005,'hub',24); cyl((.023,0,0),(1,0,0),.010,.003,'bolt',6)
    for i in range(9): a=math.tau*i/9; box((.020,.036*math.cos(a),.036*math.sin(a)),(.008,.011,.008),'hub',.001,(a,0,0))
    bpy.context.view_layer.update(); web_=web
    # freeze the web before the cutters go
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(web.evaluated_get(dg)); web.modifiers.clear(); web.data=me; web.data.materials.clear(); web.data.materials.append(MATS['wheel'])
    for c in cut: COL[CUR].remove(c); bpy.data.objects.remove(c)
def spoked(name,R,rim,hubr,mat='wheel'):
    with part(name) as W:
        ring([(-.014,rim),(-.015,R-.005),(-.010,R),(.010,R),(.015,R-.005),(.014,rim)],'rub'); ring([(-.013,rim-.012),(-.013,rim),(.0145,rim),(.0155,rim-.002),(.0145,rim-.012)],mat)
        for i in range(6):
            a=math.tau*i/6; M=Matrix.Rotation(a,4,'X'); r0,r1=hubr*.75,rim-.004; rows=[]
            for k in range(19):
                r=r0+(r1-r0)*k/18; w=.0112+.0035*(1-k/18)+.012*math.exp(-(r-r0)/.013)+.013*math.exp(-(r1-r)/.008); h=.0085+.004*math.exp(-(r-r0)/.02); rows.append([(.0045-.003*k/18+h*math.copysign(abs(math.sin(q))**.75,math.sin(q)),w*math.copysign(abs(math.cos(q))**.75,math.cos(q)),r) for q in[math.tau*j/20 for j in range(20)]])
            o=grid(rows,mat,0,1.2,True); o.matrix_world=M
        cyl((-.016,0,0),(1,0,0),hubr,.036,mat,32); cyl((.018,0,0),(1,0,0),hubr-.006,.006,'hub',32); cyl((.022,0,0),(1,0,0),.017,.008,'hub',20); cyl((.029,0,0),(1,0,0),.009,.004,'bolt',6)
        for i in range(6): a=math.tau*(i+.5)/6; hexb((.023,.024*math.cos(a),.024*math.sin(a)),(1,0,0),.0038,.003)
    return W
SPK=spoked('spoked',RR,.2015,.040); IDL=spoked('idler',.196,.177,.038)
with part('sprocket') as SPR:
    ring([(-.013,.176),(-.013,.196),(-.009,.199),(.009,.199),(.013,.196),(.013,.176)],'rub',72)
    ring([(-.014,.168),(-.014,.1765),(.0155,.1765),(.0165,.1735),(.016,.168)],'ringst',72); ring([(-.014,.158),(-.014,.169),(.0125,.169),(.0125,.1655),(.000,.158)],'gun',72)
    lathe((0,0,0),(1,0,0),[(-.030,.162),(-.028,.140),(-.022,.126),(-.012,.110),(-.001,.092),(.007,.074),(.011,.058),(.012,.040)],'sphub',84)       # one dished cone, running back into the dark
    for i in range(14):                                                                                 # thin ribs that grow out of the cone
        a=math.tau*i/14; o=loft([(-.030,-.0026,.080),(.0035,-.0016,.080),(.0035,.0016,.080),(-.030,.0026,.080)],[(-.030,-.0032,.168),(.0085,-.002,.168),(.0085,.002,.168),(-.030,.0032,.168)],'fdisc2',.0008); o.matrix_world=Matrix.Rotation(a,4,'X')
    for i in range(28): a=math.tau*i/28; cyl((.012,.1625*math.cos(a),.1625*math.sin(a)),(1,0,0),.0028,.003,'bolt',8)
    cyl((.009,0,0),(1,0,0),.050,.008,'oil',40); cyl((.016,0,0),(1,0,0),.025,.013,'oil',28); cyl((.028,0,0),(1,0,0),.013,.006,'gun',6)
    for i in range(6): a=math.tau*i/6; hexb((.016,.0375*math.cos(a),.0375*math.sin(a)),(1,0,0),.0068,.007)
def wheel(me,side,x,sz,rot=0,flip=False):
    out=side*(-1 if flip else 1); inst(me,Matrix.Translation((side*x,Y(sz[0]),sz[1]))@Matrix.Rotation(rot,4,'X')@(Matrix.Identity(4) if out>0 else Matrix.Rotation(math.pi,4,'Z')))
_a=math.atan2(pins[0].y-SP[1],pins[0].x-SP[0]) if (pins[0]-V(SP)).length<RS+.002 else 0
def gear(s):
    for i,c in enumerate(RW):
        r=[.42,.18,.62,.05][i]
        if i%2==0: wheel(DISC.me,s,.474,c,r); wheel(DISC.me,s,.346,c,-r,True)
        else: wheel(SPK.me,s,.437,c,r); wheel(SPK.me,s,.383,c,-r,True)
        rod((s*.29,Y(c[0]),c[1]),(s*.480,Y(c[0]),c[1]),.021,'hub'); plate([(c[0]-.045,c[1]+.035),(c[0]-.13,.42),(c[0]-.06,.44),(c[0]+.045,c[1]+.030),(c[0]+.035,c[1]-.040),(c[0]-.030,c[1]-.040)],s*.295,s*.318,'tub',.005)   # swing arm
    wheel(IDL.me,s,.440,ID,.02); wheel(IDL.me,s,.380,ID,-.02,True); rod((s*.26,Y(ID[0]),ID[1]),(s*.46,Y(ID[0]),ID[1]),.022,'hub')
    wheel(SPR.me,s,.452,SP,.10); wheel(SPR.me,s,.366,SP,.2,True); rod((s*.28,Y(SP[0]),SP[1]),(s*.44,Y(SP[0]),SP[1]),.045,'gun',28)
    on=[p for p in pins if abs((p-V(SP)).length-RS)<.0015]; a0=math.atan2(on[0].y-SP[1],on[0].x-SP[0])
    for i in range(11): a=a0+math.tau*(i+.5)/11; c=V((s*.384,Y(SP[0]+RS*math.cos(a)),SP[1]+RS*math.sin(a))); rod(c,c+V((s*.062,0,0)),.0185,'wheel',20); rod(c-V((s*.010,0,0)),c+V((s*.070,0,0)),.008,'bolt',10)
    for i in range(11):                                                                                  # roller carrier arms on the sprocket rims
        a=a0+math.tau*(i+.5)/11
        for x in(.372,.448): o=box((0,0,0),(.007,.030,.05),'tub',.003); o.matrix_world=Matrix.Translation((s*x,Y(SP[0]),SP[1]))@Matrix.Rotation(a-math.pi/2,4,'X')@Matrix.Translation((0,0,.198))
mir(gear)

# ---------------- lower tub, walls round the open cockpit
WT=.300
plate([(.668,.60),(.672,.50),(.72,.37),(.84,.255),(1.02,.228),(2.42,.228),(2.62,.29),(2.78,.42),(2.90,.53),(2.90,.57),(2.70,.62),(.68,.62)] and [(.90,.56),(.86,.45),(.86,.30),(.87,.258),(1.02,.228),(2.42,.228),(2.62,.29),(2.78,.42),(2.88,.50),(2.88,.54),(1.60,.42),(.90,.42)],-WT,WT,'tub',.012)
rows=[]
for z,s0,w in((.262,.86,.27),(.30,.775,.285),(.38,.712,.292),(.48,.680,.294),(.60,.667,.293),(.70,.667,.288),(.76,.674,.280),(.795,.688,.262),(.805,.715,.235)):      # gear housing behind the fork, rounded in plan like the nose of a boat
    rows.append([P(w*math.copysign(abs(math.sin(a))**.8,math.sin(a)),s0+.23*(1-math.cos(a)**.8 if abs(a)<1.57 else 1),z) for a in[-1.5707+3.1414*j/40 for j in range(41)]])
grid(rows,'tub',0,.9)
plate([(1.602,.40),(1.602,.84),(2.12,.84),(2.62,.70),(2.88,.545),(2.88,.44)],-WT,WT,'tub',.006)            # engine bay and rear floor
def walls(s):
    plate([(.70,.40),(.70,.80),(1.60,.80),(1.60,.40)],s*WT,s*(WT-.012),'tub',.002)
    for x0 in(.95,1.19,1.75,2.22): plate([(x0,.62),(x0+.10,.62),(x0+.10,.665),(x0,.665)],s*WT,s*(WT+.004),'tub',.001)
    for i in range(12): hexb((s*WT,Y(.86+.16*i),.655),(s,0,0),.0055,.004)
    tube([P(s*(WT+.004),.92,.475),P(s*(WT+.004),2.5,.475)],.004,'tub')
mir(walls)
# ---------------- outer skin: one plate a side, curved in at the nose, with the wheel arch cut in its lower edge
LOWW=refs([(858,1295),(800,1294),(740,1300),(700,1300),(600,1298),(480,1294),(367,1290),(343,1291),(300,1296),(250,1299),(180,1299),(118,1297),(100,1300),(80,1308),(60,1321),(40,1341),(29,1355),(20,1367),(0,1356),(-44,1334)],'W')
def plan(s):
    """half width of the body at the belt; the nose curves in like a bow"""
    if s>=1.02: return .474
    t=(1.02-s)/(1.02-.694); return .474-.20*(1-math.sqrt(max(0,1-t**2.6)))
def wx(s,z): f=min(1,max(0,(s-.80)/.35)); return plan(s)+.020*f*min(1,max(0,(.86-z)/.17))
BELTR=ref(20,1218,'W')[0]
def lowz(s):
    for a,b in zip(LOWW,LOWW[1:]):
        if a[0]<=s<=b[0]: return a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0]+1e-9)
    return LOWW[0][1] if s<1 else LOWW[-1][1]
SN=.694
nose=[(.150,.712),(.200,.700),(.250,SN)]                                                                  # front return beside the steering column
flat=lambda x,s,z0,z1,n=7:[P(x,s,z0+(z1-z0)*i/(n-1)) for i in range(n)]
def skin(sd):
    cols=[flat(sd*x,s,.862,.735) for x,s in nose]
    ss=[SN+.0008+(1.02-SN)*(i/14)**2 for i in range(1,15)]+[1.02+(2.60-1.02)*i/24 for i in range(1,25)]
    cols+=[[P(sd*wx(s,z),s,z) for z in [.862+(lowz(s)-.862)*i/6 for i in range(7)]] for s in ss]
    tail=[(b,V((2.60+(BELTR-2.60)*i/9,.862))) for i,b in enumerate(lerpc([(2.60,lowz(2.60))]+[p for p in LOWW if p[0]>2.60],10))]
    for b,t in tail[1:]: cols.append([P(sd*wx(q.x,q.y),q.x,q.y) for q in [t.lerp(V((b.x,b.y)),i/6) for i in range(7)]])
    grid(cols,'body',.005)
    edge=[c[-1] for c in cols[3:]]; tube([q for q in edge if q.y>=Y(.94)],.0058,'body'); tube([q for q in edge if q.y<=Y(.96)],.0030,'body')                                               # rolled lower edge
    # flange with bolts on the front return
    tube([P(sd*.268,SN-.002,.86),P(sd*.268,SN-.002,.74)],.005,'body')
    for z in(.77,.81,.85): hexb(P(sd*.235,SN-.0005,z),(0,-1,0),.005,.004)
    # belt strip
    belt_=[P(sd*(wx(s,.862)+.004),s,.861) for s in [1.49+(BELTR-1.49)*i/20 for i in range(21)]]; tube(belt_,.0062,'body')
    for s in(1.545,1.92,2.055,2.62): hexb(P(sd*(wx(s,.835)+.001),s,.838),(sd,0,0),.0055,.005,'bright' if s!=2.62 else 'bolt')
    s,z=ref(83.5,1262,'W'); x=sd*wx(s,z); cyl((x,Y(s),z),(sd,0,0),.013,.009,'body',24); cyl((x,Y(s),z),(sd,0,0),.0065,.012,'void',6)
    # arch lining: the underside of the body over the track
    under=[p for p in LOWW if .93<p[0]<2.83]; under=lerpc(under,30); grid([[P(sd*(WT-.01),q.x,q.y+.012),P(sd*.42,q.x,q.y+.012),P(sd*(wx(q.x,q.y)-.002),q.x,q.y+.004)] for q in under],'tub',.003)
mir(skin)
# ---------------- front track guards: each leaves the lower edge of the body side flush and rolls down over the sprocket as a rounded tongue
LZ=lowz(.96); UP=lerpc(cr([(.960,LZ),(.88,.7145),(.80,.7215),(.735,.7310),(.692,.727),(.650,.706),(.605,.668),(.567,.622),(.549,.582)],6),34)
LO=lerpc(cr([(.960,LZ-.0004),(.88,.7100),(.82,.7030),(.76,.688),(.71,.668),(.66,.639),(.612,.605),(.576,.581),(.553,.574)],6),34)
def brow(sd):
    rows=[]; m=9; pw=2.5; x0=wx(.96,LZ)
    for i,(u,l) in enumerate(zip(UP,LO)):
        t=i/33; e=min(1,t/.45); e=e*e*(3-2*e); xo=x0+(.483-x0)*e; xi=.315-.005*e; c=(xo+xi)/2; hw=(xo-xi)/2; k=max(0,(t-.50)/.50); nar=(1-.30*k)*math.sqrt(max(.12,1-max(0,(t-.70)/.30)**2.6)); c-=.004*k; hw*=nar; row=[]
        for j in range(-m,m+1):
            a=j/m*math.pi/2; v=math.copysign(abs(math.sin(a))**(2/pw),a); h=max(0,math.cos(a))**(2/pw); q=l.lerp(u,h if j>=0 else .55+.45*h); row.append(P(sd*(c+hw*v),q.x,q.y))
        rows.append(row)
    cen=sum(rows[-1],V((0,0,0)))/len(rows[-1]); edge=[r[-1] for r in rows]+rows[-1][::-1][1:]
    rows.append([cen+(q-cen)*.45+V((0,-.002,-.001)) for q in rows[-1]]); rows.append([cen+(q-cen)*.02+V((0,-.0025,-.001)) for q in rows[-2]])
    grid(rows,'body',.004,1.3); tube(edge,.0052,'body')
    hexb(rows[26][8]+V((0,-.001,.001)),(sd*.1,-.6,.7),.005,.004)
    tube([P(sd*.29,.70,.60),P(sd*.36,.62,.615),P(sd*.40,.60,.62)],.007,'tub')
mir(brow)
for z in(.325,.700):                                                                                    # welded joint and bolted flange round the nose casting
    w,s0=(.2875,.752) if z<.5 else (.288,.667); NZ=[P((w+.002)*math.copysign(abs(math.sin(a))**.8,math.sin(a)),s0-.002+.23*(1-math.cos(a)**.8),z) for a in[-1.45+2.9*j/40 for j in range(41)]]; tube(NZ,.0035 if z<.5 else .0055,'tub')
    if z>.5: [hexb(NZ[j]+V((0,0,-.022)),(NZ[j].x*3,-1+abs(NZ[j].x)*2.5,0),.0055,.005) for j in range(4,38,3)]
# ---------------- tank tops: domed deck either side of the driver, with a rolled rim, tapering to the nose
CI=.190; DR,DF=1.512,SN
def deck(sd):
    out=[(x,s) for x,s in[(.150,.712),(.200,.700),(.250,SN)]]+[(plan(s),s) for s in [SN+.0008+(1.02-SN)*(i/12)**2 for i in range(1,13)]]+[(.474,1.02+(DR-1.02)*i/14) for i in range(1,15)]
    inn=lerpc([(.120,.775),(.150,.79),(CI,.83),(CI,.92),(CI,1.2),(CI,DR)],len(out)); inn=[(inn[i].x,inn[i].y if i<18 else max(inn[i].y,out[i][1]-.02)) for i in range(len(out))]; out+=[(.452,1.526),(.452,1.62)]; inn+=[(CI,1.526),(CI,1.62)]; rows=[]
    for i,((xo,so),(xi,si)) in enumerate(zip(out,inn)):
        a=V(out[max(0,i-1)]); b=V(out[min(len(out)-1,i+1)]); a,b=((V((.4,1)),V((.4,2))) if i>=len(out)-3 else (a,b)); t=(b-a).normalized(); nrm=V((t.y,-t.x)); o,k=V((xo,so)),V((xi,si)); d=(k-o); L=d.length; d/=L
        h=min(1,max(0,(DR+.002-so)/.075)); h=math.sqrt(h*(2-h)); hz=lambda z:.872+(z-.872)*h; zz=.880+.007*(so>.72)
        r=[(o+nrm*.004,.863),(o+nrm*.012,.866),(o+nrm*.014,.874),(o+nrm*.010,.8815),(o+d*.004,.8845),(o+d*.026,hz(.891)),(o+d*min(.06,L*.35),hz(.899)),(o+d*min(.11,L*.6),hz(.9035)),(k-d*.012,hz(.905)),(k-d*.002,hz(.902)),(k,hz(.894)),(k,.83),(k,.72),(k,.58)]
        rows.append([P(sd*q.x,q.y,z) for q,z in r])
    grid(rows,'body',0,.95)
    # filler cap: stepped, knurled edge, hinge and clamp
    c=P(sd*.330,1.112,.900); lathe(c,(0,0,1),[(0,.064),(.006,.063),(.007,.054),(.013,.053),(.014,.058),(.024,.0585),(.028,.054),(.031,.030),(.0315,.001)],'body',44)
    for i in range(36): a=math.tau*i/36; box(c+V((.0588*math.cos(a),.0588*math.sin(a),.019)),(.003,.004,.009),'body',0,(0,0,a))
    box(c+V((0,.062,.012)),(.030,.018,.016),'body',.003); rod(c+V((-.020,.070,.016)),c+V((.020,.070,.016)),.004,'bolt')
    for i in range(7): s=.86+.10*i; hexb(P(sd*(plan(s)-.012),s,.886),(0,0,1),.0042,.003)
    for s in(.95,1.30): box(P(sd*(CI+.012),s,.905),(.016,.05,.004),'body',.001)                            # hinges on the inner edge
mir(deck)
box(P(0,.735,.86),(.30,.090,.06),'body',.012); cyl(P(0,.745,.88),(0,-.12,1),.085,.034,'body',36)          # scuttle between the tanks
# ---------------- cockpit: tunnel, seat, controls, dials
plate([(.84,.40),(.84,.80),(.93,.70),(1.18,.60),(1.24,.44)],-.075,.075,'tan',.012); cyl(P(0,.98,.655),(0,.1,1),.045,.06,'gun',28)
rod(P(0,.985,.70),P(0,.998,.925),.0065,'bright'); lathe(P(0,.997,.915),(0,.05,1),[(0,.008),(.010,.011),(.018,.022),(.024,.026),(.030,.022),(.033,.008)],'knob',28)
box(P(0,.858,.828),(.35,.012,.105),'tan',.003,(-.6,0,0))
for x,r in((-.10,.030),(0,.045),(.10,.030)): q=P(x,.866,.836); cyl(q,(0,.82,.57),r,.012,'gun',36); cyl(q+V((0,.82,.57))*.0125,(0,.82,.57),r-.005,.001,'gauge',36); o=box(q+V((0,.82,.57))*.0145,(.0025,.001,r*1.1),'needle',0,(-.6,0,0)); o.rotation_euler=(-.6,.5,0)
for x in(-.145,-.055,.055,.145): hexb(P(x,.876,.868),(0,.8,.57),.005,.005)
def cock(sd):
    rod(P(sd*.11,.95,.44),P(sd*.17,.95,.44),.008,'bolt'); box(P(sd*.145,.93,.49),(.055,.012,.075),'knob',.004,(-.5,0,0)); rod(P(sd*.145,.945,.44),P(sd*.145,.94,.50),.006,'gun')
    plate([(1.20,.42),(1.55,.42),(1.55,.44),(1.20,.44)],sd*.08,sd*.285,'tub',.002)
    for i in range(3): tube(fil([P(sd*(.272-.006*i),.72,.76-.03*i),P(sd*(.272-.006*i),1.0,.74-.03*i),P(sd*(.272-.006*i),1.5,.70-.03*i)],.05),.0045,'gun')
mir(cock)
rod(P(.10,1.10,.50),P(.125,1.05,.80),.007,'bright'); lathe(P(.125,1.05,.80),(0,-.15,1),[(0,.009),(.05,.013),(.10,.013),(.11,.008)],'knob',20)
def saddle():
    """sprung pan saddle: narrow horn in front, wide seat, rear lip turned up to just above the deck line"""
    rows=[]
    for i in range(25):
        t=i/24; w=.052+.103*math.sin(min(1,t*1.25)*math.pi/2)**1.7; s=1.185+.315*t; z=.728+.016*(1-t)**2+.150*max(0,(t-.58)/.42)**1.9; s-=.018*max(0,(t-.8)/.2)**2
        rows.append([P(w*math.sin(a),s,z-(.062*(1-t)+.030*t)*abs(math.sin(a))**4+.010*math.cos(2*a)*(abs(a)<1.2)*(1-.5*t)) for a in[-1.57+3.14*j/22 for j in range(23)]])
    c0=rows[0][11]+V((0,-.012,-.030)); rows=[[c0+(q-c0)*.05 for q in rows[0]],[c0+(q-c0)*.7+V((0,-.004,0)) for q in rows[0]]]+rows
    grid(rows,'saddle',.022,1.4); tube([r[0] for r in rows[2:]]+rows[-1]+[r[-1] for r in rows[:1:-1]],.0105,'saddle')
    for r in(8,16): tube([q+V((0,0,.0105)) for q in rows[r][2:-2]],.0016,'seatl')
    box(P(0,1.36,.675),(.17,.20,.012),'gun',.003)
saddle()
for x in(-.07,.07): tube([P(x+.022*math.cos(a),1.40+.022*math.sin(a),.44+.235*i/60) for i,a in enumerate([math.tau*i/12 for i in range(61)])],.0035,'spring')
# ---------------- engine cover: two box sides with rolled edges, a lid, and the sloping louvred grille behind the driver
COV=refs([(299,1230),(311,1186),(321,1152)],'W')+refs([(326,1146),(420,1144),(436,1149),(447,1162),(458,1183),(470,1204),(482,1217),(494,1225),(505,1231)],'W')
_c1=[V(p) for p in COV[:3]]; _c2=cr(COV[3:],5); PROF=_c1+_c2
def offs(p,d):
    o=[]
    for i,q in enumerate(p):
        t=(p[min(len(p)-1,i+1)]-p[max(0,i-1)]).normalized(); o.append(q+V((t.y,-t.x))*(-d) if False else q+V((t.y,-t.x))*d)
    return o
def inside(p,d):
    a=offs(p,d); b=offs(p,-d); m=V((1.85,.95)); i=len(p)//2-3; return a if (a[i]-m).length<(p[i]-m).length else b
def cover(sd):
    X=lambda z:.4665-.05*(z-.865); R=.026; XI=.190; rows=[]
    for k in range(7):
        a=k/6*math.pi/2; q=inside(PROF,R*(1-math.sin(a))); rows.append([P(sd*(X(p.y)-R*(1-math.cos(a))),p.x,max(.858,p.y)) for p in q])
    for x,d in((.30,-.002),(XI+.008,-.002),(XI,.004),(XI-.001,.05)): rows.append([P(sd*x,p.x,max(.80,p.y)) for p in inside(PROF,d)])
    grid(rows,'body',0,.8)
    q=[p for p in rows[0]]; o=mesh(q,[tuple(range(len(q)))],'body')                                       # flat side
    tube([p+V((sd*.001,0,0)) for p in rows[0][2:-1]],.0018,'body')                                       # swage line under the rolled edge
    tube([P(sd*(X(.866)+.001),1.53,.866),P(sd*(X(.866)+.001),2.10,.866)],.004,'void')                       # joint above the belt
    # screws and the slot seen on the real one
    for i in range(6): p=inside(PROF,0)[len(_c1)+16+4*i] if len(_c1)+16+4*i<len(PROF) else PROF[-1]; hexb(P(sd*(XI+.018),p.x,p.y+.001),(0,-.7,.7),.0055,.004,'bolt')
    s,z=ref(327,1166,'W'); box(P(sd*(X(z)+.0005),s,z),(.002,.017,.007),'void',0,(.5,0,0))
    # upright with a forked clamp each side of the grille
    s0,z0=ref(449,1187,'B'); s1,z1=ref(449,1143,'B'); box(P(sd*.212,s0-.004,(z0+z1)/2),(.030,.034,z1-z0),'body',.002); box(P(sd*.212,s1-.025,z1+.002),(.030,.090,.005),'body',.001)
    tube(cr([P(sd*.212,s1+.005,z1+.003),P(sd*.212,s1+.012,z1+.020),P(sd*.212,s1+.002,z1+.032),P(sd*.212,s1-.008,z1+.018),P(sd*.212,s1-.045,z1+.008)],4),.005,'gun'); rod(P(sd*.212,s1-.052,z1),P(sd*.212,s1-.052,z1+.028),.005,'bright')
mir(cover)
top=[p for p in inside(PROF,0)]; TOPZ=ref(410,1134,'C')[1]
plate([(2.055,TOPZ-.03),(2.050,TOPZ-.004),(2.03,TOPZ),(1.775,TOPZ),(1.745,TOPZ-.010),(1.735,TOPZ-.03)],-.178,.178,'body',.004)   # lid
for x in(-.16,.16): 
    for s in(1.80,2.0): box(P(x*1.12,s,TOPZ-.004),(.034,.045,.006),'body',.002); rod(P(x*1.14,s-.022,TOPZ),P(x*1.14,s+.022,TOPZ),.0045,'bolt')
tube(fil([P(-.05,1.90,TOPZ),P(-.05,1.90,TOPZ+.022),P(.05,1.90,TOPZ+.022),P(.05,1.90,TOPZ)],.012),.005,'body')
for i in range(8): box(P(0,1.815+.0,TOPZ+.001) if 0 else P(-.105+.030*i,1.99,TOPZ+.0005),(.012,.050,.002),'void',.0005)
slope=lerpc(cr([(1.742,1.099),(1.722,1.094),(1.690,1.066),(1.645,.998),(1.600,.936),(1.567,.908),(1.535,.893)],8),45)
def srow(i,d):
    p=slope[i]; t=(slope[min(44,i+1)]-slope[max(0,i-1)]).normalized(); n=V((t.y,-t.x)); n=n if n.y>0 else -n; return p+n*d
def strip(x0,x1,d0=0,d1=.0045,mat='grim',a=0,b=44):                                                     # flat pressed frame strip, square edged
    grid([[P(x0,*srow(i,-.012)),P(x0,*srow(i,d0)),P(x0+.0015,*srow(i,d1)),P(x1-.0015,*srow(i,d1)),P(x1,*srow(i,d0)),P(x1,*srow(i,-.012))] for i in range(a,b+1)],mat,0,.5)
strip(-.194,-.142); strip(.142,.194); strip(-.058,-.038); strip(.038,.058); strip(-.15,.15,a=0,b=3); strip(-.15,.15,a=41,b=44)
grid([[P(x,*srow(i,-.034)) for x in(-.19,0,.19)] for i in range(45)],'void')
SL=lerpc([srow(i,-.013) for i in range(2,43)],60); vs=[]; fs=[]
for i in range(1,59):                                                                                   # close louvres set back behind the frame
    p=SL[i]; t=(SL[i+1]-SL[i-1]).normalized(); n=V((t.y,-t.x)); n=n if n.y>0 else -n; q=p-n*.009+t*-.0045; k=len(vs); vs+=[P(-.146,*p),P(.146,*p),P(.146,*q),P(-.146,*q)]; fs.append((k,k+1,k+2,k+3))
o=mesh(vs,fs,'slat'); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.0011
for x in[-.121,-.100,-.079,-.019,0,.019,.079,.100,.121]: tube([P(x,*srow(i,-.0115)) for i in range(3,42)],.0011,'slat')
for x in(-.168,.168):
    for i in(4,12,20,28,36,42): p=srow(i,.0045); q=srow(i,.0145)-p; hexb(P(x,*p),(0,q.x,q.y),.0052,.003,'bolt')
grid([[P(x,1.535+.002,z) for x in(-.192,0,.192)] for z in(.893,.80,.70,.58)],'body',.003); tube([P(-.19,1.534,.893),P(.19,1.534,.893)],.005,'body')
# ---------------- rear tub: plates between belt and rail, rails, stanchions
PK=ref(75,1103,'RN'); PK=(PK[0],1.193); TR=1.030; COR=(2.996,.535)
def lean(z): return .474-.05*max(0,z-.862)
def rear(sd):
    HR=.060; hc=V((PK[0],PK[1]-HR)); w0=V((2.839,.862))-hc; f0=math.atan2(w0.y,w0.x)+math.acos(HR/w0.length); f1=math.radians(139); arc=[hc+V((math.cos(a),math.sin(a)))*HR for a in[f0+(f1-f0)*i/18 for i in range(19)]]     # true half-round top
    leg=lambda z: 2.839-(z-.862)*(2.839-arc[0].x)/(arc[0].y-.862); toe=arc[-1].x-(arc[-1].y-TR)/math.tan(math.radians(49))
    T=[(2.118,.862),(2.090,1.0),(2.105,1.022),(2.13,1.026),(2.30,1.026),(2.545,1.024),(2.57,1.004),(leg(.99)-.004,.990)]; B=[(2.119,.862),(2.12,.862),(2.13,.862),(2.15,.862),(2.33,.862),(2.545,.862),(2.60,.862),(2.835,.862)]
    grid([[P(sd*lean(z),s,z) for s,z in[(a[0]+(b[0]-a[0])*k/4,a[1]+(b[1]-a[1])*k/4) for k in range(5)]] for a,b in zip(T,B)],'body',.004)
    r=.0118; n=lambda s,z,x=0:P(sd*(lean(z)-.004+x),s,z)
    rail=[n(2.839,.862,.004)]+[n(*q) for q in arc]; low=fil([n(*arc[-1]),n(toe,TR),n(2.30,TR),n(2.125,TR)],.042,9)
    tube(cr([P(sd*(lean(.862)+.012),2.996,.540),rail[0]],8)[:-1]+rail+low[1:-1]+fil([n(2.30,TR),n(2.094,TR),n(2.122,.866)],.045,8)[1:],r,'body')
    for (a,b) in(((2.571,.866),(2.539,TR-.004)),((2.339,.866),(2.307,TR-.004))): tube([n(*a,.003),n(*b,.003)],.0085,'body')
    for s,z in((2.571,.872),(2.339,.872),(2.13,.872)): box(n(s,z,.004),(.010,.030,.020),'body',.003)
    tube([P(sd*(wx(q.x,q.y)+.001),q.x,q.y) for q in lerpc([(2.996,.535),(2.839,.861)],8)],.0118,'body')
    # inside: seat box, foot well, louvred sloping plate, step
    plate([(2.16,.85),(2.16,.70),(2.62,.70),(2.62,.85)],sd*.02,sd*.455,'tub',.004)
    o=[(2.625,.74),(2.695,.74),(2.705,.735),(2.935,.555),(2.985,.545)]; grid([[P(sd*x,s,z) for s,z in o] for x in(.115,.30,.462)],'body',.004,.4)
    d=V((0,.230,-.180)).normalized()
    for i in range(9): q=P(sd*.395,2.728+.0215*i,.7185-.0168*i); box(q+V((0,.0015,.0025)),(.062,.0085,.004),'void',.0005,(-.664,0,0)); box(q+V((0,-.004,.0065)),(.068,.010,.003),'body',.001,(-1.0,0,0))
    for i in range(3): hexb(P(sd*.20,2.75+.075*i,.703-.0587*i),(0,.6,.8),.005,.004)
    # below the sill, rear lamp stalk and drain
    plate([(2.88,.53),(2.965,.53),(2.92,.45),(2.80,.40)],sd*.14,sd*.29,'tub',.008); cyl(P(sd*.24,2.88,.44),(0,1,-.2),.020,.02,'void',20)
mir(rear)
rod(P(-.487,2.985,.537),P(.487,2.985,.537),.0165,'body',24); box(P(0,2.965,.525),(.96,.05,.012),'body',.003)
mir(lambda sd: cyl(P(sd*.482,2.985,.537),(sd,0,0),.018,.010,'body',24))
# bench: squab, back cushion and its frame
def cushion(c,sz,rot,mat='seatl',r=.019,crown=.010):
    """stuffed cushion: rounded edges, a visible crown, piping round both long faces"""
    M=Matrix.Translation(c)@Matrix.Rotation(rot,4,'X'); d=[v/2 for v in sz]; bm=bmesh.new()
    U=lambda h:[-h,-h+r*.12,-h+r*.35,-h+r*.7,-h+r]+[(-h+r)*(1-i/6)+(h-r)*i/6 for i in range(1,6)]+[h-r,h-r*.7,h-r*.35,h-r*.12,h]
    for ax in range(3):
        b_,c_=(ax+1)%3,(ax+2)%3
        for sg in(-1,1):
            g=[]
            for u in U(d[b_]):
                row=[]
                for v in U(d[c_]):
                    q=[0,0,0]; q[ax]=sg*d[ax]; q[b_]=u; q[c_]=v; i=V([max(-h+r,min(h-r,x)) for x,h in zip(q,d)]); n=(V(q)-i).normalized(); p=i+n*r
                    p[ax]+=sg*crown*(1-(u/d[b_])**4)*(1-(v/d[c_])**4)*(1 if d[ax]<.08 else .35); row.append(bm.verts.new(M@p))
                g.append(row)
            for i in range(len(g)-1):
                for j in range(len(g[0])-1): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.normal_update(); vs=[v.co.copy() for v in bm.verts]; bm.verts.index_update(); fs=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); mesh(vs,fs,mat,0,True)
    th=min(range(3),key=lambda i:d[i]); a_,b_=[i for i in range(3) if i!=th]; e=r*.30
    for sg in(-1,1):
        pp=[]
        for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):
            for k in range(7):
                a=math.atan2(v,u)-math.pi/4+math.pi/2*k/6; q=[0,0,0]; q[th]=sg*(d[th]-e); q[a_]=u*(d[a_]-r-.006)+(r+.006-e)*math.cos(a); q[b_]=v*(d[b_]-r-.006)+(r+.006-e)*math.sin(a); pp.append(M@V(q))
        tube(pp,.0038,mat,True)
b0=V(ref(293,1225,'B')); b1=V((ref(320,1110,'B')[0],1.198)); BA=math.atan2(b0.x-b1.x,b1.y-b0.y); BM=(b0+b1)/2; dv=(b1-b0).normalized(); nn=V((dv.y,-dv.x)); nn=nn if nn.x>0 else -nn; BL=(b1-b0).length
cq=BM+nn*.052+dv*.020; cushion(P(0,cq.x,cq.y),(.79,.088,BL*.84),BA)
fr=lambda x,k,o=0:P(x,*(b0+dv*(BL*k)+nn*o))                                                             # slim tube frame with a dark board let into it
tube(fil([fr(-.413,-.05),fr(-.413,.985),fr(.413,.985),fr(.413,-.05)],.035,8),.0100,'body'); tube([fr(-.413,.05),fr(.413,.05)],.0075,'body')
box(P(0,BM.x+nn.x*.006,BM.y+nn.y*.006),(.815,.005,BL*.95),'board',.001,(BA,0,0))
for x in(-.413,.413):
    q=BM+nn*.012; box(P(x,q.x,q.y),(.006,.022,BL*.92),'body',.002,(BA,0,0))
for x in(-.385,-.13,.13,.385): hexb(fr(x,.93,.003),(0,-dv.y,dv.x),.005,.004)
cushion(P(0,2.405,.905),(.86,.43,.115),.03,r=.024,crown=.014)
# ---------------- rear centre housing: arched hood, tail lights, open bay with the silencer outlet, tow hitch
def arch(w,z0,z1,s,k=16): r=w; return [P(-w,s(z0),z0)]+[P(-w*math.cos(a),s(z1-r+r*math.sin(a)),z1-r+r*math.sin(a)) for a in[math.pi*i/k for i in range(k+1)]]+[P(w,s(z0),z0)]
back=lambda z:2.955-(z-.545)*.235
ST=[(0,.132,1.062,.545),(.006,.140,1.069,.545),(.035,.140,1.070,.56),(.09,.139,1.058,.60),(.14,.136,1.028,.64),(.19,.130,.975,.68),(.235,.122,.900,.72),(.27,.112,.82,.74)]
grid([arch(w,z0,z1,lambda z,d=d:back(z)-d) for d,w,z1,z0 in ST],'body',.004,.7)
f0=arch(.132,.545,1.062,back); dep=.012
def panel(z0,z1,w,mat,d=dep,t=.006,bev=.002): q=(z0+z1)/2; return box(P(0,back(q)-d,q),(w,t,(z1-z0)*1.027),mat,bev,(math.atan(.235),0,0))
mesh([p+V((0,-.010,0)) for p in f0[2:-2]]+[P(.128,back(.87)-.01,.87),P(-.128,back(.87)-.01,.87)],[tuple(range(len(f0)-2))],'body')
panel(.862,.93,.215,'body',.004,.012); 
for x in(-.068,-.040,.040,.068): z=.915; box(P(x,back(z)+.005,z),(.014,.004,.040),'void',.0005,(math.atan(.235),0,0))
rod(P(-.10,back(.945)+.002,.945),P(.10,back(.945)+.002,.945),.004,'bolt'); q=P(-.035,back(1.0)-.006,1.0); cyl(q,(0,1,.23),.030,.022,'body',30); cyl(q+V((0,.022,.005)),(0,1,.23),.021,.008,'red',26)
for x in(-.118,.118): plate([(back(.86)-.03,.86),(back(.86),.86),(back(.56),.56),(back(.56)-.03,.56)],x-.006,x+.006,'body',.002)
box(P(0,back(.72)-.05,.70),(.225,.10,.012),'body',.002); mesh([P(-.12,2.75,.55),P(.12,2.75,.55),P(.12,2.72,.86),P(-.12,2.72,.86)],[(0,1,2,3)],'void')
panel(.725,.862,.215,'tub',.040,.005)                                                                    # plate recess, left empty
tube(cr([P(.03,2.76,.60),P(.03,2.86,.625),P(.035,2.915,.612),P(.04,2.925,.570)],6),.026,'fork'); 
tube(cr([P(.03,2.76,.60),P(.03,2.86,.625),P(.035,2.915,.612),P(.04,2.925,.565)],6),.0225,'void')
box(P(0,2.985,.548),(.125,.050,.075),'fork',.008); cyl(P(0,2.94,.545),(0,1,0),.034,.075,'fork',32); cyl(P(0,3.006,.545),(0,1,0),.020,.012,'void',24)
for sd in(-1,1): plate([(3.005,.51),(3.045,.525),(3.045,.565),(3.005,.585)],sd*.020,sd*.034,'fork',.003); [hexb(P(sd*.050,3.009,z),(0,1,0),.007,.006) for z in(.528,.570)]
rod(P(0,3.030,.500),P(0,3.030,.605),.009,'bright'); tube([P(.014*math.cos(a),3.030,.615+.014*math.sin(a)) for a in[math.tau*i/16 for i in range(16)]],.003,'bolt',True)
# ---------------- front wheel: dished disc with faint ribs, valve hole, block-tread tyre
WY,WZF=Y(FW[0]),FW[1]
rt=[(-.030,.243),(-.043,.256),(-.0485,.276),(-.046,.297),(-.036,.311),(-.018,.3175),(0,.3185),(.018,.3175),(.036,.311),(.046,.297),(.0485,.276),(.043,.256),(.030,.243),(.030,.236),(-.030,.236)]
o=lathe((0,WY,WZF),(1,0,0),rt+rt[:1],'tyre',128,cap=False)
tb=[]; fb=[]
def block(a,x,r,w,l,h,tilt):
    M=Matrix.Translation((0,WY,WZF))@Matrix.Rotation(a,4,'X')@Matrix.Translation((x,0,r))@Matrix.Rotation(tilt,4,'Y'); i=len(tb)
    tb.extend(M@V((u*w/2*(1 if d<0 else .82),v*l/2*(1 if d<0 else .82),d*h/2)) for u in(-1,1) for v in(-1,1) for d in(-1,1)); fb.extend(tuple(i+k for k in f) for f in[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
NT=74
for i in range(NT):
    a=math.tau*i/NT; k=math.tau/NT/2
    block(a,0,.3195,.017,.020,.009,0); 
    for e in(-1,1): block(a+k,e*.0185,.3190,.015,.020,.009,e*.12); block(a,e*.0345,.3130,.014,.019,.009,e*.62); block(a+k,e*.0435,.3015,.013,.015,.007,e*1.05)
mesh(tb,fb,'tyre',.0012)
for e in(-1,1): tube([(e*.0478,WY+.262*math.cos(a),WZF+.262*math.sin(a)) for a in[math.tau*i/96 for i in range(96)]],.0018,'tyre',True)
def fwheel(e):
    lathe((0,WY,WZF),(e,0,0),[(.020,.2385),(.0335,.2405),(.0365,.2375),(.035,.231),(.027,.226),(.024,.222)],'fdisc',96,cap=False)
    n=300; nr=46; vs=[]; fs=[]; hc=(.185*math.cos(2.25),.185*math.sin(2.25))
    for i in range(nr):
        r=.044+(.226-.044)*i/(nr-1)
        for j in range(n):
            a=math.tau*j/n; d=((a/math.tau*6+.5)%1-.5)*math.tau/6*r; h=.030-.005*(r/.226)**3+.0035*math.exp(-(d/.006)**2)*max(0,min(1,(r-.07)/.02,(.200-r)/.02)); vs.append((e*h,WY+r*math.cos(a),WZF+r*math.sin(a)))
    def hole(i,j):                                                                                      # valve slot: rounded, long way across the radius
        r=.044+(.226-.044)*(i+.5)/(nr-1); a=math.tau*(j+.5)/n; u=(r-.183); v=((a-2.25+math.pi)%math.tau-math.pi)*r; return (abs(u)/.021)**2.6+(abs(v)/.031)**2.6<1
    for i in range(nr-1):
        for j in range(n):
            if hole(i,j): continue
            k=(j+1)%n; fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    lip=[]
    for i in range(40):
        q=math.tau*i/40; f=lambda v,k:math.copysign(abs(v)**(2/2.6),v)*k; rr=.183+f(math.cos(q),.0222); aa=2.25+f(math.sin(q),.0322)/rr; lip.append((e*.0275,WY+rr*math.cos(aa),WZF+rr*math.sin(aa)))
    tube(lip,.0026,'fdisc',True)
    o=mesh(vs,fs,'fdisc',0,True); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.002; m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=.8
    lathe((0,WY,WZF),(e,0,0),[(.014,.058),(.024,.056),(.028,.046),(.036,.042),(.046,.036)],'hub',40); 
    for i in range(8): a=math.tau*i/8; hexb((e*.030,WY+.050*math.cos(a),WZF+.050*math.sin(a)),(e,0,0),.005,.005)
mir(fwheel); rod((-.118,WY,WZF),(.118,WY,WZF),.012,'bright')
# mudguard, stays
mg=lerpc(refs([(886,1319),(893,1311),(905,1304),(925,1300),(945,1301),(965,1307),(985,1317),(1002,1329),(1016,1341)]),26); mg=[V(ref(862,1338))]+[V(ref(874,1326))]+mg
rows=[]
for q in mg:
    n=(V((q.x,q.y))-V(FW)).normalized(); rows.append([P(x,q.x+n.x*d,q.y+n.y*d) for x,d in((-.074,-.052),(-.074,-.030),(-.070,-.012),(-.056,-.002),(-.028,.003),(0,.005),(.028,.003),(.056,-.002),(.070,-.012),(.074,-.030),(.074,-.052))])
grid(rows,'body',.003,.9)
for k in(0,-1): tube([r[k] for r in rows],.004,'body')
tube(rows[-1],.0045,'body')
def stay(e):
    a=P(e*.112,FW[0]-.012,FW[1]+.004); b=P(e*.078,*ref(983,1337)); t=(b-a); loft([tuple(a+V((0,.007,-.007))),tuple(a+V((0,-.007,.007))),tuple(a+V((e*.005,-.007,.007))),tuple(a+V((e*.005,.007,-.007)))],[tuple(b+V((0,.013,-.009))),tuple(b+V((0,-.013,.009))),tuple(b+V((e*.005,-.013,.009))),tuple(b+V((e*.005,.013,-.009)))],'body',.0015); hexb(b+V((e*.004,0,-.008)),(e,0,0),.005,.004)
mir(stay)
# ---------------- girder fork: forged blades with a raised spine, links, springs, steering head
FRT=refs([(829,1196),(840,1213),(860,1245),(878,1276),(889,1299),(896,1325),(905,1360),(915,1400),(921,1424),(925,1440)]); BAK=refs([(816,1207),(822,1230),(834,1268),(846,1300),(853,1322),(868,1356),(887,1396),(900,1424),(907,1442)])
FRT=lerpc(cr(FRT,4),24); BAK=lerpc(cr(BAK,4),24); AX=V(FW)
def blade(e):
    t=[i/23 for i in range(24)]; xs=[e*(.100-.002*math.sin(u*math.pi)+.006*u) for u in t]; rows=[]
    for f,b,x in zip(FRT,BAK,xs):
        w=(f-b).length; q=lambda k:f.lerp(b,k); H=.013
        sec=[(0,-.004),(0,.006),(.03,.012),(.12,.0125),(.16,.007),(.44,.007),(.48,.013),(.56,.013),(.60,.007),(.86,.007),(.90,.012),(.98,.011),(1,.005),(1,-.004),(.95,-.009),(.05,-.009)]
        rows.append([P(x+e*h,q(k).x,q(k).y) for k,h in sec])
    grid(rows,'fork',0,.5,True); 
    p=ref(823,1202); cyl(P(e*.086,*p),(e,0,0),.0235,.034,'fork',32); cyl(P(e*.1205,*p),(e,0,0),.0095,.001,'void',20); lathe(P(e*.119,*p),(e,0,0),[(0,.0165),(.003,.0155),(.003,.0105),(0,.0100)],'bolt',24,cap=False)
    p=ref(865,1306); cyl(P(e*.088,*p),(e,0,0),.021,.038,'fork',32); cyl(P(e*.1265,*p),(e,0,0),.0095,.001,'void',20); box(P(e*.112,p[0]-.006,p[1]-.028),(.020,.018,.024),'fork',.003); hexb(P(e*.122,p[0]-.006,p[1]-.030),(e,0,0),.006,.006)
    cyl((e*.096,WY,WZF),(e,0,0),.024,.026,'fork',30); q=ref(917,1437); cyl(P(e*.094,q[0],FW[1]-.001),(e,0,0),.0275,.022,'fork',30); hexb((e*.121,WY,WZF),(e,0,0),.0145,.011,'bright')
    # links: head -> blade top, head -> blade middle
    a=V(ref(788,1194)); b=V(ref(823,1202)); L=lambda a,b,x0,x1,w0,w1,m='fork':plate([tuple(a+n_*w0) for n_ in[V((-(b-a).normalized().y,(b-a).normalized().x))]]+[tuple(b+V((-(b-a).normalized().y,(b-a).normalized().x))*w1),tuple(b-V((-(b-a).normalized().y,(b-a).normalized().x))*w1),tuple(a-V((-(b-a).normalized().y,(b-a).normalized().x))*w0)],x0,x1,m,.003)
    L(a,b,e*.066,e*.082,.013,.011); cyl(P(e*.052,*a),(e,0,0),.021,.034,'fork',28); hexb(P(e*.086,*a),(e,0,0),.009,.006)
    a=V(ref(812,1301)); b=V(ref(865,1306)); L(a,b,e*.112,e*.126,.017,.015); cyl(P(e*.095,*a),(e,0,0),.019,.034,'fork',28); cyl(P(e*.1295,*a),(e,0,0),.007,.001,'void',16)
    # spring with its seats
    p0,p1=P(e*.043,*ref(799,1203)),P(e*.043,*ref(838,1298)); ax=(p1-p0); L_=ax.length; ax.normalize(); u=ax.orthogonal().normalized(); w=ax.cross(u); N=12.5
    tube([p0+ax*(L_*i/300)+(u*math.cos(math.tau*N*i/300)+w*math.sin(math.tau*N*i/300))*.0265 for i in range(301)],.0050,'spring'); cyl(p0-ax*.012,ax,.031,.014,'fork',28); cyl(p1-ax*.002,ax,.031,.014,'fork',28); rod(p0,p1,.010,'gun')
mir(blade)
h0=V(ref(783,1152)); h1=V(ref(836,1310)); hv=(h1-h0).normalized(); hd=V((0,hv.x,hv.y)); hp=lambda d,x=0,o=0:P(x,h0.x,h0.y)+hd*d+V((0,hv.y,-hv.x))*o
lathe(hp(.0),hd,[(0,.012),(.002,.020),(.018,.0215),(.020,.017),(.024,.017),(.026,.026),(.045,.027),(.048,.022),(.06,.024),(.20,.024),(.46,.022)],'fork',32); hexb(hp(-.008),hd,.014,.012,'gun')
rod(hp(.05,0,-.040),hp(.42,0,-.040),.030,'gun',28)                                                       # steering tube behind the springs
loft([tuple(hp(.035,x,o)) for x,o in((-.045,-.030),(.045,-.030),(.045,.028),(-.045,.028))],[tuple(hp(.125,x,o)) for x,o in((-.058,-.034),(.058,-.034),(.058,.020),(-.058,.020))],'fork',.008)      # upper yoke casting
for p in((823,1202),(865,1306)): rod(P(-.090,*ref(*p)),P(.090,*ref(*p)),.011,'fork')
for p in((788,1194),(812,1301)): rod(P(-.07,*ref(*p)),P(.07,*ref(*p)),.014,'fork')
q=V(ref(868,1322)); box(P(0,q.x,q.y),(.175,.055,.010),'fork',.003,(.45,0,0)); q=V(ref(812,1301)); box(P(0,q.x+.012,q.y),(.13,.05,.05),'fork',.008)
plate([ref(800,1300),ref(765,1236),ref(778,1224),ref(792,1224),ref(812,1296)] and [(.70,.72),(.735,.90),(.765,.91),(.80,.86),(.80,.72)],-.055,.055,'tub',.014); box(P(0,.66,.735),(.12,.09,.06),'tub',.010)
# bars, grips, levers, cables
g=ref(693,1163,'G')
def bars(e):
    B=cr([hp(.055,e*.006,-.024),hp(.052,e*.06,-.030),P(e*.13,*ref(752,1166)),P(e*.21,*ref(738,1171)),P(e*.270,*ref(722,1163,'G')),P(e*.300,*ref(712,1161,'G')),P(e*.342,*g)],6); tube(B,.0125,'fork')
    a=V(B[-1]); d=(V(B[-1])-V(B[-7])).normalized(); a0=a-d*.105; cyl(a0,d,.0175,.118,'knob',24); [lathe(a0+d*(.010+.0095*i),d,[(0,.0176),(.002,.0188),(.004,.0176)],'knob',20,cap=False) for i in range(11)]
    cyl(a0-d*.016,d,.020,.016,'gun',24); lathe(a+d*.012,d,[(0,.0175),(.006,.019),(.010,.012),(.0105,.007)],'knob',24)
    pv=a0-d*.03+V((0,-.030,.002)); tube(cr([a0-d*.03,pv,pv+d*.06+V((0,-.012,.006)),pv+d*.125+V((0,.004,.004)),pv+d*.150+V((0,.010,.002))],5),.0045,'bright'); box(a0-d*.03+V((0,-.012,0)),(.024,.030,.018),'gun',.004)
    tube(cr([pv,hp(.03,e*.12,-.02)+V((0,-.03,.02)),hp(.12,e*.05,-.05),P(e*.035,*ref(752,1200)),P(e*.03,*ref(764,1222))],8),.0032,'knob')
mir(bars); box(hp(.045,0,-.024),(.075,.040,.034),'fork',.006,(-.45,0,0)); 
for e in(-1,1): hexb(hp(.022,e*.026,-.026),hd*-1,.007,.008)
tube(cr([P(.01,*ref(762,1185)),P(.01,*ref(750,1194)),P(.01,*ref(748,1200)),P(.01,*ref(757,1206)),P(.01,*ref(759,1216)),P(.01,*ref(764,1228))],6),.0036,'knob')
a=P(.030,*ref(765,1153)); lathe(a,(0,-.12,1),[(0,.010),(.004,.012),(.006,.028),(.013,.030),(.017,.026),(.018,.001)],'fork',32); 
# lamp: flat shrouded headlamp on a tapered post
LT=refs([(873,1259),(875,1250),(883,1243),(900,1242.5),(918,1245),(935,1251),(947,1255),(953,1260)]); LB=refs([(873,1262),(876,1264),(886,1265.5),(900,1267),(914,1269),(925,1262),(940,1262),(953,1263)])
T,B=lerpc(cr(LT,4),22),lerpc(cr(LB,4),22); rows=[]
for i,(a,b) in enumerate(zip(T,B)):
    t=i/21; w=.074*min(1,math.sqrt(max(.0,1-(1-min(1,t/.28))**2))+.10)*(1-.30*max(0,(t-.75)/.25)**2); s=(a.x+b.x)/2; row=[]
    for k in range(25): u=-1+2*k/24; row.append(P(w*u,a.x+(b.x-a.x)*abs(u)**3,b.y+(a.y-b.y)*(1-abs(u)**3.2)**.62))
    rows.append(row)
grid(rows,'lampc',.0025,.9); tube([r[0] for r in rows]+[r[-1] for r in rows[::-1]],.0040,'lampc',True); tube([q+V((0,0,.0012)) for q in rows[8][1:-1]],.0014,'gun')
q=P(0,ref(905,1262)[0],ref(905,1262)[1]); cyl(q+V((0,.02,-.006)),(0,-1,-.08),.052,.012,'gun',32); box(q+V((0,-.022,.002)),(.105,.045,.006),'glass',.002)
box(P(0,ref(892,1265)[0],ref(892,1265)[1]),(.13,.08,.004),'gun',.001)
lathe(P(0,*ref(905,1299)),(0,.06,1),[(0,.030),(.010,.026),(.045,.018),(.050,.021),(.056,.021),(.060,.0135),(.095,.0135)],'fork',28); box(P(0,ref(905,1277)[0]-.022,ref(905,1277)[1]),(.020,.026,.022),'gun',.003)
box(P(0,*ref(905,1300.5)),(.070,.088,.006),'fork',.002,(-.06,0,0)); [hexb(P(x,ref(905+dx,1299)[0],ref(905+dx,1299)[1]),(0,0,1),.005,.007) for x in(-.024,.024) for dx in(-13,13)]
tube(cr([P(.02,*ref(893,1268)),P(.04,*ref(884,1285)),P(.045,*ref(872,1303)),P(.045,*ref(848,1312))],6),.0035,'knob')

PARTS=COL['hull']
def studio_free(): return PARTS
if __name__=='__main__':
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); import numpy as np; lo,hi=np.full(3,9.),np.full(3,-9.); nv=0
    for o in PARTS:                                                                                       # true size, from the finished vertices
        e=o.evaluated_get(dg); me=e.to_mesh(); a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); M=np.array(o.matrix_world); a=a.reshape(-1,3)@M[:3,:3].T+M[:3,3]; lo=np.minimum(lo,a.min(0)); hi=np.maximum(hi,a.max(0)); nv+=len(a); e.to_mesh_clear()
    print('length %.3f  width %.3f  height %.3f  lowest %.3f'%(hi[1]-lo[1],hi[0]-lo[0],hi[2],lo[2]),' parts',len(PARTS),' vertices',nv)
