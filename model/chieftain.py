"""Chieftain FV4201 in the bodywork it wore for Fast & Furious 6, built for the overhead sprite from the owner's drone footage.
Front is -Y, vehicle right is -X, metres, origin on the ground under the middle of the hull (hull 7.52 m, gun forward 10.795 m)."""
import bpy, math, os
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'abbot.py')).read()
exec(_src[:_src.index('# ---------------- hull')])          # shared helpers and materials only, no Abbot geometry
PIVC=-0.31                                                   # turret ring centre, ahead of mid-hull
def paint(name,col,**k):
    d=dict(rough=.8,dust=.7,mud=0,wear=.3,wearcol='#62757b',fade=.3,chip=.45,top=.5,streak=.5); d.update(k); MATS[name]=weathered(name,col,**d); return MATS[name]
def patches(m,col,amt,scale,lo,hi):
    """soft cloudy patches: the film paint has faded to a pale duck-egg with green-grey showing through"""
    t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); src=b.inputs['Base Color'].links[0].from_socket; N=t.nodes.new; L=t.links.new
    geo=N('ShaderNodeNewGeometry'); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=7; nz.inputs['Roughness'].default_value=.62; L(geo.outputs['Position'],nz.inputs['Vector'])
    r=N('ShaderNodeMapRange'); r.clamp=True; r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; r.inputs[4].default_value=amt; L(nz.outputs[0],r.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; L(r.outputs[0],x.inputs[0]); i=[q for q in x.inputs if q.type=='RGBA']; L(src,i[0]); i[1].default_value=lin(col)
    L(next(o for o in x.outputs if o.type=='RGBA'),b.inputs['Base Color']); return m
patches(patches(patches(paint('cpaint','#7f9393',mud=.2,fade=.22,top=.55,streak=.8,chip=.6,dust=1,wearcol='#4e5c5b'),'#66776a',.72,1.05,.49,.64),'#9db6c2',.6,1.7,.53,.68),'#6f6a55',.35,3.3,.58,.74)
patches(paint('croof','#7c8a80',fade=.3,top=.5,chip=.9,dust=1,wearcol='#46524b'),'#6b7768',.6,2.4,.48,.66)
patches(paint('cdeck','#575f50',wearcol='#2f382d',chip=1,top=.7,fade=.4,dust=1),'#4b5647',.7,1.6,.46,.64)
paint('ctan','#7d6748',wearcol='#2f2416',chip=1.6,fade=.6,top=.5,streak=.3,wear=.6); paint('crim','#5d4431',wearcol='#2f2416',chip=1.4,fade=.5,top=.4)
paint('cbarrel','#7f9393',fade=.3,top=.45,chip=.5,dust=.8,wearcol='#59666a'); simple('cstrap','#6d7a7b',.7); simple('ccanvas','#57523f',.95); paint('cring','#7f8b86',fade=.2,top=.3,chip=1,dust=1,wearcol='#4a5552')
# the real paint is stained and rust-spotted all over: small brown blooms, a few larger dirty patches, and the gun's canvas boot is dull khaki, not black
for m_ in('cpaint','croof','cbarrel'): patches(patches(patches(MATS[m_],'#6f5a41',.7,5.2,.61,.70),'#5c4a37',.6,2.9,.58,.74),'#4f5a55',.5,1.3,.55,.78)
paint('crust','#6a4a33',wearcol='#2b1a10',chip=1.4,fade=.7,top=.5); simple('cgrille','#171a17',.7,.3); simple('cdot','#3f4e4f',.8); simple('chalk','#dfe3dc',.95); simple('cable','#1c1b18',.6,.3); simple('tin','#4c5636',.7); simple('sheet','#77745c',.95)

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
def ring(c,w,h,r,rad,mat,seg=6):
    """rounded rectangular bead"""
    pts=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(seg+1): a=math.radians(a0+90*i/seg); pts.append((c[0]+cx+r*math.cos(a),c[1]+cy+r*math.sin(a),c[2]))
    return tube(pts,rad,mat,True)
def cut(o,k):
    COL[CUR].remove(k); k.hide_render=True; k.display_type='WIRE'
    m=o.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.object=k; m.solver='EXACT'
    o.modifiers.move(len(o.modifiers)-1,0)
def dots(pts,r,nrm=(0,0,1),mat='cdot'):
    """many small flat discs in one mesh: the holes and stencilled dots on the film panels"""
    q=V(nrm).normalized().to_track_quat('Z','Y'); vs=[]; fs=[]
    for p,k in pts:
        i=len(vs); vs+=[V(p)+q@V((r*k*math.cos(j*math.pi/4),r*k*math.sin(j*math.pi/4),0)) for j in range(8)]; fs.append(tuple(range(i,i+8)))
    return mesh(vs,fs,mat)
def SK(s,u,y,h=0):
    """point on the sloping upper skirt: u 0 at the deck edge, 1 at the chine"""
    n=V((s*.28,0,.30)).normalized(); return V((s*(DW+(HW-DW)*u),y,ZD+(ZC-ZD)*u))+n*h
SA=math.atan2(ZD-ZC,HW-DW)
def skbox(s,u,y,sz,mat,h=0,bev=.004): return box(SK(s,u,y,h),sz,mat,bev,(0,s*SA,0))
cut(clad,rrect((0,-2.08,1.5),1.36,1.12,.2,.5,'cpaint'))     # opening over the driver's position, ahead of the turret
cut(clad,box((0,2.80,1.55),(2.56,1.80,.44),'cpaint',0))     # engine deck left uncovered between the side boxes
cut(clad,box((1.80,2.76,1.2),(.60,1.5,1.6),'cpaint',0))     # left rear skirt panel is a separate piece, standing proud
# the driver's opening: layered rim in brown, tan and rubber, the pale original plate, the dark of the open hatch
rrect((0,-2.08,1.30),1.40,1.16,.2,.04,'crim')
for w_,h_,z_,r_,m_ in((1.32,1.08,1.44,.030,'ctan'),(1.25,1.01,1.405,.018,'cable'),(1.18,.94,1.38,.026,'crim'),(1.10,.86,1.35,.012,'ctan')): ring((0,-2.08,z_),w_,h_,.2,r_,m_)
rrect((0,-2.08,1.335),1.06,.82,.18,.02,'croof'); rrect((.06,-2.0,1.35),.60,.44,.14,.02,'dark'); ring((.06,-2.0,1.358),.62,.46,.15,.012,'crim')
box((.06,-2.31,1.375),(.26,.09,.06),'cring',.012); box((.06,-2.36,1.385),(.20,.012,.035),'glass',.002)
for x in(-.42,.46): cyl((x,-2.22,1.345),(0,0,1),.035,.02,'steel',n=12,ch=.003)
# deck seams, bolts and small fittings
for x in(-.98,.98): box((x,-1.72,ZD+.001),(.012,1.62,.004),'dark',0)
for y in(-.9,.55): box((0,y,ZD+.001),(2*DW-.02,.012,.004),'dark',0)
box((0,-2.80,1.402),(2.80,.012,.004),'dark',0,(math.atan2(.5,1.31),0,0))
for s in(-1,1):
    box((s*1.24,-2.36,ZD+.001),(.5,.012,.004),'dark',0); box((s*1.42,.2,ZD+.001),(.012,5.4,.004),'dark',0)
    bolts((s*1.46,-2.45,ZD),(s*1.46,1.75,ZD),22,.011); bolts((s*1.03,-2.45,ZD),(s*1.03,-1.0,ZD),8,.010)
    bolts((s*.35,-3.55,1.112),(s*1.3,-3.55,1.112),6,.010)
    cyl((s*1.2,-2.62,1.47),(0,-.36,.93),.045,.03,'cring',n=16); cyl((s*1.2,-2.63,1.50),(0,-.36,.93),.02,.01,'dark',n=10,ch=.001)
# ladder lying beside the opening, vehicle right
for x in(-1.20,-1.02): tube([(x,-2.50,ZD+.04),(x,-1.42,ZD+.05)],.014,'cbarrel')
for i in range(7): tube([(-1.20,-2.42+i*.155,ZD+.045),(-1.02,-2.42+i*.155,ZD+.045)],.011,'cbarrel')
# tow cable from the front left, shackle on the deck, running back along the hull side
def rope(pts,r,mat='cable',n=6):
    P=[V(p) for p in pts]; P=[P[0]]+P+[P[-1]]; o=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n; a,b_,c,d=P[i-1],P[i],P[i+1],P[i+2]; o.append(tuple(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3)))
    return tube(o+[tuple(P[-1])],r,mat)
