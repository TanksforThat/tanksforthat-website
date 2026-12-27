import bpy,sys,math
S='/home/user/tanksforthat-website/work/scan/';src,tag=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=S+src);sc=bpy.context.scene
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt=m.node_tree;tex=[n for n in nt.nodes if n.type=='TEX_IMAGE']
    if tex and not any(n.type=='EMISSION' for n in nt.nodes):
        e=nt.nodes.new('ShaderNodeEmission');nt.links.new(tex[0].outputs[0],e.inputs[0]);out=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0];nt.links.new(e.outputs[0],out.inputs[0])
sc.render.engine='BLENDER_EEVEE';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.66,1);sc.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=40
tg=bpy.data.objects.new('t',None);sc.collection.objects.link(tg);tg.location=(0,0,1.2);k=cam.constraints.new('TRACK_TO');k.target=tg
sc.render.resolution_x=960;sc.render.resolution_y=560
V=[(-35,8,13),(-145,8,13),(35,8,13),(145,8,13),(-90,5,12),(0,6,12),(180,10,12),(-60,40,15)]
for n,(az,el,d) in enumerate(V):
    a,e=math.radians(az),math.radians(el);cam.location=(d*math.cos(a)*math.cos(e),d*math.sin(a)*math.cos(e),1.2+d*math.sin(e));sc.render.filepath=S+f'p_{tag}_{n}.png';bpy.ops.render.render(write_still=True)
