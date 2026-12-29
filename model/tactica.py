"""Tactica (the owner's Zombie Response Vehicle) for the overhead sprite. Laid out from the owner's photo, front-left view: the stations
are metres aft of the bumper face, x = Y(x), taken with the wheels as the yardstick. Front is -Y, vehicle right is -X.
Not visible in the photo, so inferred: the bonnet top and roof top (kept plain), the right-hand side (mirrors the left) and the body
width. The whip aerial and the number plate are left off on purpose."""
import bpy, math, os, random
from mathutils import Matrix
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'abbot.py')).read()
exec(_src[:_src.index('# ---------------- hull')])
random.seed(5)
Y=lambda x: x-2.75
BOX=(-1.4,1.4,-3.35,2.75); PIVT=Y(3.72)
def paint(name,col,**k):
    d=dict(rough=.42,dust=.5,mud=0,wear=.3,wearcol='#6a6d70',fade=.2,chip=.2,top=.20,streak=.25); d.update(k); MATS[name]=weathered(name,col,**d); return MATS[name]
paint('k','#34373a'); paint('k2','#26282b',top=.14); paint('k3','#43474a',top=.12,wear=.45); paint('tread','#2c2f31',rough=.5,wear=.6,top=.3); paint('kb','#50555a',top=.10,wear=.4)
simple('tube','#17191b',.38,.2); simple('mesh','#4b4f52',.45,.5); simple('hole','#050606',.95); simple('zinc','#9aa0a2',.4,.8); simple('winch','#5f7078',.45,.5); simple('rope','#8c8f8c',.6,.5)
simple('blood','#a3221b',.6); simple('tape','#8e2b28',.7); simple('screen','#3d5f5c',.08); simple('bluel','#3f74c8',.12); simple('camo','#6d6a4c',.95); simple('camo2','#4a4a33',.95); simple('camo3','#8a7c5a',.95); simple('seat','#2b2621',.8)

ZR=2.30; ZB=1.50; WZ=1.24
# ---------------- body: rear hull with a waist line and sides that lean in, screen raked back to the roof
SEC=lambda y,zt,w,ws: [(-1.00,y,.72),(1.00,y,.72),(1.05,y,1.34),(w+.09,y,zt-.10),(ws,y,zt),(-ws,y,zt),(-w-.09,y,zt-.10),(-1.05,y,1.34)]
loft(SEC(Y(2.02),ZR,.82,.80),SEC(Y(5.24),ZR-.02,.82,.80),'k',.018)
loft(SEC(Y(1.70),ZB+.02,.93,.93),SEC(Y(2.02),ZR,.82,.80),'k',.010)
box((0,Y(5.24),.95),(1.9,.16,.5),'k2',.02,(-.35,0,0))
sl_=math.atan2(ZR-ZB-.02,.32)                                                                      # screen glass, wipers
box((0,Y(1.845),1.90),(1.52,.70,.012),'screen',.002,(sl_,0,0))
for s in(-1,0,1): tube([(s*.45+.10,Y(1.66),ZB+.05),(s*.45-.02,Y(1.74),ZB+.20),(s*.45-.16,Y(1.79),ZB+.40)],.010,'tube')
# bonnet: crease along the wing, sloping shoulder, plain top
bon=lambda y,z,t: [(-1.03,y,.72),(1.03,y,.72),(1.04,y,WZ),(t,y,z),(-t,y,z),(-1.04,y,WZ)]
loft(bon(Y(.26),1.40,.60),bon(Y(1.74),ZB+.02,.72),'k',.014)
box((0,Y(.20),1.05),(2.04,.14,.62),'k2',.02)
mesh([(-.56,Y(.34),1.416),(.56,Y(.34),1.416),(.67,Y(1.62),1.524),(-.67,Y(1.62),1.524)],[(0,1,2,3)],'k3')
mesh([(-.548,Y(.355),1.420),(.548,Y(.355),1.420),(.657,Y(1.605),1.527),(-.657,Y(1.605),1.527)],[(0,1,2,3)],'kb')
for s in(-1,1):
    cyl((s*.90,Y(1.42),1.375),(s*.68,-.02,.73),.075,.012,'k3',n=28)                                   # round cap on the shoulder
    for x in(.62,1.02,1.40): box((s*(.62+.075*(x-.34)),Y(x),1.45+.075*(x-.34)),(.05,.08,.03),'k3',.006)   # bonnet clips
    tube([(s*.80,Y(1.46),2.24),(s*.84,Y(1.70),ZB+.06)],.013,'tube')                                    # visor prop rods
