"""Chieftain FV4201 in the bodywork it wore for Fast & Furious 6, built for the overhead sprite from the owner's drone footage.
Front is -Y, vehicle right is -X, metres, origin on the ground under the middle of the hull (hull 7.52 m, gun forward 10.795 m)."""
import bpy, math, os
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'abbot.py')).read()
exec(_src[:_src.index('# ---------------- hull')])          # shared helpers and materials only, no Abbot geometry
PIVC=-0.31                                                   # turret ring centre, ahead of mid-hull
def paint(name,col,**k):
    d=dict(rough=.8,dust=.7,mud=0,wear=.3,wearcol='#62757b',fade=.3,chip=.45,top=.5,streak=.5); d.update(k); MATS[name]=weathered(name,col,**d); return MATS[name]
def camo(m,col,amt,cell,scale,lo):
    """blocky darker patches, like the faded pattern on the film bodywork"""
    t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); src=b.inputs['Base Color'].links[0].from_socket; N=t.nodes.new; L=t.links.new
    geo=N('ShaderNodeNewGeometry'); sn=N('ShaderNodeVectorMath'); sn.operation='SNAP'; sn.inputs[1].default_value=(cell,cell,cell); L(geo.outputs['Position'],sn.inputs[0])
    nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=2; nz.inputs['Roughness'].default_value=.6; L(sn.outputs[0],nz.inputs['Vector'])
    r=N('ShaderNodeMapRange'); r.clamp=True; r.inputs[1].default_value=lo; r.inputs[2].default_value=lo+.015; r.inputs[4].default_value=amt; L(nz.outputs[0],r.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; L(r.outputs[0],x.inputs[0]); i=[q for q in x.inputs if q.type=='RGBA']; L(src,i[0]); i[1].default_value=lin(col)
    L(next(o for o in x.outputs if o.type=='RGBA'),b.inputs['Base Color']); return m
camo(camo(paint('cpaint','#5f7d87',fade=.42,top=.75,streak=.7,chip=.6,dust=.85),'#49626c',.34,.13,1.15,.565),'#7f9ca3',.26,.09,2.3,.60)
paint('cdeck','#4f5b4d',wearcol='#2f382d',chip=.9,top=.8,fade=.4)
paint('ctan','#7a6640',wearcol='#2f2416',chip=1.6,fade=.6,top=.5,streak=.3,wear=.6); paint('cpink','#93645b',wearcol='#4d2f29',chip=1,fade=.45,top=.5)
simple('cbarrel','#77868a',.62); simple('cstrap','#5d6b6e',.7); simple('ccanvas','#101010',.95); simple('cring','#8a9492',.6); simple('crust','#5b3320',.85,.15); simple('cgrille','#1b1e1b',.7,.3)

# ---------------- hull: faceted cladding over the original hull
ZD,ZC,ZB=1.50,1.22,.52; HW,DW=1.80,1.50; YR,YF,YN=3.30,-2.55,-3.86
vs=[(-DW,YR,ZD),(DW,YR,ZD),(DW,YF,ZD),(-DW,YF,ZD),            # 0-3 deck
    (-HW,YR,ZC),(HW,YR,ZC),(HW,-3.28,ZC),(-HW,-3.28,ZC),        # 4-7 chine
    (-1.46,YN,1.0),(1.46,YN,1.0),                             # 8-9 nose
    (-1.74,YR,ZB),(1.74,YR,ZB),(1.74,-3.32,ZB),(-1.74,-3.32,ZB),(-1.40,-3.80,.62),(1.40,-3.80,.62)]  # 10-15 lower edge
fs=[(0,1,2,3),(1,5,6,2),(0,3,7,4),(3,2,9,8),(2,6,9),(3,8,7),(5,11,12,6),(4,7,13,10),(8,9,15,14),(6,12,15,9),(7,8,14,13),(0,4,10,11,5,1),(10,13,14,15,12,11)]
clad=mesh(vs,fs,'cpaint',.012)
def rrect(c,w,h,r,t,mat,seg=6):
    pts=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(seg+1): a=math.radians(a0+90*i/seg); pts.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    n=len(pts); vs=[(x,y,-t/2) for x,y in pts]+[(x,y,t/2) for x,y in pts]
    fs=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=mesh(vs,fs,mat,0); o.location=c; return o
def cut(o,k):
    COL[CUR].remove(k); k.hide_render=True; k.display_type='WIRE'
    m=o.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.object=k; m.solver='EXACT'
    o.modifiers.move(len(o.modifiers)-1,0)
cut(clad,rrect((0,-2.08,1.5),1.30,1.06,.2,.5,'cpaint'))     # opening over the driver's position, ahead of the turret
cut(clad,box((0,2.80,1.55),(2.56,1.80,.44),'cpaint',0))     # engine deck left uncovered between the side boxes
# what shows through the front opening: original plate in faded red oxide, the dark of the driver's hatch
box((0,-2.08,1.315),(1.5,1.3,.03),'cpink',.004); rrect((0,-2.06,1.34),1.02,.76,.2,.02,'dark')
# deck seams
for x in(-.98,.98): box((x,-1.72,ZD+.001),(.012,1.62,.004),'dark',0)
for y in(-.9,.55): box((0,y,ZD+.001),(2*DW-.02,.012,.004),'dark',0)
for s in(-1,1):
    box((s*1.24,-2.36,ZD+.001),(.5,.012,.004),'dark',0); box((s*1.49,1.2,ZD+.001),(.012,4.0,.004),'dark',0)
    for y in(-1.9,-.3,1.3,2.9): cyl((s*1.66,y,1.34),(s*.72,0,.69),.026,.02,'crust',n=8,ch=.004)      # fixing brackets on the upper skirt
# engine deck (original hull): louvres, mesh covers, the rusty tray on the right
YE0,YE1=1.92,3.76
box((0,(YE0+YE1)/2,1.36),(2.56,YE1-YE0,.06),'cdeck',.006); box((0,3.55,.95),(3.0,.42,.9),'cpaint',.02)
for s in(-1,1):
    box((s*.62,2.62,1.40),(1.05,1.0,.03),'cgrille',.004)
    for i in range(13): box((s*.62,2.16+i*.077,1.425),(1.03,.03,.035),'cdeck',.003,(.5,0,0))
    box((s*.62,3.42,1.40),(1.0,.44,.03),'cdeck',.006); lattice((s*.62-.46,3.22,1.42),(.92,0,0),(0,.4,0),.06,.008,'cgrille')
    box((s*.75,3.86,1.02),(.72,.2,.62),'cpaint',.01)                                                    # louvred boxes on the rear plate
    for i in range(5): box((s*.75,3.975,.78+i*.12),(.76,.03,.05),'cpaint',.004)
    cyl((s*1.47,3.42,1.02),(0,1,-.25),.085,.62,'crust',n=18)                                           # exhaust pipes
box((0,2.84,1.40),(.16,1.84,.05),'cdeck',.006)
TX0,TX1,TY0,TY1=-1.62,-.86,2.52,3.24
box(((TX0+TX1)/2,(TY0+TY1)/2,1.515),(TX1-TX0,TY1-TY0,.03),'dark',.004); lattice((TX0,TY0,1.545),(TX1-TX0,0,0),(0,TY1-TY0,0),.085,.014,'crust')
for a,b in(((TX0,TY0),(TX1,TY0)),((TX0,TY1),(TX1,TY1)),((TX0,TY0),(TX0,TY1)),((TX1,TY0),(TX1,TY1))): box(((a[0]+b[0])/2,(a[1]+b[1])/2,1.56),(abs(b[0]-a[0])+.035,abs(b[1]-a[1])+.035,.09),'crust',.004)
# running gear, seen from above only at the cut-away front corners and at the back
for s in(-1,1):
    box((s*1.36,.02,.47),(.61,7.30,.94),'track',.06)
    for i in range(48): box((s*1.36,-3.6+i*.153,.945),(.60,.10,.02),'rubber',.004)
    for i,y in enumerate((-2.55,-1.62,-.72,.18,1.08,1.98)): cyl((s*1.05,y,.42),(s,0,0),.40,.3,'cdeck',n=24)
    cyl((s*1.05,-3.30,.62),(s,0,0),.34,.3,'cdeck',n=24); cyl((s*1.05,3.32,.62),(s,0,0),.35,.3,'cdeck',n=24)

# ---------------- turret: faceted shell over the cast turret, pivoting about (0, PIVC)
CUR='turret'
ST=[(2.12,1.10,1.95,.90,2.38),(1.0,1.22,1.0,1.0,2.42),(-.35,1.20,-.32,.97,2.36),(-1.18,.80,-1.10,.58,2.20),(-1.72,.46,-1.60,.30,2.04)]   # y outer, half width outer, y roof, half width roof, roof height
ZO=1.60; vs=[]; n=len(ST)
for yo,wo,yi,wi,zr in ST: vs+=[(-wo,yo,ZO),(wo,yo,ZO),(-wi,yi,zr),(wi,yi,zr),(0,yi,zr+.07)]
O=lambda k,s: 5*k+(1 if s>0 else 0); I=lambda k,s: 5*k+(3 if s>0 else 2); C=lambda k: 5*k+4
fs=[(O(0,-1),O(0,1),I(0,1),C(0),I(0,-1)),(O(n-1,1),O(n-1,-1),I(n-1,-1),C(n-1),I(n-1,1)),tuple(O(k,-1) for k in range(n))+tuple(O(k,1) for k in range(n-1,-1,-1))]
for k in range(n-1):
    for s in(-1,1): fs+=[(O(k,s),O(k+1,s),I(k+1,s),I(k,s)),(I(k,s),I(k+1,s),C(k+1),C(k))]
shell=mesh(vs,fs,'cpaint',.014)
# commander's cupola (vehicle right), lid standing open behind it
CX,CY=-.47,.74
lathe((CX,CY,2.40),(0,0,1),[(0,.47),(.10,.47),(.16,.44),(.27,.43),(.27,.27),(.05,.25)],'cring',36,cap=False); cyl((CX,CY,2.42),(0,0,1),.27,.02,'dark',n=28,ch=.002)
for i in range(7):
    a=math.radians(200+i*40); box((CX+.36*math.cos(a),CY+.36*math.sin(a),2.685),(.13,.07,.05),'cring',.006,(0,0,a+math.pi/2))
cyl((CX+.05,CY+.50,2.90),(0,.94,.34),.29,.05,'cring',n=30); box((CX+.05,CY+.47,2.70),(.10,.08,.24),'cring',.01)
# loader's hatches on the left: the cast roof shows through in old sand paint
HX,HY=.47,.86
box((HX,HY,2.485),(1.0,.96,.03),'dark',.002); box((HX,HY,2.50),(.93,.89,.03),'ctan',.004)
for q in(-.21,.21): box((HX+q,HY,2.525),(.39,.76,.03),'ctan',.012)
box((HX,HY,2.545),(.05,.5,.02),'steel',.004)
# sights and roof fittings
box((-.50,-.20,2.42),(.24,.30,.17),'cring',.012); box((-.50,-.36,2.43),(.17,.02,.09),'glass',.002)
box((-.10,-.86,2.27),(.11,.26,.12),'cring',.01); box((.34,-.55,2.34),(.14,.14,.05),'cring',.01)
# bustle basket
for z,w in((1.86,1.04),(2.24,1.06)): tube([(-w,2.02,z),(-w,2.96,z),(w,2.96,z),(w,2.02,z)],.026,'cpaint')
for i in range(5): box((-.76+i*.38,2.5,1.85),(.035,.92,.02),'cpaint',.004)
for x in(-1.05,0,1.05): tube([(x,2.96,1.86),(x,2.96,2.24)],.02,'cpaint')
for s in(-1,1): tube([(s*1.05,2.5,1.86),(s*1.05,2.5,2.24)],.02,'cpaint')
# 120 mm L11: canvas mantlet cover, sleeved barrel, fume extractor, muzzle
GZ=1.96
lathe((0,-1.50,GZ),(0,-1,0),[(0,.25),(.2,.24),(.5,.19),(.9,.15),(.96,.145)],'ccanvas',28)
for i in range(5): lathe((0,-1.66-i*.15,GZ),(0,-1,0),[(0,.245-i*.022),(.03,.256-i*.022),(.06,.245-i*.022)],'ccanvas',24,cap=False)
box((0,-1.62,GZ+.26),(.34,.30,.10),'ccanvas',.02)
lathe((0,-2.44,GZ),(0,-1,0),[(0,.118),(1.80,.114),(1.84,.098),(3.02,.094),(3.05,.108),(3.86,.106),(3.90,.090),(4.52,.086),(4.53,.096),(4.60,.096)],'cbarrel',32)
cyl((0,-7.035,GZ),(0,-1,0),.062,.012,'dark',n=20,ch=.002)
for y,r in((-3.3,.118),(-5.0,.097),(-5.9,.108)): lathe((0,y,GZ),(0,-1,0),[(0,r),(.025,r+.004),(.05,r)],'cstrap',24,cap=False)   # sleeve straps
PV=bpy.data.objects.new('pivot',None); bpy.context.collection.objects.link(PV); PV.location=(0,PIVC,0); bpy.context.view_layer.update()
for o in COL['turret']: o.parent=PV; o.matrix_parent_inverse=PV.matrix_world.inverted()
BOX=(-2.0,2.0,-7.25,4.05)                                   # sprite frame in metres: x0,x1,y0,y1
