"""Kettenkrad turntable: frame n of 72, 1280 x 720, composited over the page colour rgb(11,11,9).
usage: python3 turn_kett.py OUTDIR frame[,frame...] [samples] [--threads 3] [--size 1280x720] [--prefix k] [--resume]   (--resume skips frames already finished)
Frame 0 = front three-quarter, nose towards the camera and screen right; 9 = right side, nose right; 27 = rear; 45 = left side;
63 = head on. The rig (camera and lamps) is what turns: the picture is the same as turning the vehicle under a fixed rig, but the
paint stays put and the scene is only built once."""
import sys, os, math, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, Matrix
import numpy as np
from PIL import Image
PAGE=(11,11,9); N=72; LENS=70; ELEV=12; DIST=7.75; AIM=.555; POOL=(25,22.5,19.5)
def look(o,at): o.rotation_euler=(V(at)-o.location).to_track_quat('-Z','Y').to_euler()
def rig():
    """built facing the right side (camera on -X); returns the empty that carries it"""
    S=bpy.context.scene; e=bpy.data.objects.new('rig',None); S.collection.objects.link(e)
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); c.data.lens=LENS; c.data.sensor_width=36; a=math.radians(ELEV); c.location=(-DIST*math.cos(a),0,AIM+DIST*math.sin(a)); look(c,(0,0,AIM)); S.camera=c
    def area(n,loc,at,w,h,p,col):
        l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=h; l.energy=p; l.color=col; o=bpy.data.objects.new(n,l); o.location=loc; look(o,at); o.visible_camera=False; o.parent=e; S.collection.objects.link(o)
    # screen left is +Y here, towards the camera is -X
    area('key',(-3.4,3.0,4.0),(0,-.1,.55),2.6,2.0,350,(1,.955,.89))
    area('fill',(-4.4,-3.6,.9),(0,0,.4),3.4,2.2,135,(.74,.85,1))
    area('rim',(3.4,-1.6,2.9),(0,0,.7),3.2,.7,430,(1,.90,.78))
    area('rim2',(2.8,3.6,2.2),(0,.4,.7),1.6,.8,150,(1,.92,.82))
    area('low',(-3.6,-.2,.28),(0,0,.42),3.2,.35,34,(1,.95,.88))                                            # soft, low: opens up the hull side above the track
    area('top',(.4,0,4.6),(0,0,0),3.4,1.2,70,(.92,.95,1))
    l=bpy.data.lights.new('well','AREA'); l.size=.22; l.energy=1.6; l.color=(1,.95,.88); o=bpy.data.objects.new('well',l); o.location=(0,-.18,1.22); o.visible_camera=False; S.collection.objects.link(o)     # into the driver's well, stays with the vehicle
    c.parent=e
    return e
def setup(spp=20,thr=3,size=(1280,720)):
    S=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name in('Cube','Light','Camera'): bpy.data.objects.remove(o)
    import kettenkrad
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.75,.86,1,1); b.inputs[1].default_value=.035
    me=bpy.data.meshes.new('floor'); k=48; me.from_pydata([(2.0*math.cos(math.tau*i/k),2.6*math.sin(math.tau*i/k),0) for i in range(k)],[],[tuple(range(k))]); f=bpy.data.objects.new('floor',me); f.is_shadow_catcher=True
    # two view layers: the vehicle alone at full quality, then the floor shadow alone, small and cheap
    veh=bpy.data.collections.new('vehicle'); flo=bpy.data.collections.new('floor'); S.collection.children.link(veh); S.collection.children.link(flo); flo.objects.link(f)
    for o in kettenkrad.PARTS: [c_.objects.unlink(o) for c_ in list(o.users_collection)]; veh.objects.link(o)
    A=S.view_layers[0]; A.name='vehicle'; B=S.view_layers.new('shadow'); A.layer_collection.children['floor'].exclude=True; B.layer_collection.children['vehicle'].indirect_only=True; B.samples=8
    S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.samples=spp; C.use_adaptive_sampling=True; C.use_light_tree=False; C.adaptive_threshold=.05; C.adaptive_min_samples=8; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_prefilter='FAST'
    C.max_bounces=3; C.diffuse_bounces=2; C.glossy_bounces=2; C.transmission_bounces=0; C.transparent_max_bounces=4; C.caustics_reflective=C.caustics_refractive=False; C.sample_clamp_indirect=4; C.filter_width=1.35; C.seed=7
    S.render.use_persistent_data=True; S.render.threads_mode='FIXED'; S.render.threads=thr; S.render.film_transparent=True; S.render.dither_intensity=0; S.render.resolution_x,S.render.resolution_y=size; S.render.resolution_percentage=100
    S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.38
    S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='16'
    return rig()