# ---------------- front end: stepped bumper with tread plate, bull bar with lamp guards, winch, fairlead
box((0,Y(.02),.70),(2.06,.20,.34),'k2',.03); box((0,Y(.05),.885),(2.00,.24,.02),'tread',.004)
def treadplate(cx,cy,z,w,l,rot=0):
    n=int(l/.055); m=max(1,int(w/.055))
    for i in range(n):
        for j in range(m): box((cx-w/2+.0275+j*.055,cy-l/2+.0275+i*.055,z),(.040,.010,.006),'k3',0,(0,0,.785 if (i+j)%2 else -.785))
treadplate(0,Y(.05),.898,1.9,.20)
for z,x0 in((1.42,.10),(1.02,.02)): tube([(-.98,Y(x0+.06),z),(-.90,Y(x0),z),(.90,Y(x0),z),(.98,Y(x0+.06),z)],.034,'tube')
for s in(-1,1):
    tube([(s*.98,Y(.14),1.44),(s*.98,Y(.06),.92)],.034,'tube'); tube([(s*.44,Y(.10),1.44),(s*.44,Y(.02),.92)],.030,'tube')
    for i in range(9): tube([(s*(.47+.06*i),Y(.09),1.40),(s*(.47+.06*i),Y(.03),.96)],.006,'mesh')
    lathe((s*.74,Y(.16),1.16),(0,-1,0),[(0,.12),(.03,.115)],'lamp',28); box((s*1.045,Y(.62),1.10),(.03,.15,.05),'amber',.006)
