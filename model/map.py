"""Location map: two SVG road maps (area, gate) drawn from Overture/OpenStreetMap road data, labels placed as HTML by TfFind in ui.js.
Data: the .pq extracts in scratchpad/map (Overture release 2026-12-16.0). Credit on the page: (c) OpenStreetMap contributors, Overture Maps Foundation."""
import pyarrow.parquet as pq, shapely, math, os
from shapely.ops import linemerge, unary_union
D='/home/user/tanksforthat-website/work/map/'; O='/home/user/tanksforthat-website/site/images/'
GATE=(-1.160171,52.079243); W,H=1440,1000
S=[(shapely.from_wkb(r['geometry']),r['class'],r) for r in pq.read_table(D+'segment.pq').to_pylist() if r['subtype']=='road']
def near(c): p=shapely.Point(GATE); return min((g.distance(p)*85000,str((r['names'] or {}).get('primary')),k) for g,k,r in S if k in c)
print('nearest road, metres:',near(('secondary','primary')),near(('service','track','unclassified')))
WT=[shapely.from_wkb(r['geometry']) for r in pq.read_table(D+'water.pq').to_pylist()]
VIEW={'area':dict(c=(-1.158,52.080),km=28.5,st=[('unclassified','#2f3026',1.3),('tertiary','#3d3d30',2.4),('secondary','#6a6549',4.4),('primary','#8b8156',5.5),('trunk','#c0a548',7.5),('motorway','#d9d2b8',10)],tol=.00035),
      'gate':dict(c=(-1.1555,52.0815),km=6.4,st=[('track','#26271f',1.6),('service','#2f3026',2),('residential','#3a3a2e',3.2),('unclassified','#4a4838',4.6),('tertiary','#5e5a44',6.5),('secondary','#c0a548',10),('primary','#8b8156',10),('trunk','#c0a548',12)],tol=.00003)}
out={}
for n,v in VIEW.items():
    k=W/v['km']; cx,cy=v['c']; X=lambda x:W/2+(x-cx)*111.32*math.cos(math.radians(cy))*k; Y=lambda y:H/2-(y-cy)*111.2*k
    hw=v['km']/2/(111.32*math.cos(math.radians(cy)))*1.02; hh=hw*0+v['km']*H/W/2/111.2*1.02; clip=shapely.box(cx-hw,cy-hh,cx+hw,cy+hh)
    def path(gs,close=False):
        s=[]
        for g in gs:
            for q in(g.geoms if hasattr(g,'geoms') else[g]):
                c=list(q.exterior.coords) if q.geom_type=='Polygon' else list(q.coords) if q.geom_type=='LineString' else []
                if len(c)>1: s.append('M'+'L'.join(f'{X(a):.0f} {Y(b):.0f}' for a,b,*_ in c)+('Z' if close else ''))
        return ''.join(s)
    b=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#16170f"/>']
    wl=[g.intersection(clip).simplify(v['tol']) for g in WT if g.intersects(clip) and g.geom_type in('LineString','MultiLineString') and g.length>(.012 if n=='area' else .001)]; wp=[g.intersection(clip).simplify(v['tol']) for g in WT if g.intersects(clip) and 'Polygon' in g.geom_type and g.area>(4e-6 if n=='area' else 0)]
    b.append(f'<path d="{path(wl)}" fill="none" stroke="#1f3036" stroke-width="{2 if n=="area" else 3}"/><path d="{path(wp,True)}" fill="#1f3036"/>')
    for c,col,w in v['st']:
        gs=[g.intersection(clip) for g,k2,_ in S if k2==c and g.intersects(clip)]; 
        if not gs: continue
        m=linemerge(unary_union(gs)) if len(gs)>1 else gs[0]; m=[q.simplify(v['tol']) for q in(m.geoms if hasattr(m,'geoms') else[m]) if q.length>(.0012 if n=='area' else 0)]
        if w>4: b.append(f'<path d="{path(m)}" fill="none" stroke="#0d0e09" stroke-width="{w+5}" stroke-linecap="round" stroke-linejoin="round"/>')
        b.append(f'<path d="{path(m)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
    if n=='area':
        m=linemerge(unary_union([g.intersection(clip) for g,k2,r in S if k2=='secondary' and (r['names'] or {}).get('primary')=='Welsh Lane'])); b.append(f'<path d="{path([m.simplify(v["tol"])])}" fill="none" stroke="#efe6c8" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>')
    b.append('</svg>'); p=O+f'map-{n}.svg'; open(p,'w').write(''.join(b)); print(n,os.path.getsize(p)//1024,'KB')
    pc=lambda x,y:(round(X(x)/W*100,1),round(Y(y)/H*100,1)); print('  gate',pc(*GATE))
    for r in pq.read_table(D+'division.pq').to_pylist():
        g=shapely.from_wkb(r['geometry']); nm=(r['names'] or {}).get('primary'); a,c_=pc(g.x,g.y)
        if 0<a<100 and 0<c_<100 and (r['class'] in('town','city') or n=='gate' or nm in('Silverstone','Middleton Cheney','Helmdon','Syresham','Greatworth')): print('  ',nm,r['class'],a,c_)
    for ref in('M40','A43','A361','A421','A5','A422','B4525'):
        P=[g.intersection(clip).centroid for g,k2,r in S if any((q or{}).get('ref')==ref for q in(r['routes'] or[])) and g.intersects(clip) and g.length>.01]; print('  ref',ref,[pc(q.x,q.y) for q in P if not q.is_empty][:7])
