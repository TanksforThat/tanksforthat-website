# how straight is the tank's side in a solved model: sag of the skirt as a share of its length (0 = straight)
import pycolmap,numpy as np,sys
def bow(path):
    r=pycolmap.Reconstruction(path);P=np.array([p.xyz for p in r.points3D.values() if p.track.length()>=4]);ims=sorted(r.images.values(),key=lambda i:i.name)[:60]
    C=np.array([i.projection_center() for i in ims]);D=np.array([i.cam_from_world().rotation.matrix().T@np.array([0,0,1.]) for i in ims]);A=np.zeros((3,3));b=np.zeros(3)
    for c,d in zip(C,D): Q=np.eye(3)-np.outer(d,d);A+=Q;b+=Q@c
    ctr=np.linalg.solve(A,b);rad=np.median(np.linalg.norm(C-ctr,axis=1));P=P[np.linalg.norm(P-ctr,axis=1)<1.6*rad]/rad;ctr=ctr/rad;rng=np.random.default_rng(0)
    def ransac(Q,th,n=1500,ok=lambda n:True):
        best=(0,)
        for _ in range(n):
            a=Q[rng.choice(len(Q),3,replace=False)];m=np.cross(a[1]-a[0],a[2]-a[0]);l=np.linalg.norm(m)
            if l<1e-9: continue
            m/=l
            if not ok(m): continue
            k=np.abs((Q-a[0])@m)<th
            if k.sum()>best[0]: best=(k.sum(),m,a[0],k)
        return best
    up0=-np.mean([i.cam_from_world().rotation.matrix().T@np.array([0,1.,0]) for i in ims],0);up0/=np.linalg.norm(up0)
    _,up,g0,gk=ransac(P,.01,1500,lambda v:abs(v@up0)>.85)
    if up@up0<0: up=-up
    h=(P-g0)@up;T=P[(h>.06)&(h<.3)]
    k,n,p0,m=ransac(T,.05,3000,lambda v:abs(v@up)<.25);S_=T[m];l=np.cross(up,n);l/=np.linalg.norm(l);s=(S_-p0)@l;d=(S_-p0)@n
    from PIL import Image
    H,_,_=np.histogram2d((T-p0)@l,(T-p0)@n,bins=(500,300),range=[[-1.5,1.5],[-.9,.9]]);Image.fromarray((255*np.clip(np.log1p(H)/3,0,1)).astype(np.uint8).T).save('/home/user/tanksforthat-website/work/scan/plan_'+path.replace('/','_')+'.png')
    q=np.polyfit(s,d,2);L=np.percentile(s,98)-np.percentile(s,2);return abs(q[0])*L*L/4/L,k,len(P),r.cameras[1].params.round(3),r.num_reg_images(),round(r.compute_mean_reprojection_error(),3)
for p in sys.argv[1:]: print(p,*bow(p))