rope([(.62,-2.52,1.52),(.78,-2.30,1.53),(.98,-2.02,1.53),(1.16,-1.60,1.53),(1.30,-1.0,1.53),(1.36,-.2,1.53),(1.40,.7,1.53),(1.36,1.5,1.53),(1.43,2.1,1.53)],.020)
rope([(.70,-2.36,1.535),(.92,-2.16,1.55),(1.06,-1.80,1.535),(1.24,-1.2,1.535),(1.33,-.3,1.54),(1.33,.8,1.53),(1.42,1.7,1.53)],.013)
box((.86,-2.38,1.54),(.10,.24,.05),'cable',.015,(0,0,.5)); cyl((.80,-2.52,1.52),(0,0,1),.05,.04,'cable',n=14); cyl((.80,-2.52,1.555),(0,0,1),.022,.01,'croof',n=10)
# upper skirts: panel seams, rusty straps, bolts, louvred vents, dot stencils
for s in(-1,1):
    seams=(-2.55,-1.15,.45,1.95) if s<0 else(-2.55,-1.0,.55)
    for y in seams:
        skbox(s,.5,y,(.40,.022,.006),'dark',.002,0)
        for u in(.18,.82): skbox(s,u,y+.05,(.05,.10,.018),'crust',.010); 
        cyl(SK(s,.5,y-.07),(s*.28,0,.30),.013,.012,'steel',n=6,ch=.002)
    for i in range(15):
        y=-3.0+i*.33
        if s<0 or y<1.9: cyl(SK(s,.07,y),(s*.28,0,.30),.010,.008,'dark',n=8,ch=.001); cyl(SK(s,.94,y+.12),(s*.28,0,.30),.010,.008,'dark',n=8,ch=.001)
    random.seed(12+s)
    for y0,n_,ln in(((-.75,13,1.0),(2.25,9,.55),(-2.35,8,.5)) if s<0 else((-.55,13,.9),(1.05,8,.6))):
        pts=[]
        for i in range(int(ln/.045)):
            for j in range(6):
                y=y0+i*.045; u=.16+j*.13+(i%2)*.065; f=1-abs((i*.045/ln)*2-1); 
                if random.random()<.25+f*.9: pts.append((SK(s,u,y,.003),.55+.55*f))
        dots(pts,.0125,(s*.28,0,.30))
