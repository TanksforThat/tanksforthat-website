"""v3: v2 plus built shells behind the scan (hull, turret, belly) and painted built parts."""
import bpy,bmesh,math,numpy as np
from scipy.spatial import ConvexHull
S='/home/user/tanksforthat-website/work/scan/'
bpy.ops.wm.open_mainfile(filepath=S+'v2.blend');o=bpy.data.objects['scan'];me=o.data
co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
# ground scraps: low, and not under the tank's own footprint edge (tracks stay)
X0=2.9
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x>X0+.03 and v.co.z<1.40],context='VERTS');bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<.07 and f.normal.z>.6],context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.verts.ensure_lookup_table();seen=set();low=[]
for v in bm.verts:
    if v in seen: continue
    st=[v];isl=[];seen.add(v)
    while st:
        a=st.pop();isl.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b);st.append(b)
    if max(q.co.z for q in isl)<.3 or len(isl)<300: low+=isl
bmesh.ops.delete(bm,geom=low,context='VERTS');bm.to_mesh(me);bm.free()
lm=bpy.data.objects['scan_left'].data;bm=bmesh.new();bm.from_mesh(me)
for v in bm.verts: v.co.y=-v.co.y
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>2.62],context='VERTS');bmesh.ops.reverse_faces(bm,faces=bm.faces[:]);bm.to_mesh(lm);bm.free()
img=bpy.data.images[0];px=np.empty(img.size[0]*img.size[1]*4,np.float32);img.pixels.foreach_get(px);px=px.reshape(img.size[1],img.size[0],4)[...,:3];px=np.where(px<.04045,px/12.92,((px+.055)/1.055)**2.4)   # stored values are sRGB
uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);lv=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',lv)
co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
sel=(co[lv,2]>1.0)&(co[lv,2]<1.7)&(co[lv,1]<-1.6);u=uv[sel];c=px[(u[:,1]*(img.size[1]-1)).astype(int).clip(0,img.size[1]-1),(u[:,0]*(img.size[0]-1)).astype(int).clip(0,img.size[0]-1)]
base=np.median(c,0);lo,hi=np.percentile(c,[20,85],0);print('paint colour (linear)',base.round(3),lo.round(3),hi.round(3))
def paint(name,base,lo,hi):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;N=t.nodes.new;L=t.links.new;t.nodes.clear();out=N('ShaderNodeOutputMaterial')
    g=N('ShaderNodeNewGeometry');n1=N('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=1.6;n1.inputs['Detail'].default_value=8;n1.inputs['Roughness'].default_value=.65;L(g.outputs['Position'],n1.inputs['Vector'])
    r1=N('ShaderNodeValToRGB');r1.color_ramp.elements[0].position=.38;r1.color_ramp.elements[0].color=(*lo,1);r1.color_ramp.elements[1].position=.66;r1.color_ramp.elements[1].color=(*hi,1);L(n1.outputs[0],r1.inputs[0])
    n2=N('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=38;n2.inputs['Detail'].default_value=6;L(g.outputs['Position'],n2.inputs['Vector'])
    r2=N('ShaderNodeValToRGB');r2.color_ramp.elements[0].position=.66;r2.color_ramp.elements[0].color=(0,0,0,1);r2.color_ramp.elements[1].position=.8;r2.color_ramp.elements[1].color=(1,1,1,1);L(n2.outputs[0],r2.inputs[0])
    mx=N('ShaderNodeMixRGB');mx.inputs[2].default_value=(.11,.05,.025,1);L(r2.outputs[0],mx.inputs[0]);L(r1.outputs[0],mx.inputs[1])
    e=N('ShaderNodeEmission');L(mx.outputs[0],e.inputs[0]);L(e.outputs[0],out.inputs[0]);m['built']=1;return m
PAINT=paint('b_paint2',base,lo*.8,base*1.05);ROOF=paint('b_roof',base*.8,lo*.7,hi*.85)
def flat(name,col):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);t.links.new(e.outputs[0],out.inputs[0]);return m
DARK=flat('b_dark2',(.012,.011,.01));CANVAS=flat('b_canvas2',(.02,.019,.017))
for ob in bpy.data.objects:
    if ob.name.startswith('barrel'): ob.data.materials[0]=PAINT
    elif ob.name.startswith('boot'): ob.data.materials[0]=CANVAS
    elif ob.name.startswith('bore'): ob.data.materials[0]=DARK
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
def vcols(me,img):
    px=np.empty(img.size[0]*img.size[1]*4,np.float32);img.pixels.foreach_get(px);px=px.reshape(img.size[1],img.size[0],4)[...,:3];px=np.where(px<.04045,px/12.92,((px+.055)/1.055)**2.4)
    uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);lv=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',lv)
    c=np.zeros((len(me.vertices),3));c[lv]=px[(uv[:,1]*(img.size[1]-1)).astype(int).clip(0,img.size[1]-1),(uv[:,0]*(img.size[0]-1)).astype(int).clip(0,img.size[0]-1)];return c
