"""Photo-style lane tiles, 3.5 m wide x 7 m long, seamless vertically."""
import sys
from render import *
rnd=random.Random(3); O='/home/user/tanksforthat-website/work/gr/'; os.makedirs(O,exist_ok=True)
for k in COL:
    for o in COL[k]: o.hide_render=True
kind=sys.argv[1]; WX,LY=3.5,7.0
cam.type='ORTHO'; cam.ortho_scale=LY; CAM.location=(0,0,20); CAM.rotation_euler=(0,0,0); SUN.rotation_euler=(math.radians(-42),math.radians(-38),0); SUN.data.energy=3.6; bg.inputs[1].default_value=.7
m=bpy.data.materials.new('g'); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; L=t.links.new; bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); MATS['g']=m
geo=N('ShaderNodeNewGeometry'); sep=N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sep.inputs[0])
def M(op,a,c=0,d=None):
    x=N('ShaderNodeMath'); x.operation=op
    for s,v in zip(x.inputs,(a,c) if d is None else(a,c,d)):
        if hasattr(v,'links'): L(v,s)
        else: s.default_value=v
    return x.outputs[0]
ang=M('MULTIPLY',sep.outputs[1],2*math.pi/LY); Rr=LY/2/math.pi; cb=N('ShaderNodeCombineXYZ'); L(sep.outputs[0],cb.inputs[0]); L(M('MULTIPLY',M('COSINE',ang),Rr),cb.inputs[1]); L(M('MULTIPLY',M('SINE',ang),Rr),cb.inputs[2])
def ns(sc,d=8,r=.6,typ='ShaderNodeTexNoise'):
    n=N(typ); n.inputs['Scale'].default_value=sc; L(cb.outputs[0],n.inputs['Vector'])
    if typ=='ShaderNodeTexNoise': n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r
    return n.outputs[0]
def ramp(src,*st):
    r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(st): e.new(.5)
    for q,(p,c) in zip(e,st): q.position=p; q.color=lin(c)
    L(src,r.inputs[0]); return r.outputs[0]
def rmp(s,a,z,lo=0,hi=1):
    r=N('ShaderNodeMapRange'); r.clamp=True; [setattr(r.inputs[i+1],'default_value',v) for i,v in enumerate((a,z,lo,hi))]; L(s,r.inputs[0]); return r.outputs[0]
def mixc(f,a,c):
    x=N('ShaderNodeMix'); x.data_type='RGBA'; i=[s for s in x.inputs if s.type=='RGBA']; L(f,x.inputs[0]) if hasattr(f,'links') else setattr(x.inputs[0],'default_value',f)
    for s,v in zip(i,(a,c)): L(v,s) if hasattr(v,'links') else setattr(s,'default_value',v)
    return next(o for o in x.outputs if o.type=='RGBA')