for k in range(3):                                            # vent louvres, vehicle right
    y=.62+k*.44; skbox(-1,.74,y+.2,(.17,.38,.006),'cgrille',.003,0)
    for i in range(5): skbox(-1,.56+i*.09,y+.2,(.026,.37,.014),'cpaint',.012,.002)
    for a in(-.01,.40): skbox(-1,.74,y+a,(.19,.024,.02),'cpaint',.010)
for y in(2.55,2.72): skbox(-1,.42,y,(.16,.018,.004),'dark',.004,0)
# the splayed left rear panel, with the track run dark behind it
pl=[(1.56,2.02,1.46),(1.82,2.00,1.24),(1.95,3.50,1.16),(1.70,3.56,1.42)]; mesh([(x,y,z) for x,y,z in pl]+[(x-.03,y,z-.035) for x,y,z in pl],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'cpaint',.004)
mesh([(1.82,2.0,1.24),(1.95,3.5,1.16),(1.90,3.46,.62),(1.76,2.0,.55)],[(0,1,2,3)],'cpaint'); tube([(1.56,2.02,1.462),(1.70,3.56,1.424)],.012,'crust')
for y,x in((2.3,1.72),(2.9,1.77),(3.4,1.82)): cyl((x,y,1.335 if y<2.6 else 1.31),(.6,0,.75),.012,.012,'dark',n=8,ch=.001)
for y in(2.35,3.05): box((1.55,y,1.30),(.26,.05,.05),'crust',.006)
box((1.41,2.78,1.38),(.22,1.6,.10),'cdeck',.01); box((1.38,2.78,1.45),(.06,1.55,.05),'croof',.008)
# engine deck (original hull)
YE0,YE1=1.92,3.52
box((0,(YE0+YE1)/2,1.36),(2.56,YE1-YE0,.06),'cdeck',.006); box((0,3.55,.95),(3.0,.42,.9),'cdeck',.02)
for x in(-.62,-.02,.62,1.12): box((x,2.4,1.392),(.012,.9,.004),'dark',0)
for y in(2.16,2.68): box((0,y,1.392),(2.5,.012,.004),'dark',0)
for i,x in enumerate((-.98,-.42,.14,.70)):                     # row of ribbed covers across the deck, each hinged at the back
    w_=.52; box((x+.05,3.02,1.395),(w_,.58,.03),'cgrille',.004)
    for k in range(17): box((x+.05,2.76+k*.0325,1.418),(w_-.04,.013,.022),'croof',.002)
    for dx in(-w_/2+.02,0,w_/2-.02): box((x+.05+dx,3.02,1.425),(.026,.60,.034),'croof',.004)
    for dy in(-.30,.30): box((x+.05,3.02+dy,1.422),(w_,.026,.034),'croof',.004)
    for dx in(-.15,.15): cyl((x+.05+dx-.04,3.36,1.43),(1,0,0),.020,.08,'croof',n=12); box((x+.05+dx,2.69,1.42),(.05,.07,.03),'croof',.006)
    tube([(x-.03,3.20,1.43),(x-.03,3.20,1.47),(x+.13,3.20,1.47),(x+.13,3.20,1.43)],.009,'steel')
