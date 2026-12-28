"""FV433 Abbot, modelled from the 1:n drawing (78.25 px/m). Front is -Y, vehicle right is -X, metres."""
import bpy, math, random
from mathutils import Vector as V, Matrix
random.seed(4)
PIV=1.169
def YY(px): return (px-490)/78.25+2.68      # drawing x -> world Y
def XX(py): return (py-408)/78.25           # plan y -> world X (up = vehicle right = -X)
MATS={}
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; return m,t,t.nodes.get('Principled BSDF') or next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
def lin(h): 
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
def simple(name,col,rough=.6,metal=0,emit=0):
    m,t,b=nodes(name); b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(1,.95,.85,1); b.inputs['Emission Strength'].default_value=emit
    MATS[name]=m; return m
def weathered(name,col,rough,dust,mud,wear,wearcol='#6d7058',fade=.25,chip=0,top=0,streak=0,soot=0,oil=0):
    """paint + tonal fade + dust in creases + edge wear + mud"""
    m,t,b=nodes(name); N=t.nodes.new; L=t.links.new
    tc=N('ShaderNodeTexCoord'); geo=N('ShaderNodeNewGeometry')
    def noise(s,d=6,r=.6):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L(geo.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
    def ramp(src,a,z,top=1):
        r=N('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=z; r.inputs[4].default_value=top; r.clamp=True; L(src,r.inputs[0]); return r.outputs[0]
    def mix(fac,a,c):
        x=N('ShaderNodeMix'); x.data_type='RGBA'
        i=[s for s in x.inputs if s.type=='RGBA']
        if hasattr(fac,'links'): L(fac,x.inputs[0])
        else: x.inputs[0].default_value=fac
        for s,vv in zip(i,(a,c)):
            if hasattr(vv,'links'): L(vv,s)
            else: s.default_value=vv
        return next(o for o in x.outputs if o.type=='RGBA')
    def math_(op,a,c):
        x=N('ShaderNodeMath'); x.operation=op; x.use_clamp=True
        for s,vv in zip(x.inputs,(a,c)):
            if hasattr(vv,'links'): L(vv,s)
            else: s.default_value=vv
        return x.outputs[0]
    base=lin(col); light=[min(1,c*1.55+.012) for c in base[:3]]+[1]; dark=[c*.62 for c in base[:3]]+[1]
    c=mix(ramp(noise(1.7),.35,.7,fade*2),base,light); c=mix(ramp(noise(5.5),.5,.75,fade*1.6),c,dark)
    ao=N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.09; ao.samples=6
    crease=math_('SUBTRACT',1,ao.outputs['AO'])
    c=mix(math_('MULTIPLY',ramp(crease,.25,.85),dust),c,lin('#1d1c14'))
    if wear:
        bv=N('ShaderNodeBevel'); bv.samples=4; bv.inputs['Radius'].default_value=.020 if chip else .012
        d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(bv.outputs[0],d.inputs[0]); L(geo.outputs['Normal'],d.inputs[1])
        e=math_('MULTIPLY',ramp(math_('SUBTRACT',1,d.outputs['Value']),.02,.14),ramp(noise(9),.42,.62,wear)); c=mix(e,c,lin(wearcol))
    # --- service wear, all driven by world position / slope so it sits where it would on the vehicle
    def stretch(sx,sy,sz,d=5,ro=.6):
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sx,sy,sz); L(geo.outputs['Position'],mp.inputs['Vector']); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=ro; L(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    sepn=N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'],sepn.inputs[0]); up=ramp(sepn.outputs[2],.45,.95); side=math_('SUBTRACT',1,ramp(sepn.outputs[2],.25,.6))
    def blob(x0,y0,z0,rx,ry,rz):
        vs=N('ShaderNodeVectorMath'); vs.operation='SUBTRACT'; L(geo.outputs['Position'],vs.inputs[0]); vs.inputs[1].default_value=(x0,y0,z0)
        vd=N('ShaderNodeVectorMath'); vd.operation='DIVIDE'; L(vs.outputs[0],vd.inputs[0]); vd.inputs[1].default_value=(rx,ry,rz)
        vl=N('ShaderNodeVectorMath'); vl.operation='LENGTH'; L(vd.outputs[0],vl.inputs[0]); return math_('SUBTRACT',1,ramp(vl.outputs['Value'],.15,1))
    if streak:
        c=mix(math_('MULTIPLY',side,ramp(stretch(26,26,1.5),.52,.72,streak)),c,lin('#23231a'))
        c=mix(math_('MULTIPLY',side,ramp(stretch(17,17,.9),.60,.78,streak*.8)),c,lin('#8a7f62'))
    if top:
        c=mix(math_('MULTIPLY',up,math_('MULTIPLY',ramp(noise(3.1,10,.7),.38,.66,top),ramp(noise(38,4,.7),.25,.6))),c,lin('#8d8063'))
        c=mix(math_('MULTIPLY',up,ramp(stretch(30,2.2,1,6),.60,.76,top*.7)),c,lin('#4b4a35'))
    if oil:
        for q in((.45,-1.75,1.3,.55,.5,.5),(-.55,-1.15,1.45,.4,.35,.4),(.2,-.45,1.6,.7,.35,.4)): c=mix(math_('MULTIPLY',blob(*q),ramp(noise(11,8,.7),.36,.56,oil)),c,lin('#14130d'))
    if soot: c=mix(math_('MULTIPLY',blob(1.2,-.15,1.25,.5,1.1,.5),ramp(noise(6,8,.65),.2,.5,soot)),c,lin('#0f0f0d'))
    if chip:
        fine=ramp(noise(46,5,.72),.60,.63); wide=ramp(noise(4,4),.46,.62)
        ed=ramp(math_('SUBTRACT',1,d.outputs['Value']),.004,.03)
        halo=math_('MULTIPLY',math_('MAXIMUM',ed,math_('MULTIPLY',wide,.0)),ramp(noise(30,5,.72),.44,.50,chip)); c=mix(halo,c,lin('#7a7d5c'))
        c=mix(math_('MULTIPLY',math_('MULTIPLY',ed,ramp(noise(30,5,.72),.50,.53)),chip),c,lin('#2b2622'))
        c=mix(math_('MULTIPLY',math_('MULTIPLY',wide,ramp(noise(52,3,.6),.63,.65)),chip*.8),c,lin('#33291f'))
    r=rough
    if top or streak:
        rr_=N('ShaderNodeMapRange'); L(noise(7,6,.7),rr_.inputs[0]); rr_.inputs[1].default_value=.35; rr_.inputs[2].default_value=.65; rr_.inputs[3].default_value=max(.2,rough-.12); rr_.inputs[4].default_value=min(.95,rough+.2); r=rr_.outputs[0]
    if mud:
        f=math_('ADD',ramp(noise(2.3,9,.68),.60-mud*.24,.66-mud*.2),math_('MULTIPLY',ramp(crease,.15,.6),mud))
        # mud belongs where the tracks throw it: the nose, both sides, and anything low. The middle of the roof stays mostly paint, with dust and the odd splash.
        sp=N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sp.inputs[0]); ax=math_('ABSOLUTE',sp.outputs[0],0)
        side=ramp(ax,.42,1.2); r_=N('ShaderNodeMapRange'); r_.inputs[1].default_value=-.6; r_.inputs[2].default_value=-2.3; r_.clamp=True; L(sp.outputs[1],r_.inputs[0]); front=r_.outputs[0]
        r2=N('ShaderNodeMapRange'); r2.inputs[1].default_value=1.45; r2.inputs[2].default_value=.9; r2.clamp=True; L(sp.outputs[2],r2.inputs[0]); low=r2.outputs[0]
        where=math_('MAXIMUM',math_('MAXIMUM',side,front),low); where=math_('ADD',math_('MULTIPLY',where,.66),.34); f=math_('MULTIPLY',f,where)
        mc=mix(ramp(noise(14),.35,.7),lin('#3b2619'),lin('#73503a')); c=mix(math_('MULTIPLY',f,.94),c,mc)
        x=N('ShaderNodeMix'); L(f,x.inputs[0]); x.inputs[3].default_value=.95
        if hasattr(r,'links'): L(r,x.inputs[2])
        else: x.inputs[2].default_value=rough
        r=x.outputs[0]
    L(c,b.inputs['Base Color'])
    if hasattr(r,'links'): L(r,b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=r
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12 if not mud else .35; bp.inputs['Distance'].default_value=.01; L(noise(60 if not mud else 22),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return m
def cast(name,col,rust,metal=.45):
    """cast steel: rust in patches and creases, bare metal where it rubs"""
    m,t,b=nodes(name); N=t.nodes.new; L=t.links.new; geo=N('ShaderNodeNewGeometry')
    def ns(sc,a,z,top):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.7; L(geo.outputs['Position'],n.inputs['Vector']); q=N('ShaderNodeMapRange'); q.clamp=True; q.inputs[1].default_value=a; q.inputs[2].default_value=z; q.inputs[4].default_value=top; L(n.outputs[0],q.inputs[0]); return q.outputs[0]
    def mix(f,a,c):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; L(f,x.inputs[0]); i=[q for q in x.inputs if q.type=='RGBA']
        for q,v in zip(i,(a,c)):
            if hasattr(v,'links'): L(v,q)
            else: q.default_value=v
        return x,next(o for o in x.outputs if o.type=='RGBA')
    x,c=mix(ns(9,.42,.62,.85),lin(col),lin(rust)); m['base']=x.name; x,c=mix(ns(34,.5,.68,.6),c,lin('#6e4e39')); x,c=mix(ns(17,.56,.7,.7),c,lin('#1b1713'))
    bv=N('ShaderNodeBevel'); bv.samples=4; bv.inputs['Radius'].default_value=.007; d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L(bv.outputs[0],d.inputs[0]); L(geo.outputs['Normal'],d.inputs[1]); q=N('ShaderNodeMapRange'); q.clamp=True; q.inputs[1].default_value=.97; q.inputs[2].default_value=.86; q.inputs[4].default_value=.55; L(d.outputs['Value'],q.inputs[0]); x,c=mix(q.outputs[0],c,lin('#8f8779'))
    L(c,b.inputs['Base Color']); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=.62
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=70; L(geo.outputs['Position'],n.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.3; bp.inputs['Distance'].default_value=.004; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); MATS[name]=m; return m
simple('rubber','#1b1b1a',.85); simple('steel','#4a4640',.5,.7); cast('track','#3a342c','#4b3627'); cast('spare','#33312d','#3c3027'); simple('reflector','#d9dcda',.12,1); simple('bulb','#ffffff',.3); simple('cord','#171715',.7); simple('dark','#0b0c0b',.9)
simple('glass','#1a2730',.12); simple('lamp','#dfe6e4',.1); simple('red','#a3140e',.3); simple('amber','#c2630f',.3); simple('white','#e9e9e4',.5)
simple('wood','#8a6238',.7); simple('canvas','#6c6547',.95); simple('strap','#35301f',.9); simple('plate','#0c0c0c',.5); simple('rust','#4a2d1e',.8,.2); simple('net','#3d4a26',.95); simple('silencer','#101112',.28); simple('mbrake','#1d1e1d',.5,.3); simple('yellow','#d9a514',.5); simple('blue','#12276b',.5)
PAINT=bpy.data.materials.new('PAINT'); MATS['paint']=PAINT
FIN={'fresh':dict(col='#3d4629',rough=.60,dust=.75,mud=0,wear=.25,fade=.26,chip=.55,top=.42,streak=.42,soot=.6,oil=.6),
     'clean':dict(col='#424a30',rough=.6,dust=.85,mud=0,wear=.45,fade=.36,chip=.85,top=.62,streak=.6,soot=.75,oil=.75),
     'mud':dict(col='#40472d',rough=.7,dust=.9,mud=1,wear=.35,fade=.34,chip=.7,top=.6,streak=.6,soot=.7,oil=.6),
     'orange':dict(col='#c2640f',rough=.5,dust=.95,mud=0,wear=.4,wearcol='#e79a46',fade=.34,chip=.65,top=.42,streak=.45,soot=.75,oil=.75),
     'primer':dict(col='#83341f',rough=.62,dust=.4,mud=0,wear=0,fade=.10)}
ALL=[]; AER=[]; COL={'hull':[], 'turret':[]}; CUR='hull'
def reg(o,mat,bev=0,smooth=False):
    o.data.materials.clear(); o.data.materials.append(MATS[mat]); bpy.context.collection.objects.link(o) if o.name not in bpy.context.collection.objects else None
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    if bev:
        m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=.6
    COL[CUR].append(o); return o
def mesh(vs,fs,mat='paint',bev=0,smooth=False):
    me=bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in vs],[],fs); me.validate(); me.update()
    import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    return reg(bpy.data.objects.new('m',me),mat,bev,smooth)
def box(c,s,mat='paint',bev=.008,rot=(0,0,0)):
    h=[x/2 for x in s]; o=mesh([(a*h[0],b_*h[1],d*h[2]) for a in(-1,1) for b_ in(-1,1) for d in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,bev)
    o.location=c; o.rotation_euler=rot; return o
def lathe(p,axis,prof,mat='paint',n=40,cap=True):
    """prof: (distance along axis, radius)"""
    a=V(axis).normalized(); q=a.to_track_quat('Z','Y'); vs=[];fs=[]
    for d,r in prof:
        for i in range(n): vs.append(V(p)+q@V((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),d)))
    for k in range(len(prof)-1):
        for i in range(n): j=(i+1)%n; fs.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    if cap: fs+= [tuple(range(n))[::-1],tuple(range((len(prof)-1)*n,len(prof)*n))]
    o=mesh(vs,fs,mat); 
    for f in o.data.polygons: f.use_smooth=len(f.vertices)==4
    m=o.modifiers.new('e','EDGE_SPLIT'); m.split_angle=.55; return o
def cyl(p,axis,r,l,mat='paint',n=32,ch=.006): 
    ch=min(ch,r*.3,l*.3); return lathe(p,axis,[(0,r-ch),(ch,r),(l-ch,r),(l,r-ch)],mat,n)
def tube(pts,r,mat='paint',cyc=False):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for a,b in zip(s.points,pts): a.co=(*b,1)
    s.use_cyclic_u=cyc; o=bpy.data.objects.new('t',c); return reg(o,mat)
def loft(a,b,mat='paint',bev=.012):
    n=len(a); return mesh(a+b,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,bev)
def prism(prof,x0,x1,mat='paint',bev=.01): return loft([(x0,y,z) for y,z in prof],[(x1,y,z) for y,z in prof],mat,bev)
def lattice(o,u,w,step=.05,t=.006,mat='paint'):
    """diamond mesh panel over parallelogram o,u,w"""
    o,u,w=V(o),V(u),V(w); lu,lw=u.length,w.length; uu,ww=u/lu,w/lw; nn=uu.cross(ww).normalized()*t*.6; vs=[];fs=[]
    k=-lw
    while k<lu:
        for sgn in(1,-1):
            a=max(0,-k); b=min(lw,lu-k)
            if b-a>.01:
                p=[(k+a,a if sgn>0 else lw-a),(k+b,b if sgn>0 else lw-b)]; s=V((1,0,0))*0
                A,B=[o+uu*q[0]+ww*q[1] for q in p]; side=(B-A).normalized().cross(nn.normalized())*t/2; i=len(vs)
                vs+=[A-side-nn,A+side-nn,A+side+nn,A-side+nn,B-side-nn,B+side-nn,B+side+nn,B-side+nn]; fs+=[(i,i+1,i+5,i+4),(i+1,i+2,i+6,i+5),(i+2,i+3,i+7,i+6),(i+3,i,i+4,i+7)]
        k+=step
    return mesh(vs,fs,mat)
def text(s,loc,rot,size,mat='white'):
    c=bpy.data.curves.new('x','FONT'); c.body=s; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.002; c.offset=.003; o=bpy.data.objects.new('x',c); reg(o,mat); o.location=loc; o.rotation_euler=rot; return o
def rope(pts,r,mat='cord',n=6):
    P=[V(p) for p in pts]; P=[P[0]]+P+[P[-1]]; o=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n; a,b_,c,d=P[i-1],P[i],P[i+1],P[i+2]; o.append(tuple(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3)))
    return tube(o+[tuple(P[-1])],r,mat)
