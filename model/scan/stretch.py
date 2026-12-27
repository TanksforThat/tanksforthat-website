# how much picture each face of the scan really got: texture area per square metre. Smeared faces get next to none.
import bpy,bmesh,numpy as np
S='/home/user/tanksforthat-website/work/scan/'
bpy.ops.wm.open_mainfile(filepath=S+'v1.blend');o=bpy.data.objects['scan'];me=o.data
n=len(me.polygons);co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
li=np.empty(n*3,np.int32);me.polygons.foreach_get('vertices',li);li=li.reshape(-1,3)
uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2)
a3=np.linalg.norm(np.cross(co[li[:,1]]-co[li[:,0]],co[li[:,2]]-co[li[:,0]]),axis=1)/2
e1,e2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0];a2=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2
W=bpy.data.images[0].size[0];r=a2*W*W/np.maximum(a3,1e-9)   # texture pixels per square metre
print('faces',n,'px/m2 pct',np.percentile(r,[5,25,50,75,95]).round(0))
c=co[li].mean(1);nz=np.cross(co[li[:,1]]-co[li[:,0]],co[li[:,2]]-co[li[:,0]]);nz/=np.maximum(np.linalg.norm(nz,axis=1,keepdims=True),1e-12)
np.savez(S+'stretch.npz',r=r,c=c,nz=nz)
from PIL import Image
im=np.zeros((400,900,3),np.uint8);x=((c[:,0]+4.5)/9*900).astype(int).clip(0,899);y=((c[:,1]+2)/4*400).astype(int).clip(0,399)
top=nz[:,2]>.3;order=np.argsort(c[top,2]);q=np.clip(np.log10(np.maximum(r[top],1))/5,0,1)
im[399-y[top][order],x[top][order]]=np.stack([255*(1-q[order]),255*q[order],0*q[order]],1).astype(np.uint8);Image.fromarray(im).save(S+'stretch_top.png')