for x,y in((1.02,2.35),(1.18,2.9),(-1.16,2.05),(1.15,2.05),(1.18,3.25)): box((x,y,1.41),(.10,.07,.05),'croof',.01,(0,0,x)); cyl((x+.03,y+.10,1.40),(0,0,1),.025,.03,'steel',n=10)
rope([(1.24,2.0,1.42),(1.21,2.35,1.43),(1.25,2.7,1.42),(1.20,3.1,1.43),(1.24,3.45,1.42)],.013); rope([(-1.22,1.95,1.42),(-1.2,2.2,1.43),(-1.1,2.45,1.42)],.013)
random.seed(5)
for k in range(9):                                            # chalk scribble, nothing legible
    x,y=1.07+(k%3)*.06,2.42+k*.045; tube([(x+random.uniform(-.03,.03),y+random.uniform(-.03,.03),1.396) for _ in range(5)],.004,'chalk')
# rusty slatted tray on the right rear corner
TX0,TX1,TY0,TY1=-1.68,-1.02,2.34,3.30
box(((TX0+TX1)/2,(TY0+TY1)/2,1.52),(TX1-TX0,TY1-TY0,.03),'dark',.004)
for i in range(15): box(((TX0+TX1)/2,TY0+.05+i*(TY1-TY0-.10)/14,1.575),(TX1-TX0-.03,.016,.085),'crust',.003,(.22,0,0))
for f in(.33,.67): box((TX0+(TX1-TX0)*f,(TY0+TY1)/2,1.582),(.016,TY1-TY0-.03,.08),'crust',.003)
for a,b in(((TX0,TY0),(TX1,TY0)),((TX0,TY1),(TX1,TY1)),((TX0,TY0),(TX0,TY1)),((TX1,TY0),(TX1,TY1))): box(((a[0]+b[0])/2,(a[1]+b[1])/2,1.56),(abs(b[0]-a[0])+.03,abs(b[1]-a[1])+.03,.13),'cring',.004)
# rear: tubular frame, two slatted guards with rounded corners, exhaust pipes, plate
ring((0,3.70,1.44),1.92,.36,.13,.030,'cbarrel',5); box((0,3.70,1.36),(1.70,.26,.05),'croof',.02); box((0,3.70,1.395),(1.40,.16,.03),'cring',.03)
for s in(-1,1):
    for z in(.72,.86,1.0,1.14,1.28): tube([(s*.72-.33,3.74,z),(s*.72-.33,3.93-(1.28-z)*.05,z),(s*.72-.28,3.985-(1.28-z)*.05,z),(s*.72+.28,3.985-(1.28-z)*.05,z),(s*.72+.33,3.93-(1.28-z)*.05,z),(s*.72+.33,3.74,z)],.026,'cbarrel')
    box((s*.72,3.86,1.0),(.52,.12,.52),'dark',.01); box((s*.72,3.83,1.32),(.56,.10,.03),'croof',.008)
    cyl((s*1.47,3.42,1.02),(0,1,-.25),.085,.62,'crust',n=18); cyl((s*1.47,3.98,.88),(0,1,-.25),.066,.045,'dark',n=16)
    tube([(s*1.05,3.60,1.41),(s*1.05,3.76,1.41),(s*1.22,3.76,1.41),(s*1.22,3.60,1.41)],.018,'cbarrel')
