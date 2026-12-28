"""Tank Limo for the overhead sprite: two FV432 hulls joined, two-man turret, UN white. Laid out from the owner's photo
(tank-limo-exterior): positions along the hull are metres aft of the nose, x = Y(x). Front is -Y, vehicle right is -X.
The plan of the roof is not visible in the photo, so roof plate detail follows the FV432 layout: driver front right, engine front left.
No lettering, emblem or number plate is modelled. The bride is an invented figure on her own layers."""
import bpy, math, os, random
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'abbot.py')).read()
exec(_src[:_src.index('# ---------------- hull')])
random.seed(11)
Y=lambda x: x-3.3
BOX=(-1.8,1.8,-3.75,3.65); PIVL=Y(3.08)
COL.update(bride=[],veil=[],arm=[])
def paint(name,col,**k):
    d=dict(rough=.42,dust=.55,mud=0,wear=.12,wearcol='#6d6f69',fade=.16,chip=.35,top=.16,streak=.2); d.update(k); MATS[name]=weathered(name,col,**d); return MATS[name]
paint('w','#a9aba6',top=.34,streak=.4,dust=.9,wear=.3); paint('w2','#8f928e',top=.4,dust=.9); paint('w3','#bcbdb8',top=.16,dust=.9)
simple('seam','#55574f',.9); simple('louv','#23262a',.7,.2); simple('reel','#7d8288',.5,.3); simple('chev','#c8321a',.5); simple('beacon','#e8761a',.2); simple('flue','#b7ad97',.8); simple('mirror','#8fa3b0',.08,.6); simple('leather','#1c1a18',.6)

# ---------------- hull
HW=1.26; ZR=1.88; ZS=.98
prism([(Y(.81),ZR),(Y(6.21),ZR),(Y(6.21),ZS-.3),(Y(.25),ZS-.3),(Y(0),1.0),(Y(.12),1.22)],-HW,HW,'w',.018)
# glacis fittings: trim vane plate, lamp clusters behind bars, mirrors on stalks
box((0,Y(.42),1.60),(1.9,.42,.03),'w2',.006,(.72,0,0)); box((.52,Y(.50),1.56),(.72,.50,.03),'w',.006,(.72,0,0))
for s in(-1,1):
    for k in(0,1): cyl((s*(.88-.2*k),Y(-.02),1.13),(0,-1,.1),.085,.10,'w3',n=24); cyl((s*(.88-.2*k),Y(-.12),1.14),(0,-1,.1),.07,.012,'lamp',n=24)
    tube([(s*.60,Y(-.02),1.0),(s*.60,Y(-.22),1.05),(s*.60,Y(-.22),1.28),(s*1.0,Y(-.22),1.28),(s*1.0,Y(-.22),1.05),(s*1.0,Y(-.02),1.0)],.014,'w3')
    tube([(s*1.10,Y(.02),1.1),(s*1.22,Y(-.12),1.45),(s*1.27,Y(-.10),1.66)],.014,'w3'); box((s*1.31,Y(-.11),1.72),(.20,.05,.28),'w3',.012); box((s*1.31,Y(-.083),1.72),(.17,.006,.24),'mirror',.002)
    box((s*1.32,Y(.18),ZS-.05),(.18,.56,.03),'w',.006,(.25,0,0))                                          # front mudguard
    # running gear under the overhang: only the outer edge of the track shows from above
    box((s*1.17,Y(3.1),.45),(.36,6.05,.86),'track',.07)
    for i in range(43): box((s*1.17,Y(.12+i*.1425),.885),(.355,.085,.02),'rubber',.004)
    for x in(5.24,4.47,3.61,2.85,2.17,1.51,.85): cyl((s*1.20,Y(x),.36),(s,0,0),.265,.16,'w',n=28)
    # drip rail, hinge bosses and the side boxes standing proud of the flank
    box((s*(HW+.012),Y(5.12),ZR-.03),(.03,2.1,.022),'w3',.004)
    for x in(.95,1.6,2.4,3.4,4.2,5.0,5.8): box((s*(HW+.02),Y(x),ZR-.05),(.05,.07,.05),'w3',.008)
    # rear stowage boxes with hazard panels, rubber flaps
    box((s*.86,Y(6.50),1.38),(.74,.58,.74),'w',.016); box((s*.86,Y(6.50),1.755),(.70,.54,.02),'w3',.006); box((s*.86,Y(6.80),1.42),(.36,.012,.34),'chev',.002)
    box((s*1.12,Y(6.74),.72),(.40,.03,.5),'rubber',.004)
    for d in(-.2,.2): box((s*.86+d,Y(6.24),1.775),(.09,.05,.03),'w3',.006)