vc=vcols(me,img)
with bpy.data.libraries.load(S+'front.blend') as (src,dst): dst.objects=['front']
fr=dst.objects[0];bpy.context.scene.collection.objects.link(fr);fm=fr.data;fimg=[n for n in fm.materials[0].node_tree.nodes if n.type=='TEX_IMAGE'][0].image
fco=np.empty(len(fm.vertices)*3);fm.vertices.foreach_get('co',fco);fco=fco.reshape(-1,3);fvc=vcols(fm,fimg)
# tint: where the old drone nose and the walk nose show the same metal
old=np.load(S+'crop2_v.npy').astype(float);old[:,1]-=1.79
ref=co[(co[:,0]>1.8)&(co[:,1]<-1.5)&(co[:,2]>.95)&(co[:,2]<1.7)];refc=vc[(co[:,0]>1.8)&(co[:,1]<-1.5)&(co[:,2]>.95)&(co[:,2]<1.7)]
wsel=(fco[:,1]<-1.5)&(fco[:,2]>.95)&(fco[:,2]<1.7)&(fco[:,0]<3.6);gain=np.median(refc,0)/np.maximum(np.median(fvc[wsel],0),1e-4);print('tint for the walk picture',gain.round(3),'from',int(wsel.sum()),'points')
t=fm.materials[0].node_tree;tex=[n for n in t.nodes if n.type=='TEX_IMAGE'][0];out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0];mx=t.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[2].default_value=(*gain,1);e=t.nodes.new('ShaderNodeEmission');t.links.new(tex.outputs[0],mx.inputs[1]);t.links.new(mx.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],out.inputs[0])
co=np.vstack([co,fco]);vc=np.vstack([vc,fvc*gain])
fl=fr.copy();fl.data=fm.copy();fl.name='front_left';bpy.context.scene.collection.objects.link(fl);bm=bmesh.new();bm.from_mesh(fl.data)
for v in bm.verts: v.co.y=-v.co.y
bmesh.ops.reverse_faces(bm,faces=bm.faces[:]);bm.to_mesh(fl.data);bm.free()
def vmat(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();out=t.nodes.new('ShaderNodeOutputMaterial');a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='col';e=t.nodes.new('ShaderNodeEmission');t.links.new(a.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],out.inputs[0]);m['built']=1;return m
VM=vmat('b_fill')
def fill_shell(name,P,C,a0,a1,b0,b1,to3,cell=.025,drop=.035,blur=2.0):
    """a surface behind the scan: the scan's own depth over a grid, gaps filled from their edges and smoothed, then set back by `drop`"""
    na,nb=int((a1-a0)/cell),int((b1-b0)/cell);ia=((P[:,0]-a0)/cell).astype(int);ib=((P[:,1]-b0)/cell).astype(int);ok=(ia>=0)&(ia<na)&(ib>=0)&(ib<nb);ia,ib,h,C=ia[ok],ib[ok],P[ok,2],C[ok]
    H=np.full((na,nb),-np.inf);np.maximum.at(H,(ia,ib),h);top=h>=H[ia,ib]-.02;Cs=np.zeros((na,nb,3));Cn=np.zeros((na,nb));np.add.at(Cs,(ia[top],ib[top]),C[top]);np.add.at(Cn,(ia[top],ib[top]),1)
    have=np.isfinite(H);inside=ndi.binary_erosion(ndi.binary_fill_holes(ndi.binary_closing(np.pad(have,12),iterations=10)),iterations=2)[12:-12,12:-12]
    idx=ndi.distance_transform_edt(~have,return_distances=False,return_indices=True);Hf=H[idx[0],idx[1]];Cf=(Cs/np.maximum(Cn,1)[...,None])[idx[0],idx[1]]
    Hs=ndi.gaussian_filter(ndi.median_filter(Hf,7),blur);Hs=np.where(have,np.minimum(Hs,H),Hs)-drop;Cb=np.stack([ndi.gaussian_filter(Cf[...,k],5) for k in range(3)],-1);Cb=np.where(have[...,None],Cb,.45*Cb+.55*base*.85);rng=np.random.default_rng(3);nz=sum(ndi.zoom(rng.random((na//k+2,nb//k+2)),k,order=3)[:na,:nb]*w for k,w in((40,.5),(12,.3),(4,.2)));Cb=Cb*(.82+.36*nz)[...,None]
    vid=-np.ones((na,nb),int);V=[];col=[]
    for i in range(na):
        for j in range(nb):
            if inside[i,j]: vid[i,j]=len(V);V.append(to3(a0+(i+.5)*cell,b0+(j+.5)*cell,Hs[i,j]));col.append(Cb[i,j])
    F=[(vid[i,j],vid[i+1,j],vid[i+1,j+1],vid[i,j+1]) for i in range(na-1) for j in range(nb-1) if vid[i,j]>=0 and vid[i+1,j]>=0 and vid[i+1,j+1]>=0 and vid[i,j+1]>=0]
    mm=bpy.data.meshes.new(name);mm.from_pydata(V,[],F);mm.update();ca=mm.color_attributes.new('col','FLOAT_COLOR','POINT');ca.data.foreach_set('color',np.hstack([np.array(col),np.ones((len(col),1))]).ravel())
    for f in mm.polygons: f.use_smooth=True
    ob=bpy.data.objects.new(name,mm);bpy.context.scene.collection.objects.link(ob);mm.materials.append(VM);print(name,len(V),'verts, gaps filled',int((inside&~have).sum()),'of',int(inside.sum()));return ob
both=np.vstack([co,co*[1,-1,1]]);cb=np.vstack([vc,vc]);up=both[:,2]>.95;mast=(both[:,2]>2.62)
m=up&~mast;fill_shell('top_fill',both[m][:,[0,1,2]],cb[m],-3.8,4.1,-1.5,1.5,lambda a,b,h:(a,b,h),drop=.045)
m=(both[:,0]>2.6)&(both[:,2]>.55)&(both[:,2]<1.9);fill_shell('nose_fill',both[m][:,[1,2,0]],cb[m],-1.55,1.55,.6,1.85,lambda a,b,h:(h,a,b),drop=.05)
m=(both[:,0]<-2.6)&(both[:,2]>.55)&(both[:,2]<1.95);Pr=both[m][:,[1,2,0]].copy();Pr[:,2]*=-1;fill_shell('tail_fill',Pr,cb[m],-1.55,1.55,.6,1.9,lambda a,b,h:(-h,a,b),drop=.05)
def box(name,lo,hi,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=[(a+b)/2 for a,b in zip(lo,hi)]);b=bpy.context.object;b.scale=[b-a for a,b in zip(lo,hi)];b.name=name;b.data.materials.append(m);return b
box('belly',(-3.3,-1.15,.42),(3.35,1.15,.95),DARK)
bpy.ops.wm.save_as_mainfile(filepath=S+'v4.blend')
