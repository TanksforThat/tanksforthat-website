"""The Kettenkrad turning on the spot in the Tanks-Alot field: frame n of 72, 1280 x 720, over a still from the owner's drone film.
The camera and the sun stand still and the vehicle turns, so the light, the shadow and the field agree in every frame.
PLATE is made here from the drone film: kett_field.py plate FILM.mp4 PLATE.png PLATE43.png. --still renders one 2000 x 1500 picture for the tiles (OUT is the file).
usage: python3 kett_field.py PLATE.png OUTDIR frame[,frame...]|all [samples] [--threads 3] [--resume]"""
import sys, os, math, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import turn_kett as T, bpy
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from mathutils import Vector as V
T.LENS=45; T.ELEV=6.5; T.DIST=6.7; T.AIM=.60
SUN=(50,48); N=T.N                      # height, and bearing from straight behind the camera (screen right is positive)
def setup(spp,thr,size=(1280,720)):
    e=T.setup(spp,thr,size); S=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type=='LIGHT' and o.name!='well': bpy.data.objects.remove(o)
    b=next(n for n in S.world.node_tree.nodes if n.type=='BACKGROUND'); nt=S.world.node_tree       # sky above, lit grass and mud below
    g=nt.nodes.new('ShaderNodeTexCoord'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); m=nt.nodes.new('ShaderNodeMapRange'); m.inputs[1].default_value=-1; nt.links.new(g.outputs['Generated'],s.inputs[0]); nt.links.new(s.outputs[2],m.inputs[0]); nt.links.new(m.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs[0])
    c=r.color_ramp; c.elements[0].position=.46; c.elements[0].color=(.13,.12,.06,1); c.elements[1].position=.54; c.elements[1].color=(.80,.86,.95,1); x=c.elements.new(1); x.color=(.30,.48,.85,1); b.inputs[1].default_value=1.15
    l=bpy.data.lights.new('sun','SUN'); l.energy=5.2; l.angle=.012; l.color=(1,.94,.84); o=bpy.data.objects.new('sun',l); S.collection.objects.link(o); o.parent=e
    h,a=(math.radians(v) for v in SUN); d=V((-math.cos(a)*math.cos(h),-math.sin(a)*math.cos(h),math.sin(h))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    f=bpy.data.objects['floor']; f.scale=(3,3,1); S.view_settings.exposure=.42
    return e
def comp(src,shad,plate,dst):
    im=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32); h,w=im.shape[:2]; al=np.clip((im[...,3:]/255-.03)/.95,0,1)
    sh=Image.open(shad).convert('RGBA').getchannel('A').resize((w,h),Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)); sh=np.asarray(sh).astype(np.float32)/255; sh=np.clip(sh,0,1)[...,None]**.75
    o=plate*(1-sh*np.array((.80,.76,.70),np.float32)); o=im[...,:3]*al+o*(1-al); Image.fromarray(np.clip(o+.5,0,255).astype(np.uint8)).save(dst+'.tmp','PNG'); os.replace(dst+'.tmp',dst)
def render(e,n,out,plate):
    S=bpy.context.scene; e.rotation_euler=(0,0,math.radians(45-360*n/N)); A,B=S.view_layers['vehicle'],S.view_layers['shadow']; f=[]; t=time.time()
    for l,pc in((A,100),(B,60)):
        A.use=l==A; B.use=l==B; S.render.resolution_percentage=pc; p=os.path.join(out,f'raw_{l.name}_{n:02d}.png'); S.render.filepath=p; bpy.ops.render.render(write_still=True); f.append(p)
    comp(*f,plate,os.path.join(out,f't{n:02d}.png')); '--raw' in sys.argv or [os.remove(p) for p in f]; print(f'frame {n:02d} {time.time()-t:.1f} s',flush=True)
def plates(film,wide,tall):
    import subprocess
    subprocess.run(['ffmpeg','-v','error','-y','-ss','49.3','-i',film,'-frames:v','1',wide],check=True); m=Image.open(wide).convert('RGB')
    for box,size,p in(((250,198,1178,720),(1280,720),wide),((357,185,1071,720),(2000,1500),tall)): ImageEnhance.Color(m.crop(box).resize(size,Image.LANCZOS)).enhance(.78).save(p)
if __name__=='__main__':
    A=sys.argv[1:]
    if A[0]=='plate': plates(*A[1:4]); sys.exit()
    if '--still' in A:
        T.LENS=58.5; T.DIST=7.0; e=setup(48,4,(2000,1500)); os.makedirs(A[1]+'.d',exist_ok=True); render(e,2,A[1]+'.d',np.asarray(Image.open(A[0]).convert('RGB')).astype(np.float32)); os.replace(A[1]+'.d/t02.png',A[1]); sys.exit()
    opt=lambda k,d:A[A.index(k)+1] if k in A else d
    pl,out=A[0],A[1]; os.makedirs(out,exist_ok=True); fr=range(N) if A[2]=='all' else [int(x) for x in A[2].split(',')]; spp=int(A[3]) if len(A)>3 and A[3].isdigit() else 24
    if '--resume' in A: fr=[n for n in fr if not os.path.exists(os.path.join(out,f't{n:02d}.png'))]
    e=setup(spp,int(opt('--threads','3'))); plate=np.asarray(Image.open(pl).convert('RGB').resize((1280,720),Image.LANCZOS)).astype(np.float32); [render(e,n,out,plate) for n in fr]