box((-HW-.05,Y(2.59),1.42),(.10,.86,.56),'w',.012); box((-HW-.05,Y(2.59),1.70),(.12,.90,.02),'w3',.004)
# rear door, twin lamps, mast with beacon, stove flue
box((0,Y(6.27),1.2),(.94,.12,1.2),'w',.02); box((0,Y(6.36),1.82),(.9,.06,.05),'w3',.01)
for z in(1.55,1.72): cyl((-.02,Y(6.46),z),(-1,0,0),.06,.30,'leather',n=20); cyl((-.32,Y(6.46),z),(-1,0,0),.065,.03,'lamp',n=20)
cyl((.30,Y(6.38),1.75),(0,0,1),.03,.75,'w3',n=16); lathe((.30,Y(6.38),2.5),(0,0,1),[(0,.05),(.04,.085),(.08,.085)],'w3',24); lathe((.30,Y(6.38),2.58),(0,0,1),[(0,.075),(.16,.075),(.19,.05)],'beacon',24)
for i in range(6): a=i*math.pi/3; tube([(.30+.088*math.cos(a),Y(6.38)+.088*math.sin(a),2.57),(.30+.088*math.cos(a),Y(6.38)+.088*math.sin(a),2.78)],.004,'w3')
cyl((1.08,Y(6.62),1.7),(0,0,1),.07,.46,'flue',n=24); cyl((1.08,Y(6.62),2.161),(0,0,1),.055,.004,'dark',n=24,ch=.001)
# roof: weld line of the join, plate seams, bolts
def seam(x0,y0,x1,y1,w=.010): box(((x0+x1)/2,(y0+y1)/2,ZR+.001),(abs(x1-x0)+w,abs(y1-y0)+w,.004),'seam',0)
box((0,Y(4.72),ZR+.006),(2*HW-.03,.035,.014),'w2',.005)
for y in(2.12,5.55): seam(-HW+.03,Y(y),HW-.03,Y(y))
seam(-.98,Y(2.12),-.98,Y(6.18)); seam(.98,Y(2.12),.98,Y(6.18)); seam(.06,Y(.85),.06,Y(2.12))
for y in(4.85,5.05,5.25,5.45,5.65,5.85,6.05):
    for s in(-1,1): cyl((s*1.10,Y(y),ZR),(0,0,1),.013,.012,'w3',n=10,ch=.003)
for s in(-1,1): cyl((s*.55,Y(5.12),ZR),(0,0,1),.12,.07,'w3',n=28); cyl((s*.55,Y(5.12),ZR+.07),(0,0,1),.15,.025,'w3',n=28)   # ventilators
box((0,Y(5.88),ZR+.02),(1.5,.42,.04),'w3',.012);
for s in(-1,1): tube([(s*.5,Y(5.72),ZR+.04),(s*.5,Y(5.72),ZR+.10),(s*.5,Y(6.04),ZR+.10),(s*.5,Y(6.04),ZR+.04)],.012,'w3')
tube([(-1.12,Y(5.6),ZR+.03),(-1.15,Y(4.9),ZR+.05),(-1.02,Y(4.2),ZR+.05),(-.9,Y(3.7),ZR+.12)],.012,'leather')      # cable to the turret reel
# engine decks, front left: louvred intake and outlet
for y0,y1 in((.95,1.42),(1.50,2.02)):
    box((.62,Y((y0+y1)/2),ZR+.012),(.98,y1-y0,.03),'w3',.008); box((.62,Y((y0+y1)/2),ZR+.030),(.88,y1-y0-.10,.012),'louv',.002)
    n=int((y1-y0-.10)/.05)
    for i in range(n): box((.62,Y(y0+.075+i*.05),ZR+.045),(.88,.024,.022),'w2',.003,(.55,0,0))