tube([(-.26,Y(.10),1.42),(.10,Y(.10),1.42)],.040,'tape')
for i in range(8): box((0,Y(.13),.98+.055*i),(.80,.03,.02),'k3',.003,(.6,0,0))
box((0,Y(-.12),.80),(.72,.24,.06),'k2',.01); cyl((-.20,Y(-.12),.94),(1,0,0),.075,.34,'rope',n=28); cyl((.14,Y(-.12),.94),(1,0,0),.105,.20,'winch',n=32); cyl((-.34,Y(-.12),.94),(1,0,0),.105,.14,'winch',n=32); box((-.05,Y(-.10),1.07),(.30,.16,.10),'winch',.02)
box((-.05,Y(-.30),.88),(.38,.05,.17),'zinc',.012); cyl((-.20,Y(-.345),.90),(1,0,0),.022,.30,'zinc',n=16); tube([(-.05,Y(-.36),.88),(-.02,Y(-.41),.86),(.04,Y(-.40),.86),(.05,Y(-.35),.88)],.014,'zinc')
cyl((.40,Y(-.10),.95),(0,-1,0),.10,.08,'tube',n=32); cyl((.40,Y(-.18),.95),(0,-1,0),.09,.012,'lamp',n=32)
# ---------------- wings, wheels, arches, steps, mirrors
for s in(-1,1):
    for x,a,l in((1.22,.0,1.10),(4.40,.0,1.06)):
        cyl((s*.84,Y(x),.565),(s,0,0),.565,.27,'rubber',n=48); cyl((s*1.08,Y(x),.565),(s,0,0),.31,.03,'k2',n=32)
        prism([(Y(x-.62),.72),(Y(x-.36),1.16),(Y(x+.36),1.16),(Y(x+.62),.72),(Y(x+.55),.70),(Y(x+.32),1.10),(Y(x-.32),1.10),(Y(x-.55),.70)],min(s*1.00,s*1.155),max(s*1.00,s*1.155),'tread',.008)
        treadplate(s*1.095,Y(x),1.166,.11,.68)
        for q in(-1,1):
            for i in range(6): t=(i+.5)/6; box((s*1.095,Y(x+q*(.36+.26*t)),1.168-.44*t),(.05,.010,.008),'k3',0,(q*-1.04,0,.7 if i%2 else -.7))
        box((s*.98,Y(x+.66),.55),(.30,.02,.36),'rubber',.004)
    tube([(s*1.0,Y(2.05),.62),(s*1.17,Y(2.15),.50),(s*1.17,Y(2.78),.50),(s*1.0,Y(2.88),.62)],.022,'tube'); tube([(s*1.08,Y(2.12),.52),(s*1.08,Y(2.80),.52)],.018,'tube')
    tube([(s*.99,Y(1.90),1.62),(s*1.10,Y(1.80),1.78),(s*1.18,Y(1.80),1.80)],.014,'tube'); box((s*1.22,Y(1.82),1.80),(.23,.10,.36),'k2',.03)
    for z in(1.55,1.02): box((s*1.05,Y(1.86),z),(.06,.13,.10),'k3',.012)                               # door hinges
    tube([(s*1.0,Y(2.92),1.40),(s*1.08,Y(2.93),1.46),(s*1.05,Y(2.94),1.86),(s*.95,Y(2.93),1.92)],.013,'tube')
    for x in(3.55,4.10): box((s*.985,Y(x),1.82),(.02,.34,.32),'k3',.008,(0,-s*.18,0))
    for i in range(7): box((s*1.03,Y(3.52),1.0+.045*i),(.03,.50,.014),'k3',.002,(0,s*.5,0))
# lettering on the upper side: the vehicle's own livery, seen almost edge-on from above
def livery(s):
    cu=bpy.data.curves.new('t','FONT'); cu.body='ZOMBIE RESPONSE VEHICLE'; cu.size=.20; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.003; o=bpy.data.objects.new('t',cu); cu.materials.append(MATS['blood'])
    k=.178; n=math.hypot(1,k); ux=V((0,s,0)); uy=V((-s*k,0,1))/n; uz=V((s,0,k))/n
    o.matrix_world=Matrix.Translation(V((s*(.93+.006),Y(4.0),2.06)))@Matrix((ux,uy,uz)).transposed().to_4x4(); bpy.context.collection.objects.link(o); COL[CUR].append(o)
livery(1); livery(-1)
def hand(cx,cy,z,r,rot,k=1):
    c,s_=math.cos(rot),math.sin(rot)
    def blob(u,v,a,b,q=0):
        vs=[]; n=14
        for i in range(n): t=2*math.pi*i/n; X_=a*math.cos(t)*random.uniform(.85,1.12); Y_=b*math.sin(t)*random.uniform(.85,1.12); X_,Y_=X_*math.cos(q)-Y_*math.sin(q)+u,X_*math.sin(q)+Y_*math.cos(q)+v; vs.append((cx+r*(X_*c-Y_*s_),cy+r*(X_*s_+Y_*c),z))
        mesh(vs,[tuple(range(n))],'blood')
    blob(0,0,.42,.40)
    for i in range(4): a=math.radians(118-i*22); blob(.72*math.cos(a),.72*math.sin(a),.30,.095,a)
    blob(k*-.62,-.02,.24,.10,2.5 if k>0 else .6)