def weld(pts,r=.007):
    """a weld bead: a slightly uneven run of filler along an edge"""
    o=[]; rn=random.Random(len(pts)*7+int(abs(pts[0][0])*100))
    for a,b in zip(pts,pts[1:]):
        a,b=V(a),V(b); n=max(2,int((b-a).length/.022)); o+=[a.lerp(b,i/n)+V((rn.uniform(-1,1),rn.uniform(-1,1),rn.uniform(-1,1)))*.0018 for i in range(n)]
    return tube([tuple(q) for q in o]+[tuple(pts[-1])],r)
def bolts(a,b,n,r=.013,axis=(0,0,1)):
    for i in range(n): cyl(V(a).lerp(V(b),i/(n-1)),axis,r,.012,n=6,ch=.002)

# ---------------- hull
F,R=-2.47,2.68; W=1.316; ZD=1.56; YK=YY(222); ZF=1.20
def dz(y): return ZD if y>YK else ZD+(ZF-ZD)*(YK-y)/(YK-F-.05)
sl=math.atan2(ZD-ZF,YK-F-.05)
prism([(R-.05,.62),(R-.01,1.1),(R-.03,ZD-.02),(YK,ZD-.02),(F+.06,ZF-.02),(F+.05,1.08),(-2.2,.98),(-2.32,.80),(-1.95,.406),(2.35,.406)],-.86,.86,bev=.012)
prism([(R-.02,ZD-.05),(R-.02,ZD),(YK,ZD),(F+.05,ZF),(F+.05,ZF-.05),(YK,ZD-.05)],-W,W,bev=.008)      # full width deck
prism([(R,1.05),(R,1.09),(F,1.09),(F,1.05)],-W,W,bev=.006)                                             # track guard
for s in(-1,1):
    prism([(R,1.03),(R,1.085),(F,1.085),(F,1.03)],s*(W-.010),s*(W+.005),bev=.003)
    # mesh sides along the hull (photo); silence bay open on the left
    y0=-.04 if s>0 else YK
    box((s*(W-.02),2.0,1.30),(.03,1.3,.4),'dark',0) if 0 else None
    prism([(R-.04,1.09),(R-.04,ZD-.05),(y0,ZD-.05),(y0,1.09)],s*(W-.10),s*(W-.08),'dark',0)
    n=6 if s<0 else 5
    for i in range(n):
        a=y0+(R-.05-y0)*i/n; b=y0+(R-.05-y0)*(i+1)/n
        lattice((s*(W-.02),a+.02,1.10),(0,b-a-.04,0),(0,0,.37),.060,.0115); box((s*(W-.02),a,1.29),(.03,.03,.4),bev=.004)
        box((s*(W-.02),(a+b)/2,1.105),(.028,b-a,.025),bev=.003); box((s*(W-.02),(a+b)/2,1.475),(.028,b-a,.022),bev=.003)
        for z in(1.14,1.29,1.44): cyl((s*(W-.004),a,z),(s,0,0),.011,.010,n=6,ch=.002)
    box((s*(W-.02),R-.05,1.29),(.03,.03,.4),bev=.004)
    if s<0:
        prism([(YK,1.09),(YK,ZD-.05),(F+.35,dz(F+.35)-.05),(F+.35,1.09)],s*(W-.10),s*(W-.08),'dark',0)
        for i in range(4):
            a=YK-i*.33; b=a-.31; h=min(dz(a),dz(b))-.05-1.10
            lattice((s*(W-.02),b,1.10),(0,.30,0),(0,0,h),.060,.0115); box((s*(W-.02),b-.01,1.09+h/2),(.03,.025,h),bev=.004); [cyl((s*(W-.004),b-.01,1.09+h*q),(s,0,0),.011,.010,n=6,ch=.002) for q in(.2,.8)]
    # front mudguard, side lights
    prism([(F+.02,1.07),(F-.10,.98),(F-.14,.86),(F-.12,.86),(F-.08,.97),(F+.03,1.05)],s*.90,s*W,bev=.003)
    box((s*1.12,F-.085,1.0),(.25,.09,.12),bev=.012); box((s*1.12,F-.135,1.052),(.27,.05,.012),bev=.003)
    for x_,m_ in((1.07,'amber'),(1.17,'lamp')):
        lathe((s*x_,F-.125,1.0),(0,-1,0),[(0,.046),(.018,.046),(.022,.040),(.004,.038)],n=24,cap=False); lathe((s*x_,F-.125,1.0),(0,-1,0),[(0,.038),(.016,.036),(.026,.024),(.030,.004)],m_,24)
        for q in(-1,1): cyl((s*x_+q*.034,F-.143,1.0+q*.034),(0,-1,0),.005,.005,'steel',n=6,ch=.001)
    bolts((s*.96,F+.015,1.072),(s*1.28,F+.015,1.072),6,.010); tube([(s*.90,F+.02,1.06),(s*.90,F-.08,.975),(s*.90,F-.13,.86)],.007); rope([(s*1.0,F-.05,1.0),(s*.92,F-.02,.95),(s*.84,F+.04,.93),(s*.74,F+.02,.98)],.009)
    # mirrors
    tube([(s*1.2,F+.10,1.2),(s*1.2,F+.10,1.62)],.013); mr_=box((s*1.22,F+.09,1.62),(.17,.045,.32),'dark',.035); mr_.modifiers[0].segments=5; box((s*1.22,F+.114,1.62),(.145,.004,.29),'glass',.02)
    for z in(1.24,1.52,1.70): box((s*1.2,F+.098,z),(.045,.045,.028),'steel',.005); cyl((s*1.2+.024,F+.098,z),(1,0,0),.008,.012,'steel',n=6,ch=.001)
    box((s*1.2,F+.10,dz(F+.10)+.012),(.10,.10,.018),bev=.004); [cyl((s*1.2+a_,F+.10+b_,dz(F+.10)+.02),(0,0,1),.009,.010,'steel',n=6,ch=.001) for a_ in(-.035,.035) for b_ in(-.035,.035)]
    # lifting eyes, towing eyes
    for y in(F+.22,R-.18): 
        z=dz(y); cyl((s*.98-.018,y,z+.06),(1,0,0),.06,.036); cyl((s*.98-.02,y,z+.075),(1,0,0),.026,.04,'dark'); 
    prism([(-2.2,.86),(-2.42,.72),(-2.44,.62),(-2.36,.58),(-2.05,.56)],s*.62-.02,s*.62+.02,bev=.008); cyl((s*.62-.024,-2.37,.665),(1,0,0),.035,.048,'dark'); tube([(s*.62,-2.37+.055*math.cos(a_),.62+.075*math.sin(a_)) for a_ in[math.radians(q) for q in range(-200,21,20)]],.014,'steel'); weld([(s*.62-.02,-2.2,.86),(s*.62-.02,-2.06,.57)]); weld([(s*.62+.02,-2.2,.86),(s*.62+.02,-2.06,.57)])
    box((s*1.12,R+.02,1.18),(.22,.04,.12),bev=.01); cyl((s*1.07,R+.04,1.18),(0,1,0),.035,.02,'red'); cyl((s*1.17,R+.04,1.18),(0,1,0),.035,.02,'amber')
