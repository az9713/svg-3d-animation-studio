"""Closed-mesh surface/solid instrument, valid for nonconvex authored grip channels."""
import math,numpy as np
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
EPS=1e-6;RAYS=[Vector(v).normalized() for v in [( .737,.391,.551),(-.271,.857,.439),(.411,-.307,.858)]]
def geometry(ob,inv,dg):
 ev=ob.evaluated_get(dg);me=ev.to_mesh();me.calc_loop_triangles();M=inv@ev.matrix_world;vs=[M@v.co for v in me.vertices];tri=[tuple(t.vertices) for t in me.loop_triangles];polyedges=Counter(tuple(sorted(e)) for p in me.polygons for e in p.edge_keys);polybad=sum(c!=2 for c in polyedges.values());zero=sum(t.area<1e-14 for t in me.loop_triangles);ev.to_mesh_clear();r=from_arrays(vs,tri);r['nonmanifold_polygon_edges']=polybad;r['zero_area_loop_triangles']=zero;return r
def from_arrays(vs,tri):
 edges=Counter(tuple(sorted((t[i],t[(i+1)%3]))) for t in tri for i in range(3));adj=[set() for _ in vs]
 for a,b in edges:adj[a].add(b);adj[b].add(a)
 unseen=set(range(len(vs)));components=[]
 while unseen:
  root=unseen.pop();todo=[root];num=0
  while todo:
   v=todo.pop();num+=1
   for q in adj[v]:
    if q in unseen:unseen.remove(q);todo.append(q)
  components.append(num)
 return {'vs':vs,'tri':tri,'tree':BVHTree.FromPolygons(vs,tri,all_triangles=True),'min':Vector(tuple(min(v[i] for v in vs) for i in range(3))),'max':Vector(tuple(max(v[i] for v in vs) for i in range(3))),'nonmanifold_triangle_edges':sum(c!=2 for c in edges.values()),'components':sorted(components,reverse=True)}
def boxes(a,b):return all(a['min'][i]<=b['max'][i]+EPS and b['min'][i]<=a['max'][i]+EPS for i in range(3))
def depth(point,g):
 if any(point[i]<g['min'][i]-EPS or point[i]>g['max'][i]+EPS for i in range(3)):return 0.
 co,n,i,distance=g['tree'].find_nearest(point)
 if distance<=EPS:return 0.
 votes=[]
 for ray in RAYS:
  count=0;start=point
  for step in range(128):
   hit=g['tree'].ray_cast(start,ray,1000)[0]
   if hit is None:break
   count+=1;start=hit+ray*(EPS*8)
  else:raise RuntimeError('Ray parity did not converge; no acceptance result')
  votes.append(count%2)
 if min(votes)==max(votes):return distance if votes[0] else 0.
 # Grazing shared edges can perturb ray parity. Resolve with the signed solid
 # angle of every actual evaluated triangle; never adjust the collision EPS.
 if '_triangles_numpy' not in g:g['_triangles_numpy']=np.array([[g['vs'][i] for i in t] for t in g['tri']],dtype=float)
 T=g['_triangles_numpy']-np.array(point);a,b,c=T[:,0,:],T[:,1,:],T[:,2,:];la,lb,lc=(np.linalg.norm(v,axis=1) for v in [a,b,c]);num=np.einsum('ij,ij->i',a,np.cross(b,c));den=la*lb*lc+np.einsum('ij,ij->i',a,b)*lc+np.einsum('ij,ij->i',b,c)*la+np.einsum('ij,ij->i',c,a)*lb;winding=float(np.arctan2(num,den).sum()/(2*math.pi));g.setdefault('parity_disagreements',[]).append({'point':list(point),'votes':votes,'winding':winding})
 if min(abs(winding),abs(abs(winding)-1))>1e-3:raise RuntimeError('Nonintegral closed-mesh winding; no acceptance result: '+str(winding))
 return distance if abs(winding)>.5 else 0.