hand(.30,Y(.80),1.475,.15,2.7); hand(-.26,Y(1.18),1.508,.13,3.5,-1); hand(.70,Y(.05),.905,.12,2.9); hand(.40,Y(.06),.905,.10,3.6); hand(-.78,Y(.05),.905,.11,3.3,-1)
# ---------------- roof: hinge beam and mesh visor propped flat, seams, blue lamp, dome lamp, rear edge
box((0,Y(1.93),ZR-.01),(1.80,.10,.10),'k2',.012)
def vis(u,v): return (u*.90,Y(1.92-.48*v),ZR+.045+.05*v)
for a,b_ in(((-1,0),(-1,1)),((1,0),(1,1)),((-1,1),(1,1)),((-1,0),(1,0))): tube([vis(*a),vis(*b_)],.019,'tube')
for i in range(1,7): u=-1+2*i/7; tube([vis(u,0),vis(u,1)],.011,'tube')
for i in range(1,46): u=-1+2*i/46; tube([vis(u,0),vis(u,1)],.0042,'mesh')
for i in range(1,13): v=i/13; tube([vis(-1,v),vis(1,v)],.0042,'mesh')
def seam(x0,y0,x1,y1,w=.010): box(((x0+x1)/2,(y0+y1)/2,ZR+.001),(abs(x1-x0)+w,abs(y1-y0)+w,.004),'hole',0)
seam(-.78,Y(2.62),.78,Y(2.62)); seam(-.78,Y(4.62),.78,Y(4.62))
for x in(2.2,2.5,2.8,3.1,3.4,3.7,4.0,4.3,4.6,4.9,5.15):
    for s in(-1,1): cyl((s*.765,Y(x),ZR),(0,0,1),.012,.010,'k3',n=10,ch=.003)
box((.60,Y(2.06),ZR+.05),(.34,.13,.10),'bluel',.03); box((.60,Y(2.06),ZR+.01),(.38,.16,.03),'k2',.006)
for s in(-1,1): lathe((s*.77,Y(2.96),ZR),(0,0,1),[(0,.05),(.05,.05),(.075,.035)],'zinc',24)
def cluster(cx,cy,z,az,span=100,el=38):
    box((cx,cy,z+.03),(.17,.17,.08),'k2',.02,(0,0,az))
    for i in range(4):
        a=az+math.radians(-span/2+span*i/3); e=math.radians(el+(14 if i in(1,2) else 0)); d=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); p=V((cx,cy,z+.07))
        cyl(p,d,.047,.29,'tube',n=24); cyl(p+d*.288,d,.036,.004,'hole',n=24,ch=.001)
for s in(-1,1):
    f=lambda deg: math.radians(-90+s*deg)                                                              # degrees out from straight ahead
    cluster(s*.80,Y(.52),1.33,f(30)); cluster(s*.68,Y(2.32),ZR,f(42)); cluster(s*.70,Y(4.80),ZR,f(140),60)
# rear doors, hinges, lamps, handle
box((0,Y(5.27),1.55),(1.36,.03,1.1),'k2',.01); box((0,Y(5.30),1.55),(.012,.02,1.1),'hole',0)
for s in(-1,1):
    for z in(1.9,1.2): box((s*.72,Y(5.31),z),(.12,.06,.08),'k3',.01)
    box((s*.86,Y(5.29),1.05),(.12,.05,.20),'red',.01)
box((0,Y(5.36),.62),(1.7,.16,.10),'k2',.02); treadplate(0,Y(5.36),.674,1.5,.11)

# ---------------- gun position: ring, collar plates with lifting eyes, open lid, two-plate shield, gun wrapped in camouflage cloth
CUR='turret'; P=PIVT; ZT=ZR+.03
def arcwall(r,a0,a1,z0,z1,t,mat,n=14,slope=0):
    vs=[];
    for i in range(n+1):
        a=math.radians(a0+(a1-a0)*i/n)
        for rr,z in((r,z0),(r+t,z0),(r+t+slope,z1),(r+slope,z1)): vs.append((rr*math.cos(a),P+rr*math.sin(a),z))
    fs=[(i*4+j,i*4+(j+1)%4,i*4+4+(j+1)%4,i*4+4+j) for i in range(n) for j in range(4)]+[(0,1,2,3),tuple(n*4+j for j in range(4))]; mesh(vs,fs,mat,.004)