tube([(1.16,Y(1.0),ZR-.02),(1.19,Y(2.2),ZR+.03),(1.19,Y(5.9),ZR+.03)],.045,'w2')                               # exhaust along the left roof edge
cyl((1.19,Y(5.9),ZR+.03),(0,1,0),.055,.10,'rust',n=20)
# driver's hatch, periscopes, front right
cyl((-.70,Y(1.12),ZR),(0,0,1),.34,.045,'w3',n=40); cyl((-.70,Y(1.12),ZR+.045),(0,0,1),.29,.03,'w',n=40); box((-.70,Y(.80),ZR+.05),(.32,.10,.09),'w3',.012); box((-.70,Y(.745),ZR+.055),(.24,.012,.05),'glass',.001)
box((-1.02,Y(1.12),ZR+.05),(.08,.2,.06),'w3',.01)
# commander's cupola behind him, lid shut
CX,CY=-.56,Y(1.86)
lathe((CX,CY,ZR),(0,0,1),[(0,.40),(.10,.40),(.14,.36),(.14,.27),(.02,.27)],'w3',40,cap=False); cyl((CX,CY,ZR+.02),(0,0,1),.27,.02,'dark',n=32,ch=.002)
for i in range(6): a=math.radians(20+i*60); box((CX+.32*math.cos(a),CY+.32*math.sin(a),ZR+.165),(.12,.07,.05),'w3',.008,(0,0,a+math.pi/2))
cyl((CX,CY,ZR+.145),(0,0,1),.30,.04,'w3',n=44); box((CX,CY-.30,ZR+.15),(.16,.08,.05),'w3',.012); box((CX+.12,CY+.02,ZR+.19),(.05,.16,.03),'w3',.008)
cyl((-1.02,Y(2.32),ZR+.14),(-.2,-1,0),.11,.10,'w3',n=28); cyl((-1.04,Y(2.215),ZR+.14),(-.2,-1,0),.095,.012,'lamp',n=28)      # spotlight
cyl((-.98,Y(.95),ZR),(0,0,1),.05,.10,'leather',n=16); cyl((-.98,Y(.95),ZR+.1),(0,0,1),.012,.12,'w3',n=10)
# ring collar
lathe((0,PIVL,ZR),(0,0,1),[(0,.92),(.05,.94),(.22,.84),(.24,.80)],'w',64)

# ---------------- turret: faceted, welded
CUR='turret'
ZT0,ZT1=ZR+.24,ZR+.66; P=PIVL
low=[(-.62,P-1.02),(.62,P-1.02),(1.02,P-.34),(1.04,P+.62),(.62,P+1.34),(.30,P+1.54),(-.30,P+1.54),(-.62,P+1.34),(-1.04,P+.62),(-1.02,P-.34)]
def shr(k,dy=0): return [(x*k,P+(y-P)*k+dy) for x,y in low]
a_=[(x,y,ZT0) for x,y in shr(.86)]; b_=[(x,y,ZT0+.17) for x,y in low]; c_=[(x,y,ZT1-(.05 if y<P-.5 else 0)) for x,y in shr(.80,.03)]
n=len(low); mesh(a_+b_+c_,[tuple(range(n))[::-1],tuple(range(2*n,3*n))]+[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in(0,1) for i in range(n)],'w',.012)
ZT=ZT1
# mantlet and the faceted shroud over the gun, tip 1.67 m ahead of the ring centre
box((0,P-.98,ZT0+.20),(.56,.24,.30),'w2',.03); lathe((0,P-1.08,ZT0+.22),(0,-1,.03),[(0,.13),(.10,.17),(.34,.18),(.52,.13),(.59,.09)],'w3',8); cyl((0,P-1.655,ZT0+.237),(0,-1,.03),.045,.012,'dark',n=16,ch=.002)
for s in(-1,1):
    for k in(0,1,2): cyl((s*(.74+.085*k),P-.72+.13*k,ZT0+.22),(s*.45,-1,.35),.045,.20,'w3',n=16); cyl((s*(.74+.085*k)+s*.08,P-.90+.13*k,ZT0+.285),(s*.45,-1,.35),.036,.012,'dark',n=16,ch=.002)