def invalid_triangle_contact_only(a,b):
 # End-point-only intersections are contact, not volumetric crossings. Interior
 # edge/triangle crossings confirm penetrating solids even with no inside vertices.
 for ia,ib in a['tree'].overlap(b['tree']):
  aa=[a['vs'][i] for i in a['tri'][ia]];bb=[b['vs'][i] for i in b['tri'][ib]]
  for one,two in [(aa,bb),(bb,aa)]:
   for j in range(3):
    start,end=one[j],one[(j+1)%3];delta=end-start;length=delta.length
    if length<=EPS:continue
    normal=(two[1]-two[0]).cross(two[2]-two[0])
    if normal.length<1e-15:continue
    normal.normalize();da=(start-two[0]).dot(normal);db=(end-two[0]).dot(normal)
    if not ((da>EPS and db< -EPS) or (db>EPS and da< -EPS)):continue
    p=intersect_ray_tri(*two,delta/length,start,True)
    if p is None:continue
    t=(p-start).dot(delta/length)
    if EPS<t<length-EPS:
     # A crossing along a target triangle edge can be a triangulation contact.
     v0=two[1]-two[0];v1=two[2]-two[0];v2=p-two[0];d00=v0.dot(v0);d01=v0.dot(v1);d11=v1.dot(v1);d20=v2.dot(v0);d21=v2.dot(v1);den=d00*d11-d01*d01
     if abs(den)<1e-15:continue
     u=(d11*d20-d01*d21)/den;v=(d00*d21-d01*d20)/den
     if min(u,v,1-u-v)>1e-5:return {'point':list(p),'triangle_a':ia,'triangle_b':ib,'edge_parameter':t/length}
 return None

def narrow(a,b):
 # A triangle crossing at the exposed edge of a support face can be exact
 # contact rather than an interval inside a closed solid. Collect exact edge
 # intersections and require a positive interior interval, at the same EPS.
 candidates={}
 for ia,ib in a['tree'].overlap(b['tree']):
  for label,source,target,si,ti in [('A',a,b,ia,ib),('B',b,a,ib,ia)]:
   face=source['tri'][si];triangle=[target['vs'][i] for i in target['tri'][ti]]
   for j in range(3):
    indices=tuple(sorted((face[j],face[(j+1)%3])));key=(label,indices);start,end=(source['vs'][i] for i in indices);delta=end-start;length=delta.length
    if length<=EPS:continue
    point=intersect_ray_tri(*triangle,delta/length,start,True)
    if point is None:continue
    t=(point-start).dot(delta/length)
    if -EPS<=t<=length+EPS:
     item=candidates.setdefault(key,{'hits':[],'start':start,'direction':delta/length,'length':length,'target':target});item['hits'].append(max(0,min(length,t)))
 for (label,indices),item in candidates.items():
  hits=sorted(item['hits']);unique=[]
  for t in hits:
   if not unique or t-unique[-1]>EPS:unique.append(t)
  for entry,exit in zip(unique,unique[1:]):
   if exit-entry<=2*EPS:continue
   point=item['start']+item['direction']*((entry+exit)/2);inside=depth(point,item['target'])
   if inside>EPS:return {'source':label,'edge':indices,'entry_parameter':entry/item['length'],'exit_parameter':exit/item['length'],'inside_witness':list(point),'inside_depth':inside,'positive_interior_interval':exit-entry}
 return None
