"""All actor skin/clothes/feet against their working or carried prop assemblies."""
import bpy,json,hashlib,sys
from pathlib import Path
from collections import Counter
from mathutils import Vector
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_solids_r4 import SurfaceTree as BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects;args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
geom=lambda ob:ob.type in {'MESH','CURVE','SURFACE','FONT'}
humans=['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner']
all_body={n:[o for o in O[n+' locomotion'].children_recursive if geom(o)]for n in humans};held=[O['Blue pennant staff'],O['Editable blue pennant cloth']]
excluded=set(sum(all_body.values(),[])+list(O['Wheelchair grounded chassis'].children_recursive)+list(O['Ray path master'].children_recursive))
ground=[o for o in O if geom(o)and ('grounded riser'in o.name or o.name in ['Continuous museum floor','Upper gallery floor']or o.name.startswith(('Terracotta floor inlay','Crossing floor inlay')))]
external=[o for o in O if geom(o)and o not in excluded and o not in ground]
props={n:external+held if n=='Guide'else external for n in humans};body={n:[o for o in all_body[n]if o not in held]for n in humans}
props['Guide carried pennant']=external;body['Guide carried pennant']=held
for n in humans:props[n+' above ground']=ground;body[n+' above ground']=[o for o in all_body[n]if 'shoe'not in o.name.lower()]
cache={};S.frame_set(1);bpy.context.view_layer.update()
for ob in set(sum(props.values(),[])+sum(body.values(),[])):
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();vs=[v.co.copy()for v in m.vertices];ts=[tuple(t.vertices)for t in m.loop_triangles];e.to_mesh_clear();edges=Counter(tuple(sorted((a,b)))for t in ts for a,b in zip(t,t[1:]+t[:1]));lo=[min(v[i]for v in vs)for i in range(3)];hi=[max(v[i]for v in vs)for i in range(3)];cache[ob.name]=(vs,ts,all(v==2 for v in edges.values()),[Vector((x,y,z))for x in [lo[0],hi[0]]for y in [lo[1],hi[1]]for z in [lo[2],hi[2]]])
def inside(point,tr):
 return tr.contains(point)
plan=json.loads((D/'checks/planted-gait-plan.json').read_text());times=sorted(set([1+j*.0625 for j in range(6129)]+[r['frame']for r in plan]));times=sorted(set([1,107.25,107.3125,135,135.0625,136,136.0625,150.0625,162.5625,175,370.125,384]+[337+j*2 for j in range(24)]))if '--quick'in args else times;events=[];touches=[]
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();bb={};tr={};world={}
 def bounds(ob):
  if ob.name not in bb:
   pts=[ob.matrix_world@v for v in cache[ob.name][3]];bb[ob.name]=([min(p[i]for p in pts)for i in range(3)],[max(p[i]for p in pts)for i in range(3)])
  return bb[ob.name]
 def tree(ob):
  if ob.name not in tr:
   vs,ts,_,_=cache[ob.name];world[ob.name]=[ob.matrix_world@v for v in vs];tr[ob.name]=BVHTree.FromPolygons(world[ob.name],ts,all_triangles=True)
  return tr[ob.name]
 for n in props:
  ab=[bounds(ob)for ob in body[n]];whole=([min(x[0][i]for x in ab)for i in range(3)],[max(x[1][i]for x in ab)for i in range(3)])
  nearby=[ob for ob in props[n]if all(whole[0][i]<=bounds(ob)[1][i]and bounds(ob)[0][i]<=whole[1][i]for i in range(3))]
  for a in body[n]:
   for b in nearby:
    ba,bbx=bounds(a),bounds(b)
    if not all(ba[0][i]<=bbx[1][i]and bbx[0][i]<=ba[1][i]for i in range(3)):continue
    at,bt=tree(a),tree(b);hits=at.overlap(bt);contained=False
    if not hits:
     contained=(cache[b.name][2]and inside(world[a.name][0],bt))or(cache[a.name][2]and inside(world[b.name][0],at))
    if hits or contained:
     row={'actor':n,'frame':f,'parts':[a.name,b.name],'triangle_pairs':len(hits),'closed_solid_containment':bool(contained)}
     if n.startswith('Cleaner') and a.parent==O['Cleaner wrist right'] and a.name.startswith('Cleaner hand') and b.name.startswith('Mirror bronze upright') and b.location.x>0 and not contained:
      point=a.matrix_world@Vector((0,-1,0));near=bt.find_nearest(point);normal=near[1].normalized();plane=near[0];hand_min=min((p-plane).dot(normal)for p in world[a.name]);prop_max=max((p-plane).dot(normal)for p in world[b.name]);row.update({'minimum_hand_contact_halfspace_m':hand_min,'maximum_prop_contact_halfspace_m':prop_max,'palm_face_gap_m':(point-plane).length})
      if hand_min>=-.00001 and prop_max<=.00001 and row['palm_face_gap_m']<.001:touches.append(row);continue
     events.append(row)
 if f%48==0:print('OWN_PROP_FRAME',f,len(events),flush=True)
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'pair_groups':{n:{'body_parts':[o.name for o in body[n]],'prop_parts':[o.name for o in props[n]]}for n in props},'events':events,'validated_wipe_tangent_events':touches,'passed':not events,'scope':'All six actual human body/skin/clothing/foot meshes and curves versus all museum/mirror set geometry; carried pennant also versus the set and its holder. Non-shoe body parts additionally versus every grounded stair, floor and flush inlay. Shoe-ground support/penetration is independently all_human_support_r4.py plus physical.py. Wheelchair relations are independently full seated_contacts_r4.py and actor-contact-r4.json. Aquarium inhabitants are outside this six-human scope. Current native world matrices include the moving mirror and every moving actor; conservative aggregate/part boxes only prune before exact triangle/solid tests. Grasp contacts are not exempt: channels must avoid intersections too. Wiping palm/upright numerical touches only pass with a complete evaluated-hand/evaluated-prop separating contact plane within10micrometres; every raw touch is retained with plane witnesses. All evaluated native triangle surfaces, plus containment for individually closed meshes; sixteenth frames plus authored support boundaries. Open single-face cloth/glass has surface tests but no closed volume. Finite temporal sampling is not a swept-volume proof.'}
(D/('checks/own-props-quick-r4.json'if '--quick'in args else 'checks/own-props-r4.json')).write_text(json.dumps(report,indent=2));print('OWN_PROPS_DONE',len(events),flush=True)