# two hatches, lids open: right one level, left one tipped, as in the photo
for s,ly,lz,ax in((-1,.60,.21,(0,.10,1)),(1,.62,.30,(.30,.62,1))):
    lathe((s*.44,P+.12,ZT),(0,0,1),[(0,.35),(.06,.35),(.09,.32),(.09,.27),(.01,.27)],'w3',40,cap=False); cyl((s*.44,P+.12,ZT+.008),(0,0,1),.27,.012,'dark',n=32,ch=.002)
    cyl((s*.50,P+ly,ZT+lz),ax,.33,.045,'w3',n=44); box((s*.48,P+.46,ZT+.08),(.12,.10,.16),'w3',.012)
    for i in range(4): a=math.radians(200+i*46); box((s*.44+.38*math.cos(a),P+.12+.38*math.sin(a),ZT+.04),(.11,.06,.06),'w3',.008,(0,0,a+math.pi/2))
box((-.28,P-.55,ZT+.05),(.24,.20,.16),'w3',.016); box((-.28,P-.655,ZT+.06),(.17,.012,.09),'glass',.001); box((.30,P-.50,ZT+.03),(.18,.16,.12),'w3',.014)
cyl((-1.0,P+.02,ZT0+.24),(-1,.1,0),.20,.06,'w2',n=36); cyl((-1.06,P+.026,ZT0+.24),(-1,.1,0),.15,.09,'leather',n=36); cyl((-1.15,P+.035,ZT0+.24),(-1,.1,0),.20,.04,'reel',n=36)
for x,y in((-.30,1.10),(.62,-.35)): cyl((x,P+y,ZT),(0,0,1),.05,.12,'leather',n=16)
seam_=box((0,P+.70,ZT+.001),(1.3,.010,.004),'seam',0)
# turret fittings, so it reads as a working turret under the bride: grab rails on both shoulders, searchlight by the gun, beacon, aerial bases with whips, lifting eyes
for s_ in(-1,1):
    tube([(s_*.90,P-.20,ZT-.02),(s_*.93,P-.20,ZT+.07),(s_*.95,P+.58,ZT+.07),(s_*.92,P+.58,ZT-.02)],.016,'w2')
    tube([(s_*.60,P+1.18,ZT-.01),(s_*.62,P+1.22,ZT+.07),(s_*.34,P+1.40,ZT+.07),(s_*.32,P+1.36,ZT-.01)],.016,'w2')
    for y_ in(-.62,1.02): cyl((s_*.70,P+y_,ZT+.02),(0,0,1),.05,.05,'w2',n=14); tube([(s_*.70-.04,P+y_,ZT+.045),(s_*.70,P+y_,ZT+.10),(s_*.70+.04,P+y_,ZT+.045)],.012,'w2')
    cyl((s_*.74,P+.90,ZT+.03),(0,0,1),.06,.07,'leather',n=18); cyl((s_*.74,P+.90,ZT+.09),(0,0,1),.035,.07,'reel',n=14); tube([(s_*.74,P+.90,ZT+.10),(s_*.80,P+1.25,ZT+.55),(s_*.90,P+1.75,ZT+1.0)],.007,'leather')
cyl((.56,P-.86,ZT0+.36),(0,-1,.05),.13,.20,'w3',n=28); cyl((.56,P-.97,ZT0+.366),(0,-1,.05),.105,.012,'lamp',n=28); box((.56,P-.80,ZT0+.24),(.07,.07,.12),'w2',.01)
cyl((-.66,P+.98,ZT+.03),(0,0,1),.075,.06,'leather',n=20); lathe((-.66,P+.98,ZT+.06),(0,0,1),[(0,.062),(.07,.062),(.11,.045),(.125,0)],'beacon',20)
simple('ribbon','#e2708c',.3)
# wedding ribbon across the glacis, from the nose up to both front corners of the roof, with a bow at the nose
CUR='hull'
for s_ in(-1,1):
    tube([(s_*.03,Y(.10),1.31),(s_*.55,Y(.44),1.70),(s_*1.14,Y(.80),1.95)],.062,'ribbon')
    lathe((s_*.20,Y(.06),1.34),(s_*1,.2,0),[(-.08,.03),(-.06,.12),(0,.155),(.06,.12),(.08,.03)],'ribbon',18); tube([(s_*.03,Y(.04),1.30),(s_*.12,Y(-.12),1.16),(s_*.17,Y(-.20),1.02)],.045,'ribbon')
box((0,Y(.06),1.34),(.13,.13,.10),'ribbon',.04)
CUR='turret'

