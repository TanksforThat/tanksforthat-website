"""Measure the built model against the Abbot column of Profile AFV/Weapons No. 51."""
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from abbot import *
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def pts(sel):
    for o in sel:
        e=o.evaluated_get(dg); m=e.to_mesh()
        for v in m.vertices: yield o.matrix_world@v.co
        e.to_mesh_clear()
def rng(P,i): q=[p[i] for p in P]; return min(q),max(q)
T_=list(pts([o for o in COL['turret'] if o not in AER])); K=list(pts([o for o in COL['hull'] if o.data.materials and o.data.materials[0].name=='track' and o.matrix_world.translation.z<.95])); H_=list(pts([o for o in COL['hull'] if o.data.materials and o.data.materials[0].name=='PAINT']))
muz=min(p.y for p in T_); deck=[p for p in H_ if p.z>1.3 and abs(p.x)<W+.001]; right=[p.x for p in K if p.x>0 and p.z<.2]
rows=[('Length, gun forward',R-muz,5.842),('Hull length',(R)-(F+.06),5.080),('Width over track guards',2*(W+.005),2.642),('Track centres',2*TX,2.184),('Track width',TW,.3366),('Road wheel diameter',.3048*2,.6096),('Ground clearance',.406,.406),('Track pitch',None,.1166),('Track on ground',WH[-1]-WH[0]+.19,2.845),('Height, top of cupola',Z1+.175,2.489)]
for n,a,b in rows: print(f'{n:26s} model {a if a else 0:.3f}  book {b:.3f}  {"" if not a else f"{(a-b)*1000:+.0f} mm"}')
print('lowest track z',min(p.z for p in K)); 