bolts((-1.2,F+.1,ZF+.0),(1.2,F+.1,ZF+.0),15)
# silencer + exhaust, left side
cyl((W-.16,-1.32,1.21),(0,1,0),.125,1.05,'silencer'); 
for y in(-1.2,-.45): cyl((W-.16,y,1.21),(0,1,0),.131,.03,'silencer')
lathe((W-.16,-.27,1.21),(0,1,0),[(0,.125),(.10,.06),(.25,.05)],'silencer'); tube([(W-.15,-1.3,1.21),(W-.15,-1.5,1.21),(W-.3,-1.6,1.2)],.05,'silencer')
# deck parts lying on the glacis: local frame helper
def G(x,y,h=0): z=dz(y); n=V((0,-math.sin(sl),math.cos(sl))) if y<=YK else V((0,0,1)); return V((x,y,z))+n*h
def gbox(x,y,h,s,mat='paint',bev=.006,rz=0): return box(G(x,y,h),s,mat,bev,(sl if y<=YK else 0,0,rz))
def louvre(x0,x1,y0,y1,n,panels):
    ym=(y0+y1)/2; gbox((x0+x1)/2,ym,.003,(x1-x0,y1-y0,.012),'dark',0)
    for i in range(n+1): o=gbox((x0+x1)/2,y0+(y1-y0)*i/n,.016,(x1-x0,.010,.028),bev=.002)
    for i in range(panels+1): gbox(x0+(x1-x0)*i/panels,ym,.018,(.024,y1-y0+.03,.036),bev=.004)
    for y in(y0-.012,y1+.012): gbox((x0+x1)/2,y,.018,(x1-x0+.024,.022,.036),bev=.004)
louvre(-.27,.93,YY(107),YY(153),15,3); louvre(-.27,.92,YY(238),YY(274),10,3); louvre(.36,.60,YY(192),YY(234),10,1)
for i in range(6): 
    x=-.2+i*.215; y=YY(163); gbox(x,y,.03,(.05,.13,.06),bev=.012); cyl(G(x-.07,y,.05),(1,0,0),.026,.14); gbox(x,y-.10,.016,(.075,.16,.014),bev=.004); [cyl(G(x+q,y-.145,.02),(0,0,1),.011,.012,'steel',n=6,ch=.002) for q in(-.02,.02)]; [gbox(x+q,y+.015,.045,(.018,.085,.085),bev=.008) for q in(-.052,.052)]; [cyl(G(x+q,y,.05),(q,0,0),.014,.012,'steel',n=6,ch=.002) for q in(-.074,.074)]