# ---------------- bride: sits on the turret roof between the hatches, gown over the front of it
def cloth(name,col,shade,rough=.45,alpha=1,sheen=.5):
    m,t,b=nodes(name); b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Radius'].default_value=(.05,.03,.02)
    ao=t.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.14; mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; i=[q for q in mx.inputs if q.type=='RGBA']; i[0].default_value=lin(shade); i[1].default_value=lin(col)
    r=t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.95; t.links.new(ao.outputs['AO'],r.inputs[0]); t.links.new(r.outputs[0],mx.inputs[0]); t.links.new(next(o for o in mx.outputs if o.type=='RGBA'),b.inputs['Base Color']); b.inputs['Alpha'].default_value=alpha; MATS[name]=m; return b
cloth('gown','#eed9cb','#8d5f55'); cloth('sash','#c98f8f','#7d4a4c'); cloth('tulle','#f4eeea','#b9a4a0',.6,.46); cloth('lace','#fbf6f0','#c5aea2',.6,.9)
skin=cloth('skin','#d9a07c','#8c5138',.5,1,.1); cloth('hair','#4a2a1a','#1d0f09',.38,1,.2); cloth('rose','#c23a58','#5c1023'); cloth('rose2','#f0a3b0','#a04a5c'); cloth('rose3','#f6e3d0','#b98e76'); cloth('leaf','#4f7a43','#1f3a1c')
simple('gold','#d8a94a',.25,1); simple('lip','#a83242',.4); simple('eye','#1b1512',.3); cloth('blush','#dd8f78','#b56a58')
CUR='bride'; BY=P+.30; ZB=ZT+.02
def surf(f,nu,nv,mat,close=False):
    vs=[f(i/(nu-1) if not close else i/nu,j/(nv-1)) for j in range(nv) for i in range(nu)]; fs=[]
    for j in range(nv-1):
        for i in range(nu if close else nu-1): fs.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    me=bpy.data.meshes.new('s'); me.from_pydata([tuple(v) for v in vs],[],fs); me.update(); o=bpy.data.objects.new('s',me); reg(o,mat,0,True)
    for q in o.data.polygons: q.use_smooth=True
    return o