# running gear, seen from above only at the cut-away front corners and at the back
for s in(-1,1):
    box((s*1.36,-.16,.47),(.61,7.66,.94),'track',.06)
    for i in range(50): box((s*1.36,-3.93+i*.153,.945),(.60,.10,.03),'rubber',.004)
    for i in range(50): box((s*1.36,-3.93+i*.153,.962),(.20,.07,.02),'track',.003)
    for i,y in enumerate((-2.55,-1.62,-.72,.18,1.08,1.98)): cyl((s*1.05,y,.42),(s,0,0),.40,.3,'cdeck',n=24)
    cyl((s*1.05,-3.30,.62),(s,0,0),.34,.3,'cdeck',n=24); cyl((s*1.05,3.32,.62),(s,0,0),.35,.3,'cdeck',n=24)

# ---------------- turret: faceted shell over the cast turret, pivoting about (0, PIVC)
CUR='turret'
ST=[(2.12,1.13,1.98,.93,2.38),(.9,1.24,.9,1.00,2.42),(-.55,1.22,-.42,.93,2.36),(-1.26,.99,-1.02,.70,2.24),(-1.74,.66,-1.36,.44,2.12)]   # y outer, half width outer, y roof, half width roof, roof height
ZO=1.60; vs=[]; n=len(ST)
for yo,wo,yi,wi,zr in ST: vs+=[(-wo,yo,ZO),(wo,yo,ZO),(-wi,yi,zr),(wi,yi,zr),(0,yi,zr+.05)]
O=lambda k,s: 5*k+(1 if s>0 else 0); I=lambda k,s: 5*k+(3 if s>0 else 2); C=lambda k: 5*k+4
fs=[(O(0,-1),O(0,1),I(0,1),C(0),I(0,-1)),(O(n-1,1),O(n-1,-1),I(n-1,-1),C(n-1),I(n-1,1)),tuple(O(k,-1) for k in range(n))+tuple(O(k,1) for k in range(n-1,-1,-1))]
for k in range(n-1):
    for s in(-1,1): fs+=[(O(k,s),O(k+1,s),I(k+1,s),I(k,s)),(I(k,s),I(k+1,s),C(k+1),C(k))]
shell=mesh(vs,fs,'cpaint',.010)
def wedge(p,z0,z1,mat='cpaint'): return loft([(x,y,z0) for x,y in p],[(x,y,z1) for x,y in p],mat,0)
cut(shell,wedge([(-.40,-1.95),(.40,-1.95),(.13,-1.22),(-.13,-1.22)],1.4,2.9))          # V notch the gun comes out of
cut(shell,box((0,-1.07,2.3),(.15,.34,.5),'cpaint',0)); cut(shell,box((0,-.66,2.4),(.09,.20,.4),'cpaint',0))
RX0,RX1,RY0,RY1=-.93,.86,.27,1.38; RZ=2.29
cut(shell,box(((RX0+RX1)/2,(RY0+RY1)/2,RZ+.25),(RX1-RX0,RY1-RY0,.5),'cpaint',0))         # roof opening round the hatches
box(((RX0+RX1)/2,(RY0+RY1)/2,RZ+.006),(RX1-RX0-.01,RY1-RY0-.01,.02),'croof',.002)
def rz_(x,y):
    """height of the shell roof"""
    k=next((i for i in range(n-1) if ST[i][2]>=y>=ST[i+1][2]),n-2); t=(ST[k][2]-y)/(ST[k][2]-ST[k+1][2]); zr=ST[k][4]+(ST[k+1][4]-ST[k][4])*t; w_=ST[k][3]+(ST[k+1][3]-ST[k][3])*t; return zr+.05*max(0,1-abs(x)/w_)