for x in(-.05,.35,.75): tube([G(x-.07,YY(101),.02),G(x-.07,YY(101),.06),G(x+.07,YY(101),.06),G(x+.07,YY(101),.02)],.009)
for x0,y0,x1,y1 in((-1.22,YY(166),-.30,YY(166)),(-.30,YY(100),-.30,YY(236)),(.97,YY(100),.97,YY(166)),(.97,YY(166),1.22,YY(166)),(-.30,YY(236),1.0,YY(236)),(-1.22,YY(224),-.62,YY(224))): tube([G(x0,y0,.001),G(x1,y1,.001)],.0055,'cord')
for x,y in((.70,YY(178)),(.98,YY(200)),(1.10,YY(130)),(-.42,YY(150))): cyl(G(x,y,0),(0,0,1),.05,.03,n=20); cyl(G(x,y,.03),(0,0,1),.028,.014,'steel',n=6,ch=.003); gbox(x+.07,y,.012,(.05,.03,.02),bev=.004)
for i in range(7): y=YY(104)+i*.105; cyl(G(-.335,y,.001),(0,0,1),.011,.010,'steel',n=6,ch=.002); cyl(G(.998,y,.001),(0,0,1),.011,.010,'steel',n=6,ch=.002)
rope([G(-.36,YY(84),.02),G(-.42,YY(110),.02),G(-.38,YY(140),.02),G(-.44,YY(170),.02)],.008)
# driver's hatch (right front) with periscope
hy=YY(192); hx=XX(372)
gbox(hx,hy,.02,(.64,.62,.04),bev=.03); gbox(hx-.135,hy+.03,.05,(.262,.42,.03),bev=.02); gbox(hx+.135,hy+.03,.05,(.262,.42,.03),bev=.02); tube([G(hx-.08,hy,.07),G(hx-.08,hy,.10),G(hx+.08,hy,.10),G(hx+.08,hy,.07)],.009)
for dx in(-.17,.17): gbox(hx+dx,hy+.25,.05,(.06,.12,.05),bev=.012); cyl(G(hx+dx-.05,hy+.27,.075),(1,0,0),.022,.10,'steel',n=14); [cyl(G(hx+dx+q,hy+.20,.075),(0,0,1),.008,.010,'steel',n=6,ch=.001) for q in(-.016,.016)]
for i in range(9): a_=i/8; [cyl(G(hx+q*.295,hy-.27+a_*.54,.04),(0,0,1),.009,.009,'steel',n=6,ch=.001) for q in(-1,1)]
gbox(hx,hy+.03,.068,(.012,.40,.012),'cord',.003); gbox(hx-.135,hy+.03,.072,(.20,.34,.012),bev=.006); gbox(hx+.135,hy+.03,.072,(.20,.34,.012),bev=.006); gbox(hx,hy-.24,.137,(.24,.07,.012),bev=.004); [cyl(G(hx+q,hy-.24,.13),(0,0,1),.010,.016,'steel',n=6,ch=.002) for q in(-.125,.125)]
gbox(hx,hy-.24,.07,(.30,.10,.12),bev=.012); gbox(hx,hy-.292,.08,(.24,.006,.06),'glass',0)
gbox(XX(332),YY(250),.02,(.42,.60,.035),bev=.015); [gbox(XX(332)+dx,YY(224),.045,(.05,.08,.04),bev=.01) for dx in(-.12,.12)]
cyl(G(XX(362),YY(247),0),(0,0,1),.13,.05); cyl(G(XX(385),YY(222),0),(0,0,1),.06,.05); cyl(G(XX(380),YY(262),0),(0,0,1),.05,.04)
# spare track links on the right of the glacis: open cast frames with pin lugs, rubber pads and a guide horn, held by a bar and wing nuts
def link(x,y,h,mat):
    L_=.32; W_=.118
    for k in(-1,1):
        gbox(x+k*(W_/2-.012),y,h,(.024,.27,.046),mat,.006)
        for q in(-1,0,1): cyl(G(x-W_/2-.006+(q+1)*.043,y+k*.145,h),(1,0,0),.024,.034,mat,n=14)
        cyl(G(x-W_/2-.018,y+k*.145,h),(1,0,0),.011,W_+.044,'steel',n=8)
        gbox(x,y+k*.075,h+.008,(W_-.05,.105,.040),'rubber',.008)
    gbox(x,y,h+.004,(W_-.03,.034,.05),mat,.006); prism([(-.045,0),(.045,0),(.018,.062),(-.018,.062)],-.012,.012,mat,.005); o=COL[CUR][-1]; o.location=G(x,y,h+.022); o.rotation_euler=(sl,0,0)
for i in range(6): link(-1.085+i*.137,YY(121),.045,'spare')
tube([G(-1.17,YY(121),.022),G(-1.17,YY(121),.118),G(-.32,YY(121),.118),G(-.32,YY(121),.022)],.0085,'steel')
for x in(-1.17,-.32): cyl(G(x,YY(121),.118),(0,0,1),.020,.018,'steel',n=6,ch=.003); gbox(x,YY(121),.148,(.055,.010,.020),'steel',.004); gbox(x,YY(121),.012,(.05,.09,.018),bev=.004)
# travel lock folded forward on the deck: braced frame, hinge lugs, and the split clamp that grips the barrel
TLX=XX(425); ya,yb=YY(228),YY(176)
for q in(-1,1):
    tube([(TLX+q*.135,ya,ZD+.075),(TLX+q*.085,yb+.10,dz(yb+.10)+.095)],.024); box((TLX+q*.135,ya+.02,ZD+.045),(.034,.11,.10),bev=.010); cyl((TLX+q*.135-.034,ya+.01,ZD+.072),(1,0,0),.026,.068,'steel',n=16); weld([(TLX+q*.115,ya+.08,ZD+.005),(TLX+q*.155,ya+.08,ZD+.005)])
tube([(TLX-.115,(ya+yb)/2+.05,dz((ya+yb)/2)+.085),(TLX+.115,(ya+yb)/2+.05,dz((ya+yb)/2)+.085)],.017); tube([(TLX-.13,ya-.05,ZD+.08),(TLX+.10,(ya+yb)/2+.06,dz((ya+yb)/2)+.09)],.010); cyl((TLX-.18,ya+.01,ZD+.072),(1,0,0),.020,.36,'steel',n=14)
cl=G(TLX,yb,.085)
for rr,tt in((.125,.030),): 
    vs_=[];ff_=[]; nn=28
    for h_ in(-tt,tt):
        for q in(rr,rr-.028):
            for i in range(nn): a=2*math.pi*i/nn; vs_.append((q*math.cos(a),q*math.sin(a),h_))
    for i in range(nn): k=(i+1)%nn; ff_+=[(i,k,2*nn+k,2*nn+i),(nn+i,3*nn+i,3*nn+k,nn+k),(i,nn+i,nn+k,k),(2*nn+i,2*nn+k,3*nn+k,3*nn+i)]
    o=mesh(vs_,ff_,'paint',.004); o.location=cl; o.rotation_euler=(sl,0,0)
for q in(-1,1): gbox(TLX+q*.142,yb,.085,(.045,.05,.058),bev=.006); cyl(G(TLX+q*.142,yb-.035,.085),(0,1,0),.011,.07,'steel',n=8); gbox(TLX+q*.045,yb+.118,.09,(.03,.04,.05),bev=.006)
# aiming poles across the nose
for k,(dy,z) in enumerate(((-.05,1.23),(-.11,1.17))):
    y=F+dy; lathe((-1.27,y,z),(1,0,0),[(0,.022),(2.0,.022),(2.01,.032),(2.09,.032),(2.10,.024),(2.42,.024),(2.60,.003)])
for x in(-1.2,1.12):
    c0=(F-.075,1.205); pr=[(c0[0]+.125*math.cos(a_),c0[1]+.125*math.sin(a_)) for a_ in[math.radians(q) for q in range(-40,221,20)]]; prism([(F-.17,1.07),(F+.04,1.07)]+pr,x-.012,x+.012,bev=.004)
    for y_,z_ in((F-.05,1.23),(F-.11,1.17)): cyl((x-.026,y_,z_),(1,0,0),.034,.052,n=20); box((x,y_-.0,z_+.036),(.05,.018,.03),'steel',.004)
    cyl((x-.02,F-.01,1.285),(1,0,0),.026,.04,'dark',n=16); [cyl((x-.018,F-.02+q,1.095),(1,0,0),.011,.036,'steel',n=6,ch=.002) for q in(-.09,.02)]