def comp(src,shad,dst):
    """vehicle over its floor shadow over the page colour; the shadow fades out well inside the frame, so the edge is the page colour exactly"""
    im=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32); h,w=im.shape[:2]; al=np.clip((im[...,3:]/255-.045)/.93,0,1); page=np.array(PAGE,np.float32)
    sh=Image.open(shad).convert('RGBA').getchannel('A').resize((w,h),Image.BICUBIC); sh=np.asarray(sh).astype(np.float32)/255
    x=np.minimum(np.arange(w),np.arange(w)[::-1])/w; y=np.minimum(np.arange(h),np.arange(h)[::-1])/h; g=lambda t,k:np.clip((t-.01)/k,0,1)
    m=np.minimum.outer(g(y,.08),g(x,.08)); m=m*m*(3-2*m)
    # a faint pool of light on the floor: fixed ellipse round the turning centre, back to the page colour well inside the frame
    a=math.radians(ELEV); px=w*LENS/36/DIST; cy=h/2+AIM*math.cos(a)*px; X,Y_=np.meshgrid(np.arange(w)-w/2,np.arange(h)-cy); r=np.sqrt((X/(w*.455))**2+(Y_/(h*.205))**2); gl=np.clip((1-r)/.8,0,1); gl=gl*gl*(3-2*gl); sh=np.clip((sh-.30)/.62,0,1)**1.3*m
    rnd=(np.random.default_rng(3).random((h,w))-.5)*np.clip(np.maximum(gl,sh)*12,0,1); fl=page*(1-.45*sh)[...,None]+np.array(POOL,np.float32)*(gl*(1-sh))[...,None]+rnd[...,None]
    o=im[...,:3]*al+fl*(1-al); o=np.clip(o+.5,0,255).astype(np.uint8); Image.fromarray(o).save(dst+'.tmp','PNG'); os.replace(dst+'.tmp',dst)
    e=np.concatenate([o[0],o[-1],o[:,0],o[:,-1]]); assert (e==np.array(PAGE)).all(),'edge is not the page colour'
    v=al[...,0]>.05; xs=np.where(v.any(0))[0]; ys=np.where(v.any(1))[0]; return (xs[0]/w,xs[-1]/w,ys[0]/h,ys[-1]/h)
def render(e,n,out,pre='k'):
    S=bpy.context.scene; e.rotation_euler=(0,0,math.radians(45-360*n/N)); t=time.time(); A,B=S.view_layers['vehicle'],S.view_layers['shadow']; f=[]
    for l,pc in((A,100),(B,40)):
        A.use=l==A; B.use=l==B; S.render.resolution_percentage=pc; p=os.path.join(out,f'raw_{l.name}_{n:02d}.png'); S.render.filepath=p; bpy.ops.render.render(write_still=True); f.append(p)
        if l==A: ta=time.time()-t
    dt=time.time()-t; b=comp(*f,os.path.join(out,f'{pre}{n:02d}.png')); [os.remove(p) for p in f]; print(f'frame {n:02d}  {dt:.1f} s (vehicle {ta:.1f})  box x {b[0]:.3f}-{b[1]:.3f} ({b[1]-b[0]:.3f}) y {b[2]:.3f}-{b[3]:.3f}',flush=True); return dt
if __name__=='__main__':
    A=sys.argv[1:]; opt=lambda k,d:A[A.index(k)+1] if k in A else d
    out=A[0]; os.makedirs(out,exist_ok=True); fr=range(N) if A[1]=='all' else [int(x) for x in A[1].split(',')]; spp=int(A[2]) if len(A)>2 and A[2].isdigit() else 20; pre=opt('--prefix','k')
    if '--resume' in A: fr=[n for n in fr if not os.path.exists(os.path.join(out,f'{pre}{n:02d}.png'))]
    if not len(fr): print('nothing left to render'); sys.exit()
    t=time.time(); e=setup(spp,int(opt('--threads','3')),tuple(int(x) for x in opt('--size','1280x720').split('x'))); print(f'scene built in {time.time()-t:.1f} s',flush=True); T=[render(e,n,out,pre) for n in fr]; print(f'{len(T)} frames, mean {sum(T)/len(T):.1f} s a frame')
