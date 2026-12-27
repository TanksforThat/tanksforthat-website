"""Put the scan in the tank's own frame, in metres: x along the tank (nose at -x... see below), z up, ground at 0.
Writes crop2.blend (mesh near the tank) and frame2.npz (the transform)."""
import bpy,bmesh,numpy as np,pycolmap
from mathutils import Matrix,Vector
S='/home/user/tanksforthat-website/work/scan/'
r=pycolmap.Reconstruction(S+'sp_fish/0');ims=sorted(r.images.values(),key=lambda i:i.name)[:60]
C=np.array([i.projection_center() for i in ims]);D=np.array([i.cam_from_world().rotation.matrix().T@np.array([0,0,1.]) for i in ims]);A=np.zeros((3,3));b=np.zeros(3)
for c,d in zip(C,D): Q=np.eye(3)-np.outer(d,d);A+=Q;b+=Q@c
ctr=np.linalg.solve(A,b);rad=np.median(np.linalg.norm(C-ctr,axis=1))
up0=-np.mean([i.cam_from_world().rotation.matrix().T@np.array([0,1.,0]) for i in ims],0);up0/=np.linalg.norm(up0)
def verts():
    for l in open(S+'mvs2/tex.obj'):
        if l.startswith('v '): yield l[2:]
V=np.loadtxt(verts());P=V[np.linalg.norm(V-ctr,axis=1)<rad*1.6];rng=np.random.default_rng(1)
def ransac(Q,th,n,ok):
    best=(0,)
    for _ in range(n):
        a=Q[rng.choice(len(Q),3,replace=False)];m=np.cross(a[1]-a[0],a[2]-a[0]);l=np.linalg.norm(m)
        if l<1e-9: continue
        m/=l
        if not ok(m): continue
        k=(np.abs((Q-a[0])@m)<th).sum()
        if k>best[0]: best=(k,m,a[0])
    return best
_,up,g0=ransac(P,.008*rad,1200,lambda v:abs(v@up0)>.85)
if up@up0<0: up=-up
h=(P-g0)@up;T=P[(h>.06*rad)&(h<.22*rad)]
k,n,p0=ransac(T,.012*rad,4000,lambda v:abs(v@up)<.12);n-=up*(n@up);n/=np.linalg.norm(n)
if (ctr-p0)@n<0: n=-n          # n points from the right skirt in toward the tank
l=np.cross(n,up)                # along the tank
# nose is where the last orbit cameras are (the drone ends in front)
if (C[-1]-C[0])@l<0: l=-l
print('skirt inliers',k,len(T))
# length of the tank along l, from points just inside the skirt and above the ground
u=(P-p0)@n;w=(P-p0)@l;hh=(P-g0)@up;m=(u>-.02*rad)&(u<.25*rad)&(hh>.1*rad)&(hh<.3*rad);w0,w1=np.percentile(w[m],[.5,99.5]);L=w1-w0;sc=7.52/L;print('hull length in scan units',round(L,3),'scale m/unit',round(sc,3))
org=p0+l*((w0+w1)/2)+up*((g0-p0)@up)       # on the ground, under the skirt, mid length
R=np.array([l,n,up])                        # x forward (nose +x), y inward from right skirt, z up
np.savez(S+'frame2.npz',R=R,org=org,sc=sc)
X=((V-org)@R.T)*sc
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=S+'mvs2/tex.obj',forward_axis='Y',up_axis='Z')
o=bpy.context.selected_objects[0];M=Matrix.Identity(4)
for i in range(3):
    for j in range(3):M[i][j]=R[i][j]*sc
o.matrix_world=M@Matrix.Translation(Vector(-org));bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>4.5 or v.co.z<-.4 or abs(v.co.x)>7.5 or v.co.y<-3 or v.co.y>6.5],context='VERTS');bm.to_mesh(o.data);bm.free()
o.name='scan';bpy.data.images[0].pack();bpy.ops.wm.save_as_mainfile(filepath=S+'crop2.blend')
v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);np.save(S+'crop2_v.npy',v)
from PIL import Image
def dens(a,b,lo,hi,n):
    H,_,_=np.histogram2d(a,b,bins=n,range=[lo,hi]);return Image.fromarray((255*np.clip(np.log1p(H)/np.log1p(H.max()),0,1)).astype(np.uint8).T[::-1])
t=v[v[:,2]>.15];c=Image.new('L',(900,300+350+300),80)
c.paste(dens(v[:,0],v[:,2],[-6,6],[-.5,3.5],(900,300)),(0,0));c.paste(dens(t[:,0],t[:,1],[-6,6],[-.6,4.1],(900,350)),(0,300));c.paste(dens(t[:,1],t[:,2],[-1,5],[-.5,3.5],(450,300)),(0,650));c.save(S+'views2.png')