# frame brackets over the gun slot
for dx in(-.09,.09): tube([(dx,-1.27,rz_(dx,-1.2)+.015),(dx,-.88,rz_(dx,-.88)+.02)],.013,'cable')
tube([(-.09,-.88,rz_(0,-.88)+.02),(.09,-.88,rz_(0,-.88)+.02)],.013,'cable'); ring((0,-.66,rz_(0,-.66)+.012),.13,.24,.03,.010,'cable',3); box((0,-1.07,2.10),(.13,.32,.03),'dark',0)
# welded seams and bolts on the shell
for s in(-1,1):
    for k in range(1,n-1):
        yo,wo,yi,wi,zr=ST[k]; tube([(s*wo,yo,ZO+.02),(s*wi,yi,zr+.002)],.006,'cstrap')
    tube([(s*ST[k][3],ST[k][2],ST[k][4]+.002) for k in range(n)],.006,'cstrap')
    for y in(1.9,1.3,.7,.1,-.4): cyl((s*.88,y,rz_(.88,y)-.004),(0,0,1),.012,.012,'steel',n=8,ch=.002)
    pts=[]; random.seed(21+s)
    for i in range(16):
        for j in range(5):
            f=1-abs(i/15*2-1); y=.85-i*.05; q=.18+j*.15+(i%2)*.075; kx=1.262-(.24)*q
            if random.random()<.2+f: pts.append(((s*(kx+.006),y,ZO+.79*q+.004),.6+.5*f))
    dots(pts,.0135,(s*.79,0,.24))
    box((s*1.14,-.86,1.92),(.09,.17,.22),'cring',.012,(0,0,s*-.30)); box((s*1.19,-.88,1.92),(.012,.13,.16),'glass',.002,(0,0,s*-.30))       # box light on the cheek
for y in(-.18,1.66): tube([(-.93,y,rz_(-.93,y)),(0,y,rz_(0,y)),(.93,y,rz_(.93,y))],.0045,'cstrap')
box((-.05,1.50,rz_(0,1.5)+.004),(1.30,.09,.012),'dark',.002)                                      # slot behind the opening
# commander's cupola (vehicle right), lid standing open behind it
CX,CY=-.45,.80; CZ=RZ
lathe((CX,CY,CZ),(0,0,1),[(0,.47),(.10,.47),(.13,.455),(.13,.435),(.20,.425),(.235,.40),(.235,.31),(.21,.27),(.02,.26)],'cring',48,cap=False); cyl((CX,CY,CZ+.02),(0,0,1),.265,.02,'dark',n=32,ch=.002)
for i in range(9):
    a=math.radians(i*40+10); c_,s_=math.cos(a),math.sin(a); box((CX+.375*c_,CY+.375*s_,CZ+.245),(.17,.085,.055),'cring',.010,(0,0,a+math.pi/2)); box((CX+.422*c_,CY+.422*s_,CZ+.235),(.13,.008,.035),'glass',0,(0,0,a+math.pi/2))
    a+=math.radians(20); cyl((CX+.445*math.cos(a),CY+.445*math.sin(a),CZ+.13),(0,0,1),.014,.02,'steel',n=8,ch=.002)
