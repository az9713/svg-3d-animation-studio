"""Complete seated girl against wheelchair, with exact support-plane witnesses."""
import bpy,json,hashlib,sys
from pathlib import Path
from collections import Counter
from mathutils import Vector
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_solids_r4 import SurfaceTree as BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects;args=sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
geom=lambda o:o.type in {'MESH','CURVE','FONT','SURFACE'};body=[o for o in O['Girl red coat locomotion'].children_recursive if geom(o)];chair=[o for o in O['Wheelchair grounded chassis'].children_recursive if geom(o)];cache={};S.frame_set(1);bpy.context.view_layer.update()
for ob in body+chair:
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();vs=[v.co.copy()for v in m.vertices];ts=[tuple(t.vertices)for t in m.loop_triangles];e.to_mesh_clear();ed=Counter(tuple(sorted((a,b)))for t in ts for a,b in zip(t,t[1:]+t[:1]));lo=[min(p[i]for p in vs)for i in range(3)];hi=[max(p[i]for p in vs)for i in range(3)];cache[ob.name]=(vs,ts,all(x==2 for x in ed.values()),[Vector((x,y,z))for x in [lo[0],hi[0]]for y in [lo[1],hi[1]]for z in [lo[2],hi[2]]])
def inside(point,tr):
 return tr.contains(point)
times=[1+j*.125 for j in range(3065)];times=[1,175,350,370.125,384]if '--quick'in args else times;fail=[];touches=[];support={};seat=O['Leather seat']
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();bb={};tr={};world={}
 def bounds(ob):
  if ob.name not in bb:
   ps=[ob.matrix_world@v for v in cache[ob.name][3]];bb[ob.name]=([min(p[i]for p in ps)for i in range(3)],[max(p[i]for p in ps)for i in range(3)])
  return bb[ob.name]
 def tree(ob):
  if ob.name not in tr:
   world[ob.name]=[ob.matrix_world@v for v in cache[ob.name][0]];tr[ob.name]=BVHTree.FromPolygons(world[ob.name],cache[ob.name][1],all_triangles=True)
  return tr[ob.name]
 # Actual lap/seat support is independent of any triangle crossing count.
 lap=O['Red wool skirt on lap'];lt=tree(lap);st=tree(seat);low=min(world[lap.name],key=lambda p:p.z);hit=st.ray_cast(low+Vector((0,0,1)),Vector((0,0,-1)));gap=abs(low.z-hit[0].z)if hit[0]is not None else 99.
 if gap>support.get('maximum_lap_seat_gap_m',-1):support={'maximum_lap_seat_gap_m':gap,'frame':f,'actual_lap_vertex_world_m':list(low),'actual_seat_hit_world_m':list(hit[0])if hit[0]is not None else None}
 for a in body:
  for b in chair:
   ba,bc=bounds(a),bounds(b)
   if not all(ba[0][i]<=bc[1][i]and bc[0][i]<=ba[1][i]for i in range(3)):continue
   at,bt=tree(a),tree(b);hits=at.overlap(bt);contained=False
   if not hits:contained=(cache[b.name][2]and inside(world[a.name][0],bt))or(cache[a.name][2]and inside(world[b.name][0],at))
   if not hits and not contained:continue
   row={'frame':f,'parts':[a.name,b.name],'triangle_pairs':len(hits),'closed_solid_containment':bool(contained)}
   intended=(a.name=='Red wool skirt on lap'and b.name=='Leather seat')or(a.name.startswith('Girl polished shoe')and b.name.startswith('Wheelchair foot plate'))
   if intended and not contained:
    point=min(world[a.name],key=lambda p:p.z);near=bt.find_nearest(point);normal=near[1].normalized();plane=near[0];mn=min((p-plane).dot(normal)for p in world[a.name]);mx=max((p-plane).dot(normal)for p in world[b.name]);row.update({'actual_body_contact_halfspace_min_m':mn,'actual_support_halfspace_max_m':mx})
    if mn>=-.00001 and mx<=.00001:touches.append(row);continue
   fail.append(row)
 if f%48==0:print('SEATED_FRAME',f,len(fail),flush=True)
r={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'girl_parts':len(body),'chair_parts':len(chair),'lap_seat_support':support,'nonadjacent_contact_failures':fail,'validated_support_tangent_events':touches,'passed':not fail and support['maximum_lap_seat_gap_m']<.0001,'scope':'Every actual evaluated Girl body/skin/hair/clothes/hand/leg/shoe mesh or curve versus every actual chair part. Exact triangles plus closed-solid containment. Only intended lap-seat and shoe-footplate numerical touches can pass, with a separating plane for every actual vertex within10micrometres; independent props are never unioned. Every eighth frame. Rigid topology cached, current native transforms evaluated every time. Open curve containment remains unverified; their surfaces are tested. Finite samples are not a continuous-time proof.'}
(D/('checks/seated-contacts-quick-r4.json'if '--quick'in args else 'checks/seated-contacts-r4.json')).write_text(json.dumps(r,indent=2));print('SEATED_CONTACT_DONE',len(fail),support,flush=True)