for x in(-.6,.0,.6): box((x,F-.08,1.20),(.03,.10,.13),bev=.006); [tube([(x,y_+.030*math.cos(a_),z_+.030*math.sin(a_)) for a_ in[math.radians(q) for q in range(0,360,30)]],.006,'steel',True) for y_,z_ in((F-.05,1.23),(F-.11,1.17))] if 0 else None
# lamp box, nose
prism([(-2.15,1.06),(F-.09,1.06),(F-.09,.74),(-2.2,.74)],-.55,.62,bev=.02)
LAMPS=[]; BEAC=[]
for cx in(-.25,.32):
    n=40; ring=[]
    for i in range(n):
        a=2*math.pi*i/n; ca,sa=math.cos(a),math.sin(a); ring.append((cx+.16*(1 if ca>0 else -1)*min(1,abs(ca)*1.6)*.75+.135*ca,F-.095,.90+.135*sa))
    mesh(ring,[tuple(range(n))],'dark'); tube([(x,y-.008,z) for x,y,z in ring],.012,cyc=True)
    for dx in(-.125,.125):
        lathe((cx+dx,F-.140,.90),(0,1,0),[(0,.100),(.012,.094),(.030,.075),(.042,.045),(.046,.012)],'reflector',36,cap=False)
        o=cyl((cx+dx,F-.112,.90),(0,-1,0),.016,.018,'bulb',n=16); LAMPS.append((cx+dx,o)); cyl((cx+dx,F-.137,.90),(0,-1,0),.021,.003,'reflector',n=16,ch=.001)
        for a in range(9): q=-.08+a*.02; h_=math.sqrt(max(0,.094**2-q*q)); tube([(cx+dx+q,F-.142,.90-h_),(cx+dx+q,F-.142,.90+h_)],.0028,'lamp')
        for z in(-.045,0,.045): h_=math.sqrt(.094**2-z*z); tube([(cx+dx-h_,F-.142,.90+z),(cx+dx+h_,F-.142,.90+z)],.0024,'lamp')
        lathe((cx+dx,F-.094,.90),(0,-1,0),[(0,.112),(.050,.112),(.056,.106),(.050,.099),(.0,.099)],'paint',40,cap=False)
        for a in(45,135,225,315): cyl((cx+dx+.106*math.cos(math.radians(a)),F-.150,.90+.106*math.sin(math.radians(a))),(0,-1,0),.006,.006,'steel',n=6,ch=.001)
    gy_=F-.176; gr=[(x,gy_,z) for x,y,z in ring]; tube(gr,.0095,cyc=True); [tube([ring[k],gr[k]],.008) for k in range(0,n,5)]
    ins=lambda x,z: max(0,abs(x-cx)-.12)**2+(z-.90)**2<.132**2
    for k in range(-16,17):                                    # woven wire guard, clipped to the oval frame
        x=cx+k*.0165; zz=math.sqrt(max(0,.133**2-max(0,abs(x-cx)-.12)**2)); 
        if zz>.02: tube([(x,gy_,.90-zz),(x,gy_,.90+zz)],.0022)
    for k in range(-8,9):
        z=.90+k*.0165; xx=.12+math.sqrt(max(0,.133**2-(z-.90)**2)); tube([(cx-xx,gy_-.003,z),(cx+xx,gy_-.003,z)],.0022)
for i in range(7): cyl((-.45+i*.18,F-.05,1.055),(0,0,1),.014,.03,n=6)
prism([(-2.36,.70),(-2.375,.70),(-2.24,.60),(-2.225,.60)],-.26,.44,'plate',0) if 0 else None
nr=math.radians(47.5)
box((.09,F-.085,.675),(.62,.012,.13),'plate',.004); text('TFT 433',(.09,F-.093,.675),(math.radians(90),0,0),.115)
rope([(-.55,F+.12,1.0),(-.62,F-.03,1.03),(-.60,F-.05,1.09),(-.50,F-.02,1.13)],.010); rope([(.62,F+.12,1.0),(.70,F-.02,1.02),(.67,F-.05,1.09),(.58,F-.02,1.14)],.010)
weld([(-.55,F-.088,1.06),(.62,F-.088,1.06)]); weld([(-.86,F+.02,1.05),(.86,F+.02,1.05)])
box((-.80,F+.16,dz(F+.16)+.018),(.50,.115,.01),'plate',.003,(sl,0,0)); text('TFT 433',(-.80,F+.158,dz(F+.158)+.026),(sl,0,0),.10)
# rear plate & deck fittings
box((.0,R+.0,.83),(.80,.06,.76),bev=.03); [(box((s_*.76,R+.02,1.245),(.66,.05,.36),bev=.01),[box((s_*.76,R+.05,1.245),(.70,.012,.03),bev=.003,rot=(0,t_*.49,0)) for t_ in(-1,1)]) for s_ in(-1,1)]
# bridge class disc, union flag, stencils, straps, jerry cans, tow shackles
fx_,fy,fz=.98,F-.165,1.165
box((fx_,fy,fz),(.20,.006,.12),'blue',0); 
for a in(-1,1): box((fx_,fy-.004,fz),(.225,.002,.022),'white',0,(0,a*math.atan2(.12,.20),0)); box((fx_,fy-.0055,fz),(.225,.002,.008),'red',0,(0,a*math.atan2(.12,.20),0))
box((fx_,fy-.007,fz),(.20,.002,.040),'white',0); box((fx_,fy-.007,fz),(.040,.002,.12),'white',0); box((fx_,fy-.009,fz),(.20,.002,.022),'red',0); box((fx_,fy-.009,fz),(.022,.002,.12),'red',0)
for x in(-1.22,1.22):
    bolts((x,R-.1,ZD+.0),(x,YK+.05,ZD+.0),16,.009)
    for i in range(9): y=YK-.12-i*.17; cyl(G(x,y,0),(0,0,1),.009,.010,n=6)
# ---------------- running gear
TX=1.092; TW=.3366
WH=[YY(p) for p in(179,235,285,337,387)]
def wheel(x,s,y,z,r):
    p=(x-s*.13,y,z); a=(s,0,0)
    for off in(0,.15): lathe((x+s*(off-.13),y,z),a,[(0,r-.045),(.0,r-.006),(.008,r),(.102,r),(.11,r-.006),(.11,r-.045)],'rubber',48,False); lathe((x+s*(off-.128),y,z),a,[(0,r-.045),(.0,r-.047),(.106,r-.047),(.106,r-.075),(.06,r-.10),(.055,.10),(.10,.085),(.10,.0)] if off else [(0,r-.045),(.1,r-.05)],'paint',48,bool(1-bool(off)))
    lathe((x+s*.10,y,z),a,[(0,.075),(.05,.07),(.075,.04),(.08,.004)]); 
    for i in range(8): t=i*math.pi/4; lathe((x+s*.066,y+.172*math.cos(t),z+.172*math.sin(t)),a,[(0,.034),(.018,.034),(.018,.024),(.0,.024)],'paint',16,False); cyl((x+s*.068,y+.172*math.cos(t),z+.172*math.sin(t)),a,.025,.010,'dark',14)
    lathe((x+s*-.02,y,z),a,[(0,.118),(.090,.112),(.098,.106),(.098,.05)],'paint',40,False)
    for i in range(10): t=i*math.pi/5+.2; cyl((x+s*.076,y+.092*math.cos(t),z+.092*math.sin(t)),a,.011,.014,'steel',6,.002)
    for i in range(16): t=i*math.pi/8; cyl((x+s*.074,y+(r-.062)*math.cos(t),z+(r-.062)*math.sin(t)),a,.007,.010,'paint',6,.001)
    lathe((x+s*.135,y,z),a,[(0,.062),(.028,.058),(.040,.046),(.044,.0)],'paint',28); cyl((x+s*.178,y+.026,z),a,.009,.012,'steel',6,.002)