lathe((0,P,ZR),(0,0,1),[(0,.66),(.05,.66),(.07,.62),(.07,.47),(.01,.47)],'k2',64,cap=False); cyl((0,P,ZR+.012),(0,0,1),.47,.010,'hole',n=56,ch=.001)
box((0,P+.18,ZR+.05),(.40,.26,.05),'seat',.03); tube([(-.40,P+.18,ZR+.05),(.40,P+.18,ZR+.05)],.012,'tube')
arcwall(.56,-28,62,ZT,ZT+.48,.035,'k',slope=-.03); arcwall(.56,118,208,ZT,ZT+.48,.035,'k',slope=-.03)
for s in(-1,1):
    tube([(s*.565,P+.02,ZT+.46),(s*.565,P+.02,ZT+.60),(s*.565,P+.14,ZT+.60),(s*.565,P+.14,ZT+.46)],.013,'tube')
    for a in(-18,2,22,42): b_=math.radians(a); cyl((s*.592*math.cos(b_),P+.592*math.sin(b_),ZT+.30),(s*math.cos(b_),math.sin(b_),0),.014,.012,'k3',n=10)
box((0,P+.60,ZT+.34),(.74,.035,.62),'k3',.012,(-.16,0,0)); tube([(.30,P+.62,ZT+.40),(.34,P+.74,ZR+.03)],.010,'tube')      # lid standing open at the rear
for s in(-1,1):                                                                                       # shield plates, swept back at the outer edge
    pts=[(s*.075,-.60,0),(s*.075,-.66,.80),(s*.36,-.60,.80),(s*.56,-.44,.52),(s*.56,-.40,.14),(s*.44,-.46,0)]; q=[(x,P+y,ZT+z) for x,y,z in pts]; n_=(q[1][0]*0,.028,.012)
    mesh(q+[(x,y+n_[1],z+n_[2]) for x,y,z in q],[tuple(range(6)),tuple(range(6,12))]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],'k',.004)
    for x,y,z in((.24,-.625,.79),(.50,-.49,.62),(.56,-.40,.24)): box((s*x,P+y,ZT+z),(.08,.05,.05),'k3',.006)
    box((s*.20,P-.60,ZT+.42),(.04,.02,.26),'hole',.002)
g0=V((0,P-.30,ZT+.30)); gd=V((0,-math.cos(.46),math.sin(.46)))
prev=None
cl=[(0,.055),(.10,.075),(.22,.082),(.34,.070),(.46,.074),(.58,.060),(.70,.064),(.80,.066),(.86,.050)]
q_=gd.to_track_quat('Z','Y'); vs=[]; N_=22
for d,r in cl:
    for i in range(N_): a=2*math.pi*i/N_; rr=r*(1+.10*math.sin(3*a+d*17)+random.uniform(-.05,.05)); vs.append(g0+gd*d+q_@V((rr*math.cos(a),rr*math.sin(a),0)))
fs=[(k*N_+i,k*N_+(i+1)%N_,(k+1)*N_+(i+1)%N_,(k+1)*N_+i) for k in range(len(cl)-1) for i in range(N_)]+[tuple(range(N_))[::-1],tuple(range((len(cl)-1)*N_,len(cl)*N_))]
wrap=mesh(vs,fs,'camo',0,True)
for n in('camo2','camo3'): wrap.data.materials.append(MATS[n])
for p in wrap.data.polygons: p.material_index=random.choice((0,0,0,1,1,2))
box((0,P-.24,ZT+.26),(.10,.24,.12),'tube',.02); box((0,P-.42,ZT+.10),(.12,.10,.24),'k2',.02)
