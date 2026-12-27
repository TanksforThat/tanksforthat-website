"""v1 of the whole Chieftain: the scanned right half mirrored about the centre line found from the rear plate (y=CY)."""
import bpy,bmesh,math,sys
S='/home/user/tanksforthat-website/work/scan/';CY=1.79
bpy.ops.wm.open_mainfile(filepath=S+'crop2.blend');o=bpy.data.objects['scan']
bm=bmesh.new();bm.from_mesh(o.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.y>CY+.02 or v.co.y<-.25 or v.co.z<.04 or v.co.x<-4.2 or v.co.x>4.6],context='VERTS')
# loose crumbs
bm.verts.ensure_lookup_table();seen=set();big=[]
for v in bm.verts:
    if v in seen: continue
    st=[v];isl=[];seen.add(v)
    while st:
        a=st.pop();isl.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b);st.append(b)
    if len(isl)<2000: big+=isl
bmesh.ops.delete(bm,geom=big,context='VERTS');bm.to_mesh(o.data);bm.free()
o.location.y=-CY;bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply(location=True)
m=o.modifiers.new('mir','MIRROR');m.use_axis=(False,True,False);m.use_clip=True;m.merge_threshold=.03
bpy.ops.wm.save_as_mainfile(filepath=S+'v1.blend')