SP,ID=(YY(120),.62,.30),(YY(444),.625,.31)
for s in(-1,1):
    x=s*TX
    for y in WH: wheel(x,s,y,.350,.3048)
    wheel(x,s,ID[0],ID[1],ID[2]-.015)
    for y in WH:                                              # suspension arms and dampers behind the wheels
        o=box((x-s*.20,y+.12,.44),(.07,.36,.10),'paint',.02,(.42,0,0)); cyl((x-s*.27,y+.27,.52),(s,0,0),.085,.10,n=20)
    for y in(WH[0],WH[-1]): cyl((x-s*.19,y+.05,.46),(0,.45,.9),.030,.42,'steel',n=16)
    for y in(YY(207),YY(361)): cyl((x-s*.1,y,.83),(s,0,0),.075,.2,'rubber'); cyl((x-s*.12,y,.83),(s,0,0),.04,.25)
    for off in(-.12,.11):
        for i in range(13): a=2*math.pi*i/13; box((x+off,SP[0]+.292*math.cos(a),SP[1]+.292*math.sin(a)),(.024,.055,.045),'paint',.010,(a,0,0))
    cyl((x-s*.13,SP[0],SP[1]),(s,0,0),.10,.27); cyl((x+s*.13,SP[0],SP[1]),(s,0,0),.065,.03)
    for off in(-.12,.11):
        c_=(x+off-.014,SP[0],SP[1]); n_=48; vv=[];ff=[]
        for dx in(0,.028):
            for rr in(.215,.272):
                for i in range(n_): a=2*math.pi*i/n_; vv.append((c_[0]+dx,c_[1]+rr*math.cos(a),c_[2]+rr*math.sin(a)))
        for i in range(n_):
            k=(i+1)%n_; ff+=[(i,k,n_+k,n_+i),(2*n_+i,3*n_+i,3*n_+k,2*n_+k),(i,2*n_+i,2*n_+k,k),(n_+i,n_+k,3*n_+k,3*n_+i)]
        mesh(vv,ff,'paint',.004)
        for i in range(6): a=i*math.pi/3+.3; m_=.155; box((x+off,SP[0]+m_*math.cos(a),SP[1]+m_*math.sin(a)),(.030,.14,.050),'paint',.008,(a,0,0))
        for i in range(13): a=(i+.5)*2*math.pi/13; cyl((x+off+(.014 if s*off>0 else -.02)*(1 if s>0 else 1),SP[0]+.244*math.cos(a),SP[1]+.244*math.sin(a)),(s,0,0),.012,.010,'paint',6)
    # track path: tangent hull of sprocket, wheels, idler; sagging top
    P=[]
    def arc(c,r,a0,a1,n): 
        for i in range(n+1): a=math.radians(a0+(a1-a0)*i/n); P.append((c[0]+r*math.cos(a),c[1]+r*math.sin(a)))
    P.append((WH[-1],.03)); P.append((WH[0],.03)); arc((WH[0],.350),.320,-95,-128,4); arc(SP,.305,-128,-270,16)
    P.append((YY(207),.915)); P.append(((YY(207)+YY(361))/2,.895)); P.append((YY(361),.915)); arc(ID,.32,90,-52,16); arc((WH[-1],.350),.320,-52,-85,4)
    P=[V((a,b)) for a,b in P]; P.append(P[0]); seg=[(P[i+1]-P[i]).length for i in range(len(P)-1)]; tot=sum(seg); N=round(tot/.11659); st=tot/N
    for i in range(N):
        d=i*st; k=0
        while d>seg[k]: d-=seg[k]; k+=1
        p=P[k].lerp(P[k+1],d/seg[k]); t=(P[k+1]-P[k]).normalized(); a=math.atan2(t.y,t.x); nx,nz=-t.y,t.x   # path runs clockwise: +normal points outwards
        out=V((nx,nz)) 
        cen=V((.0,.6)); 
        if out.dot(p-cen)<0: out=-out
        for dx in(-1,0,1): box((x+dx*(TW/2-.022),p.x,p.y),(.044 if dx else .050,st*.86,.040),'track',.006,(a,0,0))
        box((x,p.x,p.y),(TW-.03,st*.62,.020),'track',.004,(a,0,0))
        for q_ in(-.36,.36): q=p+t*st*q_; box((x,q.x,q.y),(TW,.016,.036),'track',.004,(a,0,0))
        for dx in(-.085,.085): q=p+out*.022; box((x+dx,q.x,q.y),(.112,st*.54,.034),'rubber',.007,(a,0,0))
        q=p+t*st*.5; cyl((x-TW/2-.014,q.x,q.y),(1,0,0),.0125,TW+.028,'steel',8)
        for m_ in range(5): cyl((x-TW/2+.006+m_*.0685,q.x,q.y),(1,0,0),.021,.050,'track',12,.003)
        for q_ in(-1,1): cyl((x+q_*(TW/2+.004),q.x,q.y),(q_,0,0),.017,.013,'track',6,.003)
        q=p-out*.045; box((x-s*.0,q.x,q.y),(.026,st*.44,.07),'track',.010,(a,0,0)); q=p-out*.020; box((x-s*.0,q.x,q.y),(.06,st*.5,.02),'track',.006,(a,0,0))
# ---------------- turret (built around world pivot, then parented)
CUR='turret'
def T(x,y,z): return (x,y+PIV,z)
Z0,Z1=ZD+.03,2.30
cyl(T(0,0,ZD),(0,0,1),.98,.05,'dark',64)
bot=[(-.64,-1.20),(.64,-1.20),(1.10,-.06),(1.12,.86),(.68,1.27),(-.68,1.27),(-1.12,.86),(-1.10,-.06),(-.90,-.76)]
top=[(-.57,-.99),(.57,-.99),(.95,-.06),(.97,.81),(.61,1.18),(-.61,1.18),(-.97,.81),(-.95,-.06),(-.80,-.74)]
loft([T(x,y,Z0) for x,y in bot],[T(x,y,Z1) for x,y in top],bev=.014)
def FP(x,h,o=0): # point on turret front plate at height fraction h, offset o outward
    n=V((0,-(Z1-Z0),-.28)).normalized(); n=V((0,-.958,.286)); return V(T(x,-1.20+.21*h,Z0+(Z1-Z0)*h))+n*o
