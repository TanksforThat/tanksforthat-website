"""Which faces of the scan are backed by measured points: distance from each face to the nearest dense point (support.npy), after stretch.py."""
import numpy as np,trimesh
from scipy.spatial import cKDTree
S='/home/user/tanksforthat-website/work/scan/'
P=np.asarray(trimesh.load(S+'mvs2/scene_dense.ply',process=False).vertices);F=np.load(S+'frame2.npz');X=((P-F['org'])@F['R'].T)*F['sc'];X[:,1]-=1.79
X=X[(np.abs(X[:,0])<5)&(X[:,1]<.1)&(X[:,1]>-2.2)&(X[:,2]>0)&(X[:,2]<3.6)];np.save(S+'dense_tank.npy',X.astype(np.float32))
d,_=cKDTree(X).query(np.load(S+'stretch.npz')['c']);np.save(S+'support.npy',d);print('faces further than 4 cm from any measured point:',int((d>.04).sum()),'of',len(d))
