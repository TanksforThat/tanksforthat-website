"""Fit the walk-clip reconstruction onto the drone scan's frame (metres, x forward, y=0 centre line, z up).
Rough fit from the ground, the right skirt and the hull length; then refined against the drone's dense points. Writes walk_T.npy (4x4, includes scale)."""
import numpy as np,pycolmap
from scipy.spatial import cKDTree
S='/home/user/tanksforthat-website/work/scan/';r=pycolmap.Reconstruction(S+'wsp/1');ims=sorted(r.images.values(),key=lambda i:i.name)
C=np.array([i.projection_center() for i in ims]);P=np.array([p.xyz for p in r.points3D.values() if p.track.length()>=4])
up0=-np.mean([i.cam_from_world().rotation.matrix().T@np.array([0,1.,0]) for i in ims],0);up0/=np.linalg.norm(up0);fw=np.mean([i.cam_from_world().rotation.matrix().T@np.array([0,0,1.]) for i in ims[:120]],0)
span=np.linalg.norm(C[0]-C[-1]);rng=np.random.default_rng(2)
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
near=P[np.min(np.linalg.norm(P[:,None]-C[None,::8],axis=2),axis=1)<span*.6]
kg,up,g0=ransac(near,.006*span,1500,lambda v:abs(v@up0)>.9)
if up@up0<0: up=-up
h=(near-g0)@up;T=near[(h>.04*span)&(h<.09*span)];pd=C[120]-C[0];pd/=np.linalg.norm(pd)
k,n,p0=ransac(T,.008*span,4000,lambda v:abs(v@up)<.12 and abs(v@pd)<.35);n-=up*(n@up);n/=np.linalg.norm(n)
if (near.mean(0)-C[60])@n<0: n=-n                 # the walker looks at the tank's right side, so the view direction points inward
l=np.cross(n,up)
if (C[-1]-C[0])@l<0: l=-l
print('ground',kg,'skirt',k,len(T))
u=(near-p0)@n;w=(near-p0)@l;hh=(near-g0)@up;m=(np.abs(u)<.012*span)&(hh>.04*span)&(hh<.09*span);w0,w1=np.percentile(w[m],[1,99]);sc=7.47/(w1-w0);print('skirt length units',round(w1-w0,3),'scale',round(sc,3))
org=p0+l*((w0+w1)/2)+up*((g0-p0)@up);R=np.array([l,n,up]);M=np.eye(4);M[:3,:3]=R*sc;M[:3,3]=-(R*sc)@org;M[1,3]-=1.79
np.save(S+'walk_T0.npy',M)
X=(P@M[:3,:3].T)+M[:3,3];D=np.load(S+'dense_tank.npy');tree=cKDTree(D)
def icp(X,M,region,it=40):
    for i in range(it):
        Y=(X@M[:3,:3].T)+M[:3,3];s=region(Y);d,j=tree.query(Y[s]);keep=d<np.percentile(d,60);a=X[s][keep];b=D[j[keep]]
        ma,mb=a.mean(0),b.mean(0);A=a-ma;B=b-mb;U,Sg,Vt=np.linalg.svd(B.T@A/len(a));dd=np.sign(np.linalg.det(U@Vt));Dg=np.diag([1,1,dd]);Rr=U@Dg@Vt;s_=np.trace(np.diag(Sg)@Dg)/(A**2).sum()*len(a)
        M=np.eye(4);M[:3,:3]=Rr*s_;M[:3,3]=mb-(Rr*s_)@ma
    return M,float(np.median(d[keep])),int(keep.sum())
reg=lambda Y:(Y[:,1]<-1.0)&(Y[:,1]>-2.2)&(Y[:,2]>.25)&(Y[:,2]<2.6)&(np.abs(Y[:,0])<4.3)
Y0=(P@M[:3,:3].T)+M[:3,3];d0,_=tree.query(Y0[reg(Y0)]);print('before: pts',int(reg(Y0).sum()),'median dist',round(float(np.median(d0)),3))
M2,res,nk=icp(P,M,reg);print('after ICP: median dist',round(res,4),'pairs',nk,'scale',round(float(np.cbrt(np.linalg.det(M2[:3,:3]))),3));np.save(S+'walk_T.npy',M2)