tilt=math.atan2(.21,Z1-Z0)
def fbox(x,h,o,s,mat='paint',bev=.008): return box(FP(x,h,o),s,mat,bev,(-tilt,0,0))
# gun housing: raised rounded roof cover and bolted applique plates
GZ=1.89
prism([(PIV-1.13,1.66),(PIV-1.17,1.76),(PIV-1.15,2.03),(PIV-1.09,2.20),(PIV-.98,2.325),(PIV-.57,2.325),(PIV-.55,1.66)],-.29,.29,bev=.04)
oc_=[(-.46,.38),(-.46,.70),(-.33,.90),(.33,.90),(.46,.70),(.46,.38),(.30,.22),(.30,.06),(-.30,.06),(-.30,.22)]
loft([tuple(FP(a_,h_,-.01)) for a_,h_ in oc_],[tuple(FP(a_,h_,.022)) for a_,h_ in oc_],bev=.004)
for a_,h_ in[(-.43,.42),(-.43,.66),(-.31,.86),(.31,.86),(.43,.66),(.43,.42)]+[(-.27+.108*i,.09) for i in range(6)]: cyl(FP(a_,h_,.02),(0,-.96,.28),.012,.012,n=6)
TP=lambda u,v,k: V(T(*bot[k],Z0)).lerp(V(T(*bot[(k+1)%9],Z0)),u).lerp(V(T(*top[k],Z1)).lerp(V(T(*top[(k+1)%9],Z1)),u),v)
for k in range(9): weld([TP(0,0,k),TP(0,1,k)],.0085); weld([TP(0,1,k),TP(1,1,k)],.0065); weld([TP(0,.006,k),TP(1,.006,k)],.0065)
for a_,h_ in[(-.50+.0,.12),(-.50,.28),(.50,.12),(.50,.28),(-.54,.80),(.50,.80)]: cyl(FP(a_,h_,-.002),(0,-.96,.28),.020,.014,'steel',n=6,ch=.004)
rope([FP(.40,.98,.02),FP(.47,.86,.03),FP(.43,.60,.04),FP(.38,.40,.045),FP(.24,.28,.05)],.011); rope([FP(-.36,.98,.02),FP(-.42,.78,.035),FP(-.40,.52,.04),FP(-.27,.34,.05)],.009)
for a_,h_ in((.45,.74),(.41,.50),(-.42,.65)): fbox(a_,h_,.03,(.045,.022,.018),'steel',.003)
fbox(.50,.52,.03,(.10,.05,.13)); fbox(.50,.52,.060,(.07,.012,.09)); fbox(-.50,.42,.025,(.09,.04,.10))
for s in(-1,1): 
    # cheeks: smoke dischargers + bin
    b0,b1=V((*T(s*.64,-1.20,Z0),)),V((*T(s*.90,-.76,Z0),)); t0,t1=V(T(s*.57,-.99,Z1)),V(T(s*.80,-.74,Z1))
    def CK(u,h): return b0.lerp(b1,u).lerp(t0.lerp(t1,u),h)
    n=(b1-b0).cross(t0-b0).normalized(); n=n if n.y<0 else -n
    out=V((s*.45,-.86,.20)).normalized(); c=CK(.55,.72)+n*.02
    box(CK(.55,.68)+n*.03,(.13,.13,.17),bev=.015,rot=(0,0,s*math.radians(58))); box(CK(.55,.67)+n*.012,(.30,.03,.24),bev=.008,rot=(0,0,s*math.radians(58)))
    for a,b_ in((-.13,.09),(.13,.09),(-.13,-.09),(.13,-.09)): cyl(CK(.55,.67)+V((n.y,-n.x,0)).normalized()*a+V((0,0,b_))+n*.026,n,.010,.010,'steel',n=6,ch=.002)
    rope([CK(.55,.60)+n*.09,CK(.60,.50)+n*.06,CK(.66,.42)+n*.03,CK(.80,.30)+n*.03,CK(.9,.12)+n*.03],.009); rope([CK(.42,.62)+n*.08,CK(.30,.54)+n*.04,CK(.16,.50)+n*.03],.008)
    sd=V((n.y,-n.x,0)).normalized()
    for a,b_ in((-.10,.055),(.10,.055),(0,-.045)):
        q=c+sd*a+V((0,0,b_)); lathe(q,out,[(-.02,.030),(0,.050),(.020,.052),(.024,.050),(.13,.050),(.134,.056),(.17,.056),(.17,.043),(.03,.043)],'paint',28); cyl(q-out*.05,out,.018,.04,'steel',n=8); cyl(q+out*.05,out,.042,.13,'dark',20)
    
    bx=lambda dx,dy,dz_,sz,mt='paint',bv=.005: box(CK(.5,.30)+n*(.05+dy)+sd*dx+V((0,0,dz_)),sz,mt,bv,(0,0,s*math.radians(58)))
    bx(0,0,0,(.24,.10,.24),bv=.012); bx(0,.052,.0,(.19,.012,.19)); bx(0,.0,.123,(.26,.12,.012)); bx(-.06,.064,.075,(.03,.018,.05),'steel'); bx(.06,.064,.075,(.03,.018,.05),'steel'); bx(0,.064,-.03,(.09,.012,.018),'steel')
    # side rail of lugs, tie-down rungs and a stencil plate
    for i in range(6):
        y=-.0+i*.155; zq=1.70; xq=1.115-(zq-Z0)*.21; tube([T(s*xq,y-.035,zq),T(s*(xq+.045),y-.035,zq),T(s*(xq+.045),y+.035,zq),T(s*xq,y+.035,zq)],.009); box(T(s*(xq+.002),y,zq),(.012,.11,.05),bev=.004)
    for i in range(4): y=-.62+i*.13; zq=2.20; q_=TP(.15+i*.22,.82,8 if s<0 else 1); cyl(q_,(s,-.3,.1),.012,.045,'steel',n=8); cyl(q_+V((s*.04,-.012,.004)),(s,-.3,.1),.019,.010,'paint',n=12)
    # canvas stowage on the sides
    y0,y1=-.02,.84
    cv=box(T(s*1.15,(y0+y1)/2,1.98),(.25,y1-y0,.50),'canvas',.06,(0,-s*.10,0)); m=cv.modifiers.new('s','SUBSURF'); m.subdivision_type='SIMPLE'; m.levels=m.render_levels=5
    tx=bpy.data.textures.new('w','CLOUDS'); tx.noise_scale=.13; dm=cv.modifiers.new('d','DISPLACE'); dm.texture=tx; dm.strength=.055; dm.mid_level=.5
    for y in(.13,.41,.69): box(T(s*1.155,y,1.98),(.265,.03,.515),'strap',.02,(0,-s*.10,0)); box(T(s*1.285,y,2.03),(.016,.05,.045),'steel',.004,(0,-s*.10,0)); tube([T(s*1.285,y+.012,1.99),T(s*1.292,y+.02,1.90),T(s*1.286,y+.004,1.82)],.007,'strap')
    # lifting eyes
    for y in(-.62,1.0): cyl(T(s*.70-.015,y,Z1+.03),(1,0,0),.05,.03); cyl(T(s*.70-.017,y,Z1+.045),(1,0,0),.022,.034,'dark')
# side locker, grips
a_,b_=V(T(-1.0,-.46,1.90)),V(T(-1.08,-.16,1.90)); lathe(a_,b_-a_,[(0,.02),(.03,.055),(.27,.055),(.31,.02),(.35,.02)]); cyl(a_.lerp(b_,.45),b_-a_,.061,.03,'strap')   # extinguisher, right cheek
[cyl(a_.lerp(b_,q),b_-a_,.060,.018,'steel') for q in(.12,.78)]; box(a_.lerp(b_,.45)+V((.055,0,0)),(.06,.26,.10),bev=.006,rot=(0,0,math.radians(-15))); cyl(a_-(b_-a_)*.12,b_-a_,.022,.05,'steel',n=12); rope([a_+V((-.02,-.03,.02)),a_+V((-.05,.06,.09)),a_+V((-.02,.16,.08))],.008)
lk=math.radians(68); box(T(.965,-.34,2.02),(.38,.13,.44),bev=.015,rot=(.18,0,lk)); box(T(.972,-.337,2.02),(.03,.142,.452),'strap',.003,(.18,0,lk))
a_,b_=V(T(.98,-.56,1.71)),V(T(1.10,-.24,1.71)); lathe(a_,b_-a_,[(0,.02),(.03,.05),(.27,.05),(.31,.02),(.34,.02)])
# cable reel at the left rear corner, bin at the right rear corner
ax=V((.55,.83,0)).normalized(); p=V(T(.80,1.05,1.90)); lathe(p,ax,[(0,.06),(.02,.06),(.02,.25),(.045,.25),(.045,.16),(.19,.16),(.19,.25),(.215,.25),(.215,.05),(.24,.05)]); cyl(p+ax*.05,ax,.20,.135,'dark')
for i in range(6): 
    a=i*math.pi/3; e1=V((0,0,1)); e2=ax.cross(e1); q=p+ax*.217+(e1*math.cos(a)+e2*math.sin(a))*.15; cyl(q,ax,.045,.004,'dark',16)