def ell(c,r,mat,rot=(0,0,0),n=28):
    o=surf(lambda u,v:(r[0]*math.sin(math.pi*v)*math.cos(2*math.pi*u),r[1]*math.sin(math.pi*v)*math.sin(2*math.pi*u),r[2]*math.cos(math.pi*v)),n,n//2+1,mat,True); o.location=c; o.rotation_euler=rot; return o
def limb(pts,rs,mat):
    for a,b,ra,rb in zip(pts,pts[1:],rs,rs[1:]):
        d=V(b)-V(a); lathe(a,d,[(d.length*k/6,ra+(rb-ra)*k/6) for k in range(7)],mat,20)
    for q,r in zip(pts,rs): ell(q,(r,r,r),mat,n=18)
# skirt: a full circle, longer to the front, eleven deep folds that spill over the turret edge
def skirt(u,v):
    a=2*math.pi*u; front=(1-math.sin(a))/2; R=.46+.66*front**1.2; q=v**.85; fold=math.cos(a*13+1.6*math.sin(a*2+.6)+.5*q)
    r=.12+(R-.12)*q*(1+.055*fold*q); z=ZB+.16+.32*(1-q)**1.5+.075*fold*q**.7*(1-.25*q)
    return(r*math.cos(a)*.94,BY+r*math.sin(a),z-max(0,r-.75)*.3)
surf(skirt,390,44,'gown',True)
surf(lambda u,v:(lambda p:(p[0]*(1+.012*v),BY+(p[1]-BY)*(1+.012*v),p[2]+.012))(skirt(u,.94+.06*v)),390,5,'lace',True)      # lace hem
lathe((0,BY,ZB+.36),(0,.10,1),[(0,.150),(.05,.128),(.10,.122),(.22,.150),(.31,.158),(.34,.13)],'gown',36); lathe((0,BY,ZB+.40),(0,.10,1),[(0,.139),(.045,.131)],'sash',36,cap=False)
ell((0,BY+.045,ZB+.71),(.185,.095,.07),'skin'); limb([(0,BY+.05,ZB+.72),(0,BY+.075,ZB+.86)],[.055,.05],'skin')
for s in(-1,1): ell((s*.07,BY-.045,ZB+.62),(.085,.075,.08),'gown')
# head tipped back so the face catches the light
HX,HY,HZ=0,BY+.11,ZB+1.0
ell((HX,HY,HZ),(.118,.140,.120),'skin',(-.35,0,0)); ell((HX,HY+.072,HZ+.012),(.150,.128,.128),'hair',(-.1,0,0)); ell((HX,HY+.21,HZ-.02),(.095,.09,.085),'hair')
for s in(-1,1):
    ell((s*.122,HY+.0,HZ-.01),(.036,.115,.10),'hair',(0,0,s*.14)); ell((s*.128,HY-.12,HZ-.05),(.030,.060,.06),'hair',(0,0,-s*.25))
    ell((s*.044,HY-.038,HZ+.112),(.017,.0125,.008),'eye'); ell((s*.066,HY-.074,HZ+.099),(.024,.018,.006),'blush')
tube([(.034*math.sin(t/6*2.4-1.2),HY-.078-.020*math.cos(t/6*2.4-1.2),HZ+.112) for t in range(7)],.0062,'lip')
for i in range(9):                                                                                         # flower crown
    a=math.radians(2+i*22); ell((HX+.138*math.cos(a),HY+.035+.085*math.sin(a),HZ+.105),(.031,.031,.026),('rose3','rose2','rose')[i%3])
# right arm holds the bouquet in her lap
limb([(-.165,BY+.03,ZB+.70),(-.27,BY-.10,ZB+.52),(-.08,BY-.27,ZB+.47)],[.045,.036,.028],'skin')
BQ=(-.02,BY-.36,ZB+.50)
for i in range(26):
    a=i*2.399; r=.165*math.sqrt(i/26); q=(BQ[0]+r*math.cos(a),BQ[1]+r*math.sin(a),BQ[2]+.10-.9*r*r*3); ell(q,(.044,.044,.036),('rose','rose2','rose3','rose')[i%4],n=14)
for i in range(13): a=i*2*math.pi/13; ell((BQ[0]+.185*math.cos(a),BQ[1]+.185*math.sin(a),BQ[2]+.02),(.055,.020,.012),'leaf',(0,0,a),n=12)
for s in(-1,1): tube([(BQ[0]+s*(.02+.05*math.sin(t*.55)),BQ[1]-.12-t*.034,BQ[2]-.06-t*.006) for t in range(11)],.012,'sash')
# left arm, waving: its own layer, turned about the shoulder
CUR='arm'; SH=(.165,BY+.03,ZB+.70)
limb([SH,(.42,BY-.05,ZB+.84),(.60,BY+.16,ZB+1.06)],[.045,.036,.027],'skin'); ell((.635,BY+.205,ZB+1.09),(.045,.055,.02),'skin',(0,0,-.7))
for k in range(4): a=math.radians(20+k*17); limb([(.645+.02*math.cos(a),BY+.225+.02*math.sin(a),ZB+1.095),(.645+.115*math.cos(a),BY+.225+.115*math.sin(a),ZB+1.105)],[.013,.010],'skin')
limb([(.625,BY+.225,ZB+1.09),(.585,BY+.295,ZB+1.10)],[.014,.011],'skin'); lathe((.565,BY+.12,ZB+1.02),(.5,.6,.6),[(0,.034),(.02,.036),(.03,.034)],'gold',20,cap=False)
# veil: from the crown back along the slipstream
CUR='veil'
def veil(u,v):
    s=(u-.5)*2; w=.10+.44*v**.75; L=1.32; ripple=math.sin(v*7+s*2.2)*.05*v; fold=math.cos(s*13+v*2)*.035*(.25+v)
    return(s*w*(1+.05*math.cos(v*9))+ripple,HY+.02+v*L*(1-.10*s*s)+.018*math.cos(s*24)*(v>.97),HZ+.12-.10*v+fold-.10*s*s*(1-v))
surf(veil,150,70,'tulle'); surf(lambda u,v:veil(u,.955+.045*v),150,4,'lace')
for e in(0,1): surf(lambda u,v:(lambda p:(p[0],p[1],p[2]+.006))(veil(e+(1-2*e)*u*.05,v)),4,70,'lace')
