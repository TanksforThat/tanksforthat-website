"""The nose from the ground-level walk clip, placed in the drone scan's frame, trimmed to measured surfaces and tinted to match. Writes front.blend."""
import bpy,bmesh,numpy as np,trimesh
from mathutils import Matrix
from scipy.spatial import cKDTree
S='/home/user/tanksforthat-website/work/scan/';M=np.load(S+'walk_T.npy');X0=2.9
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=S+'wmvs/tex.obj',forward_axis='Y',up_axis='Z')
o=bpy.context.selected_objects[0];o.name='front';o.matrix_world=Matrix(M.tolist());bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);me=o.data
D=np.asarray(trimesh.load(S+'wmvs/scene_dense.ply',process=False).vertices);D=(D@M[:3,:3].T)+M[:3,3];D=D[(D[:,0]>X0-.4)&(D[:,0]<5)&(np.abs(D[:,1])<2.3)&(D[:,2]>0)&(D[:,2]<2.2)];tree=cKDTree(D);print('walk dense pts at the front',len(D))
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x<X0 or v.co.x>4.6 or v.co.y>.02 or v.co.y<-1.95 or v.co.z<.06 or v.co.z>1.45],context='VERTS');bm.faces.ensure_lookup_table()
cen=np.array([f.calc_center_median()[:] for f in bm.faces]);d,_=tree.query(cen);bad=[f for f,k in zip(bm.faces,d) if k>.04 or max(e.calc_length() for e in f.edges)>.12];print('faces',len(bm.faces),'unsupported',len(bad))
bmesh.ops.delete(bm,geom=bad,context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bm.verts.ensure_lookup_table();seen=set();junk=[]
for v in bm.verts:
    if v in seen: continue
    st=[v];isl=[];seen.add(v)
    while st:
        a=st.pop();isl.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b);st.append(b)
    if len(isl)<300 or max(q.co.z for q in isl)<.3: junk+=isl
bmesh.ops.delete(bm,geom=junk,context='VERTS');bm.to_mesh(me);bm.free()
co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);print('front verts',len(co),'y range',co[:,1].min().round(2),co[:,1].max().round(2))
bpy.data.images[0].pack();bpy.ops.wm.save_as_mainfile(filepath=S+'front.blend')