box(T(-.95,1.16,2.14),(.44,.20,.50),bev=.02,rot=(0,0,math.radians(40))); box(T(.25,1.24,1.78),(.46,.03,.32),bev=.012,rot=(.13,0,0)); [cyl(T(.02,1.262,z),(1,0,0),.018,.10) for z in(1.67,1.89)]; box(T(-.32,1.235,1.80),(.34,.025,.20),bev=.008,rot=(.13,0,0))
# roof
rz=Z1
cx,cy=XX(358),.51
cyl(T(cx,cy,rz-.02),(0,0,1),.40,.05,n=56); cyl(T(cx,cy,rz+.02),(0,0,1),.355,.10,n=56)
for a_,w_ in((-.62,.20),(0,.34),(.62,.20)): box(T(cx+.345*math.sin(a_),cy-.345*math.cos(a_),rz+.065),(w_,.10,.12),bev=.012,rot=(0,0,a_))
box(T(cx,cy-.398,rz+.07),(.27,.006,.065),'glass',0)
lathe(T(cx,cy,rz+.11),(0,0,1),[(0,.275),(.02,.275),(.035,.25),(.04,.0)],n=48)
for dx in(-.13,.13): tube([T(cx+dx,cy-.12,rz+.15),T(cx+dx,cy-.12,rz+.175),T(cx+dx,cy+.30,rz+.165),T(cx+dx,cy+.36,rz+.08)],.016); cyl(T(cx+dx-.04,cy+.36,rz+.07),(1,0,0),.026,.08)
tube([T(cx-.13,cy-.12,rz+.175),T(cx+.13,cy-.12,rz+.175)],.012)
# cupola spotlight
sx,sy=cx+.02,cy-.42
cyl(T(sx,sy,rz+.02),(0,0,1),.045,.06); cyl(T(sx,sy,rz+.08),(0,0,1),.024,.12); box(T(sx,sy+.02,rz+.22),(.05,.16,.05),bev=.006); [box(T(sx+d_,sy-.04,rz+.27),(.012,.13,.10),bev=.003) for d_ in(-.035,.035)]; box(T(sx-.09,sy+.03,rz+.25),(.10,.14,.13),bev=.008); tube([T(sx,sy+.10,rz+.22),T(sx,sy+.20,rz+.17)],.012)
# sight drum (right front) and loader's twin hatch (left)
cyl(T(XX(357),-.345,rz-.03),(0,0,1),.20,.16,n=48); cyl(T(XX(357),-.345,rz+.13),(0,0,1),.17,.03,n=48); cyl(T(XX(357),-.345,rz+.16),(0,0,1),.05,.025)
lx,ly=.55,.47
oc=[(-.16,-.33),(.16,-.33),(.29,-.18),(.29,.20),(.19,.30),(-.19,.30),(-.29,.20),(-.29,-.18)]
loft([T(lx+a_,ly+b_,rz-.01) for a_,b_ in oc],[T(lx+a_,ly+b_,rz+.035) for a_,b_ in oc],bev=.01)
for dx in(-.14,.14): tube([T(lx+dx,ly-.16,rz+.04),T(lx+dx,ly-.16,rz+.07),T(lx+dx,ly+.24,rz+.07),T(lx+dx,ly+.32,rz+.03)],.016); cyl(T(lx+dx-.04,ly+.32,rz+.02),(1,0,0),.026,.08)
tube([T(lx-.14,ly-.16,rz+.07),T(lx+.14,ly-.16,rz+.07)],.012)
for i in range(14): a=i*2*math.pi/14; cyl(T(cx+.378*math.cos(a),cy+.378*math.sin(a),rz+.028),(0,0,1),.012,.012,'steel',n=6,ch=.002)
for i in range(10): a=i*2*math.pi/10; cyl(T(XX(357)+.185*math.cos(a),-.345+.185*math.sin(a),rz+.125),(0,0,1),.010,.014,'steel',n=6,ch=.002)
for a_ in(-1.9,1.9,2.6,-2.6): box(T(cx+.345*math.sin(a_),cy-.345*math.cos(a_),rz+.065),(.16,.09,.10),bev=.012,rot=(0,0,a_)); box(T(cx+.392*math.sin(a_),cy-.392*math.cos(a_),rz+.07),(.12,.006,.05),'glass',0,rot=(0,0,a_))
for a_,b_ in oc: cyl(T(lx+a_*.9,ly+b_*.9,rz+.035),(0,0,1),.011,.010,'steel',n=6,ch=.002)
box(T(lx,ly,rz+.038),(.012,.58,.008),'cord',0); box(T(lx,ly-.42,rz+.05),(.22,.10,.10),bev=.012); box(T(lx,ly-.474,rz+.06),(.16,.006,.05),'glass',0)
rope([T(cx+.02,cy-.30,rz+.12),T(cx+.12,cy-.52,rz+.02),T(cx+.30,cy-.60,rz+.012),T(.30,-.30,rz+.012),T(.44,-.60,rz+.02)],.008)
for x_,y_ in((-.62,.98),(.62,.98),(.0,.92)): tube([T(x_-.09,y_,rz),T(x_-.09,y_,rz+.05),T(x_+.09,y_,rz+.05),T(x_+.09,y_,rz)],.010)
# roof clutter: periscopes, seam welds, grab rails, stencil
# vent, aerial bases, weld seams, net roll
lathe(T(-.01,.22,rz),(0,0,1),[(0,.065),(.025,.065),(.04,.04),(.045,0)])
for ax_,ay in((.47,-.64),):
    lathe(T(ax_,ay,rz-.03),(0,0,1),[(0,.06),(.05,.06),(.06,.04),(.09,.04),(.10,.055),(.13,.055),(.14,.03),(.18,.02)]); tube([T(ax_,ay,rz+.12),T(ax_+.01,ay+.03,rz+.9),T(ax_+.03,ay+.10,rz+1.75)],.0045,'dark'); AER.append(COL['turret'][-1])
box(T(.0,.11,rz+.002),(1.86,.012,.008),bev=.002); bolts(T(-.25,-.94,rz+.028),T(.25,-.94,rz+.028),6); bolts(T(-.25,-.61,rz+.028),T(.25,-.61,rz+.028),6); [bolts(T(x_,-.92,rz+.028),T(x_,-.63,rz+.028),4) for x_ in(-.26,.26)]
# ---- gun: (world Y of drawing)
def gy(p): return YY(p)
g=lambda y0,prof,mat='paint',n=56: lathe((0,y0,GZ),(0,-1,0),prof,mat,n)
g(PIV-1.0,[(0,.22),(.24,.22),(.29,.18),(.33,.18)]); g(PIV-1.27,[(0,.145),(.10,.145),(.12,.115),(.2,.115)])
for i in range(12): a=i*math.pi/6; cyl((.198*math.cos(a),PIV-1.235,GZ+.198*math.sin(a)),(0,-1,0),.013,.016,'steel',n=6,ch=.003)
for i in range(8): a=i*math.pi/4+.2; cyl((.130*math.cos(a),PIV-1.368,GZ+.130*math.sin(a)),(0,-1,0),.009,.012,'steel',n=6,ch=.002)
L=lambda p:gy(285)-gy(p)
for p_ in(192.5,161.5):
    for q in(-1,1): box((q*.146,gy(p_),GZ),(.035,.055,.075),bev=.008); cyl((q*.146,gy(p_),GZ-.05),(0,0,1),.010,.10,'steel',n=6,ch=.002)
for p_ in(255,225,150,128): lathe((0,gy(p_),GZ),(0,-1,0),[(0,.1085 if p_>200 else .089),(.010,.1125 if p_>200 else .092),(.024,.1125 if p_>200 else .092),(.034,.1085 if p_>200 else .089)],'paint',48,False)
rope([(.09,gy(286),GZ+.10),(.10,gy(262),GZ+.075),(.115,gy(230),GZ+.03),(.145,gy(196),GZ+.05)],.008)
g(gy(285),[(0,.108),(L(200),.108),(L(196),.108),(L(195.8),.138),(L(190),.138),(L(189),.124),(L(166),.124),(L(165),.142),(L(158.5),.142),(L(158),.088),(L(110),.084),(L(78),.080)])
# double baffle brake: collar, baffles joined by top/bottom webs, bore
b0=gy(80); 
g(b0,[(0,.094),(.02,.106),(.15,.112),(.19,.135),(.215,.135)],'mbrake'); g(b0-.36,[(0,.140),(.075,.140)],'mbrake'); g(b0-.54,[(0,.140),(.075,.140),(.09,.125),(.09,.062),(.02,.062)],'mbrake')
for z in(-1,1):
    v0=[];n=10
    for y in(b0-.20,b0-.56):
        for rr in(.139,.092):
            for i in range(n+1): a=math.radians(90*z-31+62*i/n); v0.append((rr*math.cos(a),y,GZ+rr*math.sin(a)))
    m=n+1; f=[]
    for i in range(n): f+=[(i,i+1,2*m+i+1,2*m+i),(m+i,3*m+i,3*m+i+1,m+i+1),(i,m+i,m+i+1,i+1),(2*m+i,2*m+i+1,3*m+i+1,3*m+i)]
    f+=[(0,2*m,3*m,m),(n,m+n,3*m+n,2*m+n)]; mesh(v0,f,'mbrake',.004)
for i in range(10): a=i*math.pi/5; cyl((.118*math.cos(a),b0-.17,GZ+.118*math.sin(a)),(math.cos(a),0,math.sin(a)),.009,.010,'steel',n=6,ch=.001)
for y_ in(b0-.217,b0-.437): cyl((0,y_,GZ),(0,-1,0),.128,.004,'rust',n=40,ch=.001)
cyl((0,b0-.21,GZ),(0,-1,0),.055,.32,'dark'); cyl((0,b0-.55,GZ),(0,-1,0),.0615,.082,'dark')
# pivot
PV=bpy.data.objects.new('pivot',None); bpy.context.collection.objects.link(PV); PV.location=(0,PIV,0); bpy.context.view_layer.update()
for o in COL['turret']: o.parent=PV; o.matrix_parent_inverse=PV.matrix_world.inverted()
def finish(name):
    m=weathered('P_'+name,**FIN[name])
    for o in COL['hull']+COL['turret']:
        if o.data.materials[0] is PAINT or o.get('p'): o['p']=1; o.data.materials[0]=m
    def base(k,c): m_=MATS[k]; x=m_.node_tree.nodes[m_['base']]; next(q for q in x.inputs if q.type=='RGBA').default_value=lin(c)
    base('track',{'mud':'#4a3823','fresh':'#2c2b29','primer':'#2c2b29','orange':'#262524','clean':'#3f372c'}[name]); og=name=='orange'
    base('spare','#c9ccc8' if og else '#33312d')
    for k_,c0,c1 in(('canvas','#6c6547','#a48d63'),('net','#3d4a26','#84744e')):   # on the orange tank the stowage is sand canvas: olive read as left over from the green one
        next(n for n in MATS[k_].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin(c1 if og else c0)
    next(n for n in MATS['mbrake'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=lin('#d3d6d2' if og else '#1d1e1d')
