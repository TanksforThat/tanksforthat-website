"""v2: only the measured surfaces of the scan (right half), mirrored by hand so one-off fittings are not doubled, plus the built gun."""
import bpy,bmesh,math,numpy as np
from mathutils import Vector,Matrix
S='/home/user/tanksforthat-website/work/scan/'
bpy.ops.wm.open_mainfile(filepath=S+'v1.blend');o=bpy.data.objects['scan'];o.modifiers.clear();me=o.data
sup=np.load(S+'support.npy');bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
bad=[f for f in bm.faces if sup[f.index]>.04 or max(e.calc_length() for e in f.edges)>.14]
print('faces',len(bm.faces),'unsupported',len(bad));bmesh.ops.delete(bm,geom=bad,context='FACES')
# junk around the gun root (the canvas boot comes back as a built part) and crumbs
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.x>2.25 and v.co.z>1.62 and v.co.y>-.75) or not v.link_faces],context='VERTS')
bm.verts.ensure_lookup_table();seen=set();small=[]
for v in bm.verts:
    if v in seen: continue
    st=[v];isl=[];seen.add(v)
    while st:
        a=st.pop();isl.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b);st.append(b)
    if len(isl)<400: small+=isl
bmesh.ops.delete(bm,geom=small,context='VERTS');bm.to_mesh(me);bm.free()
# the other side: a mirrored copy without the sensor mast, which stands right of centre only
c=o.copy();c.data=me.copy();c.name='scan_left';bpy.context.scene.collection.objects.link(c)
bm=bmesh.new();bm.from_mesh(c.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>2.62],context='VERTS')
for v in bm.verts: v.co.y=-v.co.y
bmesh.ops.reverse_faces(bm,faces=bm.faces[:]);bm.to_mesh(c.data);bm.free()
# ---- built parts
def mat(name,col,rough=.75):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m
PAINT=mat('b_paint',(.235,.29,.29));CANVAS=mat('b_canvas',(.012,.011,.009),.95);DARK=mat('b_dark',(.01,.01,.01),.6)
def lathe(p,prof,m,n=40,pitch=0.0,name='lathe'):
    """rings along +x from p; prof is (distance, radius); pitch tilts the axis up (radians)"""
    bm=bmesh.new();rings=[]
    for d,r in prof: rings.append([bm.verts.new((d,r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n))) for i in range(n)])
    for a,b in zip(rings,rings[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(rings[0][::-1]);bm.faces.new(rings[-1])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);me.materials.append(m)
    for f in me.polygons: f.use_smooth=len(f.vertices)==4
    ob.location=p;ob.rotation_euler=(0,-pitch,0);return ob
# the gun, after the owner's ground-level footage: a ribbed canvas boot at the root, a sleeved barrel with strap collars, the fume extractor near mid-length, a collar at the muzzle, a few degrees of elevation
GX,GZ,PIT=2.12,1.95,math.radians(3.0);LB=4.38
at=lambda d:(GX+d*math.cos(PIT),0,GZ+d*math.sin(PIT))
boot=[(0,.215)];d=0
while d<.78:
    r=.21-.07*d/.78;boot+=[(d+.02,r+.016),(d+.045,r+.016),(d+.065,r)];d+=.065
lathe(at(-.18),boot+[(d+.03,.118)],CANVAS,28,PIT,'boot')
r0,r1=.112,.094;R=lambda t:r0+(r1-r0)*t;prof=[(0,r0)]
def collar(a,w=.035,h=.007):
    global prof
    prof+=[(a*LB-.001,R(a)),(a*LB,R(a)+h),(a*LB+w,R(a)+h),(a*LB+w+.001,R(a))]
collar(.03);collar(.17);collar(.31)
prof+=[(.405*LB,R(.405)),(.415*LB,.137),(.59*LB,.137),(.60*LB,R(.60))]            # fume extractor
collar(.66);collar(.80);prof+=[(.955*LB,R(.955)),(.957*LB,.108),(LB-.008,.108),(LB,.1)]   # muzzle collar
lathe(at(.62),prof,PAINT,40,PIT,'barrel')
lathe(at(.62+LB-.004),[(0,.064),(.012,.064)],DARK,20,PIT,'bore')
bpy.ops.wm.save_as_mainfile(filepath=S+'v2.blend')
