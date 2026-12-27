"""The scanned Chieftain turning on its own centre: 72 frames, 1280 x 720, on a plain dark floor in the site's colours.
(A first version stood it in a still of the yard; the camera height, the scale and what stood in front of what could not be made to agree, so the setting is plain.)
Two renders a frame: the tank in its filmed colours, unlit; then everything as plain clay under a soft overhead light, which gives the floor with the tank's
shadow on it and a shading map that puts some form back on the tank, most of all on the built parts, which have no light of their own.
usage: python3 turn_chief.py OUTDIR frame[,frame...]|all [--resume]   then hero_media.py OUTDIR chief"""
import bpy,bmesh,sys,os,math,numpy as np
from PIL import Image
S='/home/user/tanksforthat-website/work/scan/';N=72;CAM_H,DIST,LENS=1.9,21.5,56;PIV=.6;LIFT=-.075   # turn about the turret ring; the scan's tracks end 7.5 cm above its ground
BG=(.0033,.0037,.0027)                                                                             # the page's own near-black, linear
def setup():
    bpy.ops.wm.open_mainfile(filepath=S+'v4.blend');sc=bpy.context.scene
    for o in list(sc.objects):
        if o.type=='MESH' and o.name.startswith(('scan','front')):
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<.1 and abs(v.co.y)<1.15],context='VERTS');bm.to_mesh(o.data);bm.free()
    piv=bpy.data.objects.new('pivot',None);sc.collection.objects.link(piv);piv.location=(PIV,0,0);bpy.context.view_layer.update()
    for o in list(sc.objects):
        if o is not piv and o.parent is None: o.parent=piv;o.matrix_parent_inverse=piv.matrix_world.inverted()
    piv.location=(0,0,LIFT)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=1280,720;sc.view_settings.view_transform='Standard';sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.filter_width=1.6
    # light: a soft dome, brightest overhead; the camera itself sees the page colour
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N_=t.nodes.new;L=t.links.new;out=N_('ShaderNodeOutputWorld');tc=N_('ShaderNodeTexCoord');sp=N_('ShaderNodeSeparateXYZ');L(tc.outputs['Generated'],sp.inputs[0])
    mr=N_('ShaderNodeMapRange');mr.inputs[1].default_value=-.1;mr.inputs[2].default_value=1;mr.inputs[3].default_value=.25;mr.inputs[4].default_value=1.6;L(sp.outputs[2],mr.inputs[0])
    dome=N_('ShaderNodeBackground');L(mr.outputs[0],dome.inputs[1]);cam_=N_('ShaderNodeBackground');cam_.inputs[0].default_value=(*BG,1);lp=N_('ShaderNodeLightPath');mx=N_('ShaderNodeMixShader');L(lp.outputs['Is Camera Ray'],mx.inputs[0]);L(dome.outputs[0],mx.inputs[1]);L(cam_.outputs[0],mx.inputs[2]);L(mx.outputs[0],out.inputs[0])
    # floor: a lit pool of dark concrete under the tank that falls away into the page colour
    bpy.ops.mesh.primitive_plane_add(size=160);g=bpy.context.object;g.name='ground';m=bpy.data.materials.new('floor');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N_=t.nodes.new;L=t.links.new;out=N_('ShaderNodeOutputMaterial')
    geo=N_('ShaderNodeNewGeometry');ln=N_('ShaderNodeVectorMath');ln.operation='LENGTH';L(geo.outputs['Position'],ln.inputs[0]);fr=N_('ShaderNodeMapRange');fr.inputs[1].default_value=4.5;fr.inputs[2].default_value=15;fr.inputs[3].default_value=1;fr.inputs[4].default_value=0;fr.interpolation_type='SMOOTHERSTEP';L(ln.outputs['Value'],fr.inputs[0])
    nz=N_('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.3;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.7;L(geo.outputs['Position'],nz.inputs['Vector']);cr=N_('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=(.030,.029,.026,1);cr.color_ramp.elements[1].color=(.062,.060,.054,1);L(nz.outputs[0],cr.inputs[0])
    d=N_('ShaderNodeBsdfDiffuse');L(cr.outputs[0],d.inputs[0]);e=N_('ShaderNodeEmission');e.inputs[0].default_value=(*BG,1);mx=N_('ShaderNodeMixShader');L(fr.outputs[0],mx.inputs[0]);L(e.outputs[0],mx.inputs[1]);L(d.outputs[0],mx.inputs[2]);L(mx.outputs[0],out.inputs[0]);g.data.materials.append(m)
    clay=bpy.data.materials.new('clay');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.8,.8,.8,1);clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=LENS;cam.location=(0,-DIST,CAM_H)
    tg=bpy.data.objects.new('aim',None);sc.collection.objects.link(tg);tg.location=(0,0,1.45);k=cam.constraints.new('TRACK_TO');k.target=tg
    tank=[o for o in sc.objects if o.type=='MESH' and o is not g];return sc,piv,g,tank,clay,[[s.material for s in o.material_slots] for o in tank]
def render(sc,piv,g,tank,clay,own,n,out):
    piv.rotation_euler=(0,0,math.radians(-38-360*n/N));f=[]
    for k in (0,1):
        g.hide_render=k==0;sc.render.film_transparent=k==0;sc.cycles.samples=(16,56)[k]
        for o,ms in zip(tank,own):
            for sl,m in zip(o.material_slots,ms): sl.material=clay if k else m
        p=os.path.join(out,f'raw{k}_{n:02d}.png');sc.render.filepath=p;bpy.ops.render.render(write_still=True);f.append(p)
    col=np.asarray(Image.open(f[0]).convert('RGBA')).astype(np.float32)/255;a=col[...,3:];cl=np.asarray(Image.open(f[1]).convert('RGB')).astype(np.float32)/255
    s=cl.mean(-1,keepdims=True);shade=np.clip(.56+.72*s,0,1.15)           # clay brightness -> how much of the filmed colour shows: darker in hollows and underneath
    o=col[...,:3]*shade*a+cl*(1-a);Image.fromarray(np.clip(o*255+.5,0,255).astype(np.uint8)).save(os.path.join(out,f't{n:02d}.png'));print('frame',n,flush=True)
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True);fr=range(N) if sys.argv[2]=='all' else [int(x) for x in sys.argv[2].split(',')]
    if '--resume' in sys.argv: fr=[n for n in fr if not os.path.exists(os.path.join(out,f't{n:02d}.png'))]
    A=setup();[render(*A,n,out) for n in fr]
