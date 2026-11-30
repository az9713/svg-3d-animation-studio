"""Actual native proximal sleeve caps enclosed by a closed garment shoulder union.

No new collision exemptions. The existing arm-self audit separately bounds every
upper-sleeve/torso intersection and rejects distal/nonadjacent intersections.
"""
import bpy,json,sys,hashlib
from pathlib import Path
from collections import Counter
from mathutils import Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from surface_solids_r4 import SurfaceTree as BVH
S=bpy.context.scene;O=bpy.data.objects;args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else[];names=['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner'];plan=json.loads((D/'checks/planted-gait-plan.json').read_text());times=[1]if '--control'in args else [1,175,290,345,370.125,384]if '--quick'in args else sorted(set([1+j*.125 for j in range(3065)]+[r['frame']for r in plan]));cache={};stats={};fail=[]
S.frame_set(1);bpy.context.view_layer.update()
for n in names:
 body=O[n+' coat torso'];parent=body.parent;e=body.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();local=parent.matrix_world.inverted()@e.matrix_world;vs=[local@v.co for v in m.vertices];ts=[tuple(t.vertices)for t in m.loop_triangles];e.to_mesh_clear();edges=Counter(tuple(sorted((a,b)))for t in ts for a,b in zip(t,t[1:]+t[:1]));closed=all(x==2 for x in edges.values());tr=BVH.FromPolygons(vs,ts,all_triangles=True)
 for side in ['left','right']:
  arm=O[n+' '+side+' arm bank'];sleeve=next(o for o in arm.children if o.name.startswith(n+' coat sleeve'));z=[v.co.z for v in sleeve.data.vertices];groups=[[v.co.copy()for v in sleeve.data.vertices if abs(v.co.z-a)<1e-5]for a in [min(z),max(z)]];key=n+' '+side;cache[key]=(n,side,body,parent,arm,sleeve,groups,tr,closed,local.copy());stats[key]={'actor':n,'rig_side':side,'anatomical_side':'right'if side=='left'else'left','closed_garment_mesh':closed,'minimum_cap_boundary_coverage_margin_world_m':99.,'maximum_cap_center_joint_residual_world_m':0.,'samples':0}
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
 for key,(n,side,body,parent,arm,sleeve,groups,tr,closed,baseline)in cache.items():
  inv=parent.matrix_world.inverted();sc=parent.matrix_world.to_scale();uniform=max(sc)-min(sc)<1e-6;local=inv@body.matrix_world;stable=max(abs(local[i][j]-baseline[i][j])for i in range(4)for j in range(4))<1e-6;center=arm.matrix_world.translation;cap=min([[sleeve.matrix_world@v for v in g]for g in groups],key=lambda p:(sum(p,Vector())/len(p)-center).length);radius=max((v-center).length for v in cap);point=inv@center;near=tr.find_nearest(point);inside=tr.contains(point);margin=near[3]*sc.x-radius if near[0]is not None else-99;res=(sum(cap,Vector())/len(cap)-center).length;s=stats[key];s['samples']+=1;s['minimum_cap_boundary_coverage_margin_world_m']=min(s['minimum_cap_boundary_coverage_margin_world_m'],margin);s['maximum_cap_center_joint_residual_world_m']=max(s['maximum_cap_center_joint_residual_world_m'],res)
  if not(closed and uniform and stable and inside and margin>0 and res<.00001):fail.append({'actor':n,'side':side,'frame':f,'closed':closed,'uniform_parent_scale':uniform,'garment_transform_static_in_parent':stable,'shoulder_point_inside_closed_garment':inside,'actual_cap_radius_world_m':radius,'actual_closed_boundary_distance_world_m':near[3]*sc.x,'coverage_margin_world_m':margin,'actual_cap_center_joint_residual_world_m':res})
 if f%48==0:print('SHOULDER_UNION_FRAME',f,len(fail),flush=True)
r={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'per_shoulder':stats,'failures':fail,'passed':not fail,'scope':'Actual evaluated closed garment triangulation and actual proximal sleeve cap vertices. A joint-center inside a closed mesh with actual nearest-boundary distance greater than the entire actual cap circumradius proves that cap disk is enclosed by garment, at every sampled pose. The cached garment is rigid in its uniformly scaled parent; relative matrix stability and uniform scale are checked at every time. World cap positions/radii and cap-center alignment are reread every time. This certifies proximal sleeve coverage only, not all biology or continuous swept contacts. Arm-self audit independently retains its unchanged145mm bounded exact sleeve/torso construction union; every distal/nonadjacent contact still fails. No liveBoolean or contact-eraser.'};out='shoulder-union-control-95e3.json'if '--control'in args else'shoulder-union-quick-r4.json'if '--quick'in args else'shoulder-union-r4.json';(D/'checks'/out).write_text(json.dumps(r,indent=2));print('SHOULDER_UNION_DONE',r['passed'],len(fail),flush=True)