def pair(a,b,need_crossing=True):
 if not boxes(a,b):return {'inside_vertices':0,'maximum_depth':0.,'witness':None,'narrow_crossing':None,'aabb_separated':True}
 maximum=0.;witness=None;count=0
 for label,source,target in [('A',a,b),('B',b,a)]:
  for index,p in enumerate(source['vs']):
   d=depth(p,target)
   if d>EPS:
    count+=1
    if d>maximum:maximum=d;witness={'source':label,'vertex':index,'point':list(p),'depth':d}
 crossing=narrow(a,b) if need_crossing and count==0 else None
 if count==0 and crossing is None and need_crossing:
  for label,source,target in [('A',a,b),('B',b,a)]:
   if '_face_witnesses' not in source:
    witnesses=[]
    for index,tri in enumerate(source['tri']):
     p,q,r=(source['vs'][i] for i in tri);normal=(q-p).cross(r-p)
     if normal.length>1e-14:witnesses.append((index,(p+q+r)/3,normal.normalized()))
    source['_face_witnesses']=witnesses
   for index,p,normal in source['_face_witnesses']:
    d=depth(p,target)
    if d>EPS:
     crossing={'kind':'actual_triangle_centroid_inside','source':label,'triangle':index,'point':list(p),'inside_depth':d};maximum=max(maximum,d);break
   if crossing:break
  # Coincident closed solids have no surface strictly inside one another.
  # A point immediately inside an actual face proves their volume overlap;
  # opposing faces in mere support contact do not share an interior point.
  if crossing is None:
   for label,source,target in [('A',a,b),('B',b,a)]:
    for index,p,normal in source['_face_witnesses']:
     point=p-normal*(16*EPS)
     if depth(point,source)<=EPS:continue
     d=depth(point,target)
     if d>EPS:crossing={'kind':'shared_closed_solid_interior','source':label,'triangle':index,'point':list(point),'inside_depth':d,'offset_from_actual_face':16*EPS};break
    if crossing:break
 return {'inside_vertices':count,'maximum_depth':maximum,'witness':witness,'narrow_crossing':crossing,'aabb_separated':False}
def vertex_surface_gap(a,b):
 return min([b['tree'].find_nearest(v)[3] for v in a['vs']]+[a['tree'].find_nearest(v)[3] for v in b['vs']])

def sheet_closed_pair(sheet,solid):
 """A finite authored cloth sheet against an actual closed body solid.
 No inside/outside parity is ever assigned to the open sheet.
 """
 if not boxes(sheet,solid):return {'inside_vertices':0,'maximum_depth':0.,'witness':None,'narrow_crossing':None,'aabb_separated':True,'sheet_surface':True}
 for i,p in enumerate(sheet['vs']):
  d=depth(p,solid)
  if d>EPS:return {'inside_vertices':1,'maximum_depth':d,'witness':{'source':'sheet','vertex':i,'point':list(p),'depth':d},'narrow_crossing':None,'aabb_separated':False,'sheet_surface':True}
 def in_triangle(p,tri):
  a,b,c=tri;v0=b-a;v1=c-a;v2=p-a;d00=v0.dot(v0);d01=v0.dot(v1);d11=v1.dot(v1);d20=v2.dot(v0);d21=v2.dot(v1);den=d00*d11-d01*d01
  if abs(den)<1e-15:return False
  u=(d11*d20-d01*d21)/den;v=(d00*d21-d01*d20)/den;return u>=0 and v>=0 and u+v<=1
 for ia,ib in sheet['tree'].overlap(solid['tree']):
  st=[sheet['vs'][i] for i in sheet['tri'][ia]];bt=[solid['vs'][i] for i in solid['tri'][ib]];sn=(st[1]-st[0]).cross(st[2]-st[0]);bn=(bt[1]-bt[0]).cross(bt[2]-bt[0])
  if sn.length<1e-14 or bn.length<1e-14:continue
  sn.normalize();bn.normalize();points=[]
  for one,two in [(st,bt),(bt,st)]:
   for j in range(3):
    delta=one[(j+1)%3]-one[j];length=delta.length
    if length<=EPS:continue
    p=intersect_ray_tri(*two,delta/length,one[j],True)
    if p is not None and -EPS<=(p-one[j]).dot(delta/length)<=length+EPS:points.append(p)
  if not points:continue
  inside_direction=-bn+sn*bn.dot(sn)
  if inside_direction.length<1e-10:continue
  inside_direction.normalize();mid=sum(points,Vector())/len(points)
  for multiplier in [2,4,8,16,32]:
   p=mid+inside_direction*(EPS*multiplier)
   if in_triangle(p,st):
    d=depth(p,solid)
    if d>EPS:return {'inside_vertices':0,'maximum_depth':d,'witness':None,'narrow_crossing':{'kind':'cloth triangle enters closed body volume','sheet_triangle':ia,'body_triangle':ib,'point':list(p),'inside_depth':d},'aabb_separated':False,'sheet_surface':True}
 return {'inside_vertices':0,'maximum_depth':0.,'witness':None,'narrow_crossing':None,'aabb_separated':False,'sheet_surface':True}