box((CX-.02,CY+.02,CZ+.10),(.26,.24,.05),'ccanvas',.03); box((CX-.02,CY-.12,CZ+.16),(.20,.05,.16),'ccanvas',.02); box((CX+.12,CY-.05,CZ+.20),(.09,.14,.10),'cring',.01)
lathe((CX+.05,CY+.46,CZ+.52),(0,.95,.30),[(0,.27),(.02,.29),(.045,.27),(.075,.18),(.085,0)],'cring',36,cap=False); cyl((CX+.05,CY+.45,CZ+.515),(0,.95,.30),.265,.02,'croof',n=36); box((CX+.05,CY+.43,CZ+.27),(.14,.08,.16),'cring',.012); cyl((CX-.05,CY+.43,CZ+.23),(1,0,0),.03,.20,'steel',n=12)
box((CX+.05,CY+.435,CZ+.52),(.05,.03,.28),'steel',.006)
cyl((CX-.30,CY-.36,CZ+.13),(0,0,1),.05,.10,'cring',n=16); box((CX-.02,CY-.46,CZ+.16),(.20,.12,.14),'cring',.012); box((CX-.02,CY-.525,CZ+.17),(.15,.008,.07),'glass',0)
# loader's hatches on the left: hinges, latches, periscope and stays round a pair of flaps
HX,HY=.44,.84; loft([(HX+a_,HY+b_,RZ) for a_,b_ in((-.30,-.34),(.24,-.34),(.34,-.2),(.34,.26),(.24,.38),(-.30,.38),(-.36,.2),(-.36,-.2))],[(HX+a_,HY+b_,RZ+.05) for a_,b_ in((-.30,-.34),(.24,-.34),(.34,-.2),(.34,.26),(.24,.38),(-.30,.38),(-.36,.2),(-.36,-.2))],'croof',.01)
box((HX-.01,HY+.02,RZ+.053),(.012,.70,.006),'dark',0)
for s in(-1,1):
    box((HX-.01+s*.16,HY+.02,RZ+.062),(.27,.58,.022),'cring',.014)
    for dy in(-.2,.24): box((HX-.01+s*.30,HY+dy,RZ+.075),(.10,.07,.05),'croof',.010); cyl((HX-.01+s*.345,HY+dy-.06,RZ+.085),(0,1,0),.024,.12,'steel',n=12)
    tube([(HX+s*.10,HY-.12,RZ+.07),(HX+s*.10,HY-.12,RZ+.115),(HX+s*.10,HY+.10,RZ+.115),(HX+s*.10,HY+.10,RZ+.07)],.011,'steel')
    tube([(HX+s*.22,HY+.30,RZ+.07),(HX+s*.08,HY+.40,RZ+.11),(HX+s*.02,HY+.26,RZ+.09)],.012,'cable')
box((HX+.02,HY-.42,RZ+.06),(.24,.11,.12),'cring',.012); box((HX+.02,HY-.48,RZ+.08),(.18,.008,.05),'glass',0); box((HX-.30,HY-.42,RZ+.05),(.09,.09,.08),'croof',.01); cyl((HX+.31,HY-.40,RZ+.02),(0,0,1),.05,.07,'cring',n=16); cyl((HX-.02,HY+.02,RZ+.07),(0,0,1),.05,.03,'steel',n=16)
rope([(HX-.42,HY-.30,RZ+.04),(HX-.42,HY+.05,RZ+.05),(HX-.40,HY+.40,RZ+.04),(HX-.05,HY+.47,RZ+.05),(HX+.32,HY+.45,RZ+.04)],.012)
# sight box ahead of the cupola with its raised fairing, second hood on the left
SX,SY=-.52,-.10; sz_=rz_(SX,SY); mesh([(SX-.13,SY-.10,sz_+.15),(SX+.13,SY-.10,sz_+.15),(SX+.10,SY-.62,rz_(SX,-.72)-.01),(SX-.13,SY-.10,sz_-.02),(SX+.13,SY-.10,sz_-.02)],[(0,2,1),(0,3,2),(1,2,4),(3,4,2),(0,1,4,3)],'cpaint',.004)
box((SX,SY,sz_+.09),(.34,.20,.20),'cring',.014); box((SX,SY-.103,sz_+.12),(.25,.010,.09),'glass',.002); box((SX,SY+.02,sz_+.198),(.28,.10,.02),'croof',.006); [cyl((SX+dx,SY+.06,sz_+.19),(0,0,1),.014,.02,'steel',n=8,ch=.002) for dx in(-.14,.14)]
box((.36,-.62,rz_(.36,-.62)+.03),(.15,.15,.08),'cring',.012); box((.36,-.70,rz_(.36,-.62)+.035),(.10,.008,.045),'glass',0); cyl((.70,-.05,rz_(.7,-.05)-.01),(0,0,1),.045,.05,'cring',n=16); cyl((-.80,-.35,rz_(-.8,-.35)-.02),(0,0,1),.04,.06,'cring',n=16)
for x,y in((-.72,1.72),(.72,1.72),(.62,-.86),(-.62,-.86)): tube([(x-.05,y,rz_(x,y)),(x-.05,y,rz_(x,y)+.06),(x+.05,y,rz_(x,y)+.06),(x+.05,y,rz_(x,y))],.013,'cring')          # lifting eyes
# bustle basket: five rails round three sides, uprights, mesh floor and what is lying in it
def rail(w,y1,z,r=.10):
    p=[(-w,2.06,z)]+[(-w+r-r*math.cos(a*math.pi/8),y1-r+r*math.sin(a*math.pi/8),z) for a in range(5)]+[(w-r+r*math.sin(a*math.pi/8),y1-r+r*math.cos(a*math.pi/8),z) for a in range(5)]+[(w,2.06,z)]; return tube(p,.019,'cbarrel')