def bump(h,st,dist,prev=None):
    q=N('ShaderNodeBump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=dist; L(h,q.inputs['Height']); prev and L(prev,q.inputs['Normal']); return q.outputs[0]
G=mesh([(-4,-9,0),(4,-9,0),(4,9,0),(-4,9,0)],[(0,1,2,3)],'g')
def wrap(fn,y,r=.35):
    fn(y); 
    if y>LY/2-r: fn(y-LY)
    if y<-LY/2+r: fn(y+LY)
def many(count,make,mat):
    vs=[];fs=[]
    for _ in range(count):
        x,y=rnd.uniform(-1.8,1.8),rnd.uniform(-LY/2,LY/2); v,f=make(x)
        def add(yy): k=len(vs); vs.extend([(a+x,b_+yy,c) for a,b_,c in v]); fs.extend([tuple(i+k for i in q) for q in f])
        wrap(add,y)
    return mesh(vs,fs,mat)
def stone(lo,hi):
    def mk(x):
        s=lo+(hi-lo)*rnd.random()**4; v=[];n=7
        for zz,k in((-.1,1.0),(.35,.95),(.62,.55)):
            for i in range(n): a=i*2*math.pi/n+zz; v.append((s*k*math.cos(a)*rnd.uniform(.8,1.15),s*k*math.sin(a)*rnd.uniform(.7,1.05),s*zz))
        f=[(i+j*n,(i+1)%n+j*n,(i+1)%n+(j+1)*n,i+(j+1)*n) for j in(0,1) for i in range(n)]+[tuple(range(2*n,3*n))]; return v,f
    return mk
def tarmac():
    base=ramp(ns(170,3,.7),(.30,'#26272a'),(.52,'#3d3e41'),(.70,'#6d6c69')); w=ramp(ns(.8,6,.6),(.35,'#8a8a8a'),(.7,'#ffffff'))
    x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; i=[s for s in x.inputs if s.type=='RGBA']; L(base,i[0]); L(w,i[1]); c=next(o for o in x.outputs if o.type=='RGBA')
    # polished wheel paths and an oil streak
    c=mixc(M('MULTIPLY',rmp(M('ABSOLUTE',sep.outputs[0]),.05,.4,1,0),rmp(ns(1.3),.45,.7,0,.6)),c,lin('#17171a')); L(rmp(ns(90,3),.3,.7,.55,.95),bs.inputs['Roughness']); L(bump(ns(120,4,.7),.55,.012),bs.inputs['Normal']); return c
def paintline(c,mask,col): return mixc(M('MULTIPLY',mask,rmp(ns(26,7,.7),.36,.50,.15,.95)),c,lin(col))
def band(x0,x1): return M('MULTIPLY',M('GREATER_THAN',sep.outputs[0],x0),M('LESS_THAN',sep.outputs[0],x1))
def bandy(y0,y1): return M('MULTIPLY',M('GREATER_THAN',sep.outputs[1],y0),M('LESS_THAN',sep.outputs[1],y1))
if kind=='mud':
    h=ns(2.4,11,.62); L(ramp(h,(.30,'#1d130b'),(.48,'#3c2917'),(.66,'#6a4c2e'),(.8,'#8a6a45')),bs.inputs['Base Color']); L(rmp(h,.36,.47,.10,.9),bs.inputs['Roughness']); L(bump(ns(30,8,.7),.5,.02,bump(h,1,.35)),bs.inputs['Normal'])
    simple('st','#5e4c38',.85); simple('st2','#3a2b1c',.9); simple('st3','#7f7466',.8); many(900,stone(.006,.06),'st'); many(2200,stone(.006,.05),'st2'); many(260,stone(.008,.07),'st3'); many(260,lambda x:(lambda a,l:([(0,0,.004),(.003*math.sin(a),-.003*math.cos(a),.012),(l*math.cos(a),l*math.sin(a),.01)],[(0,1,2)]))(rnd.random()*6.3,rnd.uniform(.05,.2)),'wood')
if kind=='grass':
    L(ramp(ns(5,8),(.3,'#1d160b'),(.6,'#3c3319')),bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.95
    for q,col in enumerate(('#2f4417','#41591f','#557029','#74823a','#8d8648')):
        simple(f'gr{q}',col,.6)
        def blade(x):
            a=rnd.random()*6.3; l=rnd.uniform(.05,.15); w=.0045; c,s=math.cos(a),math.sin(a); z=rnd.uniform(.03,.085); return [(-s*w,c*w,0),(s*w,-c*w,0),(c*l*.55+s*w*.8,s*l*.55-c*w*.8,z),(c*l*.55-s*w*.8,s*l*.55+c*w*.8,z),(c*l,s*l,z*.75)],[(0,1,2,3),(3,2,4)]
        many([17000,22000,17000,6000,2200][q],blade,f'gr{q}')
if kind=='cobbles':
    L(ramp(ns(40),(.3,'#1c1a16'),(.7,'#48433a')),bs.inputs['Base Color']); 
    cm=weathered('cb','#77736b',.62,.5,0,0,fade=.7); MATS['cb']=cm; cn=weathered('cb2','#5f5e5c',.55,.5,0,0,fade=.7); MATS['cb2']=cn; co=weathered('cb3','#857a69',.65,.5,0,0,fade=.6); MATS['cb3']=co
    row=.14; n=int(LY/row)
    for j in range(n):
        y=-LY/2+(j+.5)*row; x=-1.9+rnd.random()*.1
        while x<1.9:
            w=rnd.uniform(.17,.25); 
            def put(yy,s=(rnd.uniform(-.004,.004),rnd.uniform(-.06,.06),rnd.uniform(-.05,.05),rnd.uniform(-.03,.03),rnd.uniform(.0,.018),rnd.choice(('cb','cb','cb2','cb3')))): o=box((x+w/2,yy+s[0],.02+s[4]),(w-.014,row-.013,.12),s[5],.026,s[1:4]); o.modifiers['b'].segments=3
            wrap(put,y,.1); x+=w
    for q,col in enumerate(('#f2a8bd','#f4e9d2','#ffffff','#e9cf87','#a9cfe4')):
        simple(f'pt{q}',col,.7); many(75,lambda x:(lambda a:([(.016*math.cos(a+i*1.05)*(1 if i%3 else .7),.011*math.sin(a+i*1.05),.105+.004*math.sin(i*2)) for i in range(6)],[tuple(range(6))]))(rnd.random()*6.3),f'pt{q}')
if kind=='road':
    c=tarmac(); 
    for s in(-1,1): c=paintline(c,band(s*1.60-.035,s*1.60+.035),'#cf9a1c'); c=paintline(c,band(s*1.47-.035,s*1.47+.035),'#cf9a1c')
    for y in(-1.75,1.75): c=paintline(c,M('MULTIPLY',band(-.05,.05),bandy(y-.95,y+.95)),'#d6d4cb')
    L(c,bs.inputs['Base Color']); simple('gv','#77736b',.85); many(420,stone(.004,.014),'gv')
if kind=='street':
    c=tarmac(); c=paintline(c,M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',M('ABSOLUTE',sep.outputs[0]),1.12)),.03),'#cfcdc4')
    for i in range(5): c=paintline(c,M('MULTIPLY',band(-1.0+i*.42,-.76+i*.42),bandy(-2.9,-1.3)),'#dcdad2')
    L(c,bs.inputs['Base Color']); pv=weathered('pv','#8b867b',.8,.6,0,0,fade=.6); MATS['pv']=pv; kb=weathered('kb','#9a968c',.75,.6,0,0,fade=.5); MATS['kb']=kb
    for s in(-1,1):
        for j in range(12): 
            y=-LY/2+(j+.5)*LY/12; box((s*1.56,y,.05),(.42,LY/12-.012,.12),'pv',.008,(0,0,0)); 
        for j in range(8): box((s*1.27,-LY/2+(j+.5)*LY/8,.055),(.13,LY/8-.010,.13),'kb',.02)
    simple('gv','#77736b',.85); many(260,stone(.004,.012),'gv')
if kind=='workshop':
    c=ramp(ns(1.3,9,.65),(.3,'#4a4a48'),(.5,'#6c6c69'),(.72,'#8a8984')); c=mixc(rmp(ns(2.1,5),.60,.70,0,.75),c,lin('#1b1a18')); 
    saw=M('LESS_THAN',M('FRACT',M('MULTIPLY',M('ADD',sep.outputs[1],sep.outputs[0]),2)),.5); 
    for s in(-1,1): k=band(s*1.60-.13,s*1.60+.13); c=paintline(c,k,'#cf9a1c'); c=paintline(c,M('MULTIPLY',k,saw),'#19191a')
    c=mixc(M('LESS_THAN',M('ABSOLUTE',sep.outputs[1]),.008),c,lin('#111111')); L(c,bs.inputs['Base Color']); L(rmp(ns(1.7,7),.35,.65,.22,.6),bs.inputs['Roughness']); L(bump(ns(50,5),.12,.01),bs.inputs['Normal'])
shot(O+kind+'.png',704,1408,40)