for i in range(5): rail(1.02+i*.016,2.93+i*.014,1.78+i*.125)
for x in(-.72,-.24,.24,.72): tube([(x,2.93,1.76),(x,2.99,2.30)],.015,'cbarrel')
for s in(-1,1):
    for y in(2.12,2.48): tube([(s*1.02,y,1.76),(s*1.085,y,2.30)],.015,'cbarrel')
box((0,2.5,1.745),(2.0,.84,.01),'cgrille',0); lattice((-1.0,2.08,1.765),(2.0,0,0),(0,.84,0),.085,.014,'croof')
for i in range(5): box((-.8+i*.4,2.5,1.765),(.03,.84,.02),'cbarrel',.004)
box((-.66,2.36,1.88),(.46,.32,.22),'tin',.012,(0,0,.08)); box((-.66,2.36,2.0),(.40,.05,.02),'strap',.004,(0,0,.08)); box((-.60,2.72,1.84),(.34,.22,.15),'croof',.012,(0,0,-.12))
box((.05,2.62,1.83),(.12,.40,.12),'red',.03,(0,0,.5)); box((.34,2.36,1.86),(.38,.30,.18),'cring',.012,(0,0,-.05)); box((.34,2.36,1.957),(.30,.03,.012),'steel',.003,(0,0,-.05))
sh=box((.72,2.60,1.86),(.42,.46,.16),'sheet',.05,(0,0,.2)); m=sh.modifiers.new('s','SUBSURF'); m.subdivision_type='SIMPLE'; m.levels=m.render_levels=5; tx=bpy.data.textures.new('w','CLOUDS'); tx.noise_scale=.10; dm=sh.modifiers.new('d','DISPLACE'); dm.texture=tx; dm.strength=.07; dm.mid_level=.5
# 120 mm L11: canvas mantlet cover, sleeved barrel, fume extractor, muzzle
GZ=1.96
lathe((0,-1.50,GZ),(0,-1,0),[(0,.25),(.2,.24),(.5,.19),(.9,.15),(.96,.145)],'ccanvas',28)
for i in range(5): lathe((0,-1.66-i*.15,GZ),(0,-1,0),[(0,.245-i*.022),(.03,.256-i*.022),(.06,.245-i*.022)],'ccanvas',24,cap=False)
box((0,-1.62,GZ+.26),(.34,.30,.10),'ccanvas',.02)
lathe((0,-2.44,GZ),(0,-1,0),[(0,.118),(1.80,.114),(1.84,.098),(3.0,.094),(3.03,.122),(3.06,.126),(3.80,.126),(3.84,.120),(3.88,.090),(4.52,.086),(4.53,.096),(4.60,.096)],'cbarrel',32)
cyl((0,-7.035,GZ),(0,-1,0),.062,.012,'dark',n=20,ch=.002)
for y,r in((-2.52,.119),(-3.3,.118),(-4.22,.115),(-4.65,.096),(-5.0,.097),(-6.62,.090)): lathe((0,y,GZ),(0,-1,0),[(0,r),(.025,r+.004),(.05,r)],'cstrap',24,cap=False)   # sleeve straps
PV=bpy.data.objects.new('pivot',None); bpy.context.collection.objects.link(PV); PV.location=(0,PIVC,0); bpy.context.view_layer.update()
for o in COL['turret']: o.parent=PV; o.matrix_parent_inverse=PV.matrix_world.inverted()
BOX=(-2.0,2.0,-7.25,4.05)                                   # sprite frame in metres: x0,x1,y0,y1
