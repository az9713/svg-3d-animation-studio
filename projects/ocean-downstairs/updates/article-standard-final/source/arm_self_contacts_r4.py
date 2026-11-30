"""Evaluated own-arm/hand versus torso/head/other limbs, bounded construction joins."""
import bpy,json,hashlib,sys
from pathlib import Path
from collections import Counter
from mathutils import Vector
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from surface_solids_r4 import SurfaceTree as BVHTree
from mathutils.geometry import intersect_ray_tri
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects;names=['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner'];cache={};arms={};bodies={}
args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else [];plan=json.loads((D/'checks/planted-gait-plan.json').read_text());times=sorted(set([1+j*.25 for j in range(1533)]+[r['frame'] for r in plan]));times=[1,138,175,179.75,180.625,185.5,245.25,254,290,301.125,315.25,323.5,350,355.25,370.125,384] if '--quick'in args else times
def geometry(ob):return ob.type in {'MESH','CURVE','SURFACE'}
S.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for n in names:
 arms[n]={}
 excluded=set()
 for side in ['left','right']:
  arm=O[n+' '+side+' arm bank'];desc=list(arm.children_recursive);excluded.update(desc);arms[n][side]=[o for o in desc if geometry(o) and o.name.startswith((n+' coat sleeve',n+' tailored elbow',n+' forearm sleeve',n+' hand',n+' finger',n+' connected wrist skin'))]
 bodies[n]=[o for o in O[n+' locomotion'].children_recursive if geometry(o) and o not in excluded]
 if n=='Girl red coat':bodies[n]+=[o for o in O['Wheelchair grounded chassis'].children_recursive if geometry(o)]
for n in names:
 for ob in set(bodies[n]+arms[n]['left']+arms[n]['right']):
  e=ob.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();vs=[v.co.copy() for v in m.vertices];ts=[tuple(t.vertices) for t in m.loop_triangles];e.to_mesh_clear()
  if not vs:continue
  edge=Counter(tuple(sorted((a,b))) for t in ts for a,b in zip(t,t[1:]+t[:1]));lo=[min(v[i] for v in vs) for i in range(3)];hi=[max(v[i] for v in vs) for i in range(3)]
  cache[ob.name]=(vs,ts,all(v==2 for v in edge.values()),[Vector((x,y,z)) for x in [lo[0],hi[0]] for y in [lo[1],hi[1]] for z in [lo[2],hi[2]]])
def inside(point,tr):
 return tr.contains(point)
def contacts(a,b,tv):
 out=[]
 for aa,bb in [(a,b),(b,a)]:
  for i in range(3):
   p=aa[i];v=aa[(i+1)%3]-p;h=intersect_ray_tri(bb[0],bb[1],bb[2],v,p,True)
   if h is not None and -.000001<=(h-p).dot(v)<=v.length_squared+.000001:out.append(h)
 return out
fail=[];joins=[];raw=0;open_surfaces=set()
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();boxes={};trees={};world={}
 def bounds(ob):
  if ob.name not in boxes:
   pts=[ob.matrix_world@v for v in cache[ob.name][3]];boxes[ob.name]=([min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)])
  return boxes[ob.name]
 def tree(ob):
  if ob.name not in trees:
   vs,ts,closed,_=cache[ob.name];world[ob.name]=[ob.matrix_world@v for v in vs];trees[ob.name]=BVHTree.FromPolygons(world[ob.name],ts,all_triangles=True)
  return trees[ob.name]
 def test(n,a,b,joint=None,radius=None,construction=None):
  global raw
  if a.name not in cache or b.name not in cache:return
  ba,bb=bounds(a),bounds(b)
  if not all(ba[0][i]<=bb[1][i] and bb[0][i]<=ba[1][i] for i in range(3)):return
  at,bt=tree(a),tree(b);hits=at.overlap(bt);contain=False
  if not hits:
   if cache[b.name][2] and inside(world[a.name][0],bt):contain=True
   if cache[a.name][2] and inside(world[b.name][0],at):contain=True
  if not hits and not contain:return
  raw+=1;row={'actor':n,'frame':f,'parts':[a.name,b.name],'triangle_pairs':len(hits),'solid_containment':contain}
  if joint is not None and hits and not contain:
   points=[];ats=cache[a.name][1];bts=cache[b.name][1]
   for ai,bi in hits:points+=contacts([world[a.name][x] for x in ats[ai]],[world[b.name][x] for x in bts[bi]],None)
   if points:
    extent=max((p-joint).length for p in points);row['actual_intersection_extent_from_joint_m']=extent
    if extent<=radius:row['construction_union']=construction;row['allowed_radius_m']=radius;joins.append(row);return
  fail.append(row)
 for n in names:
  size=O[n+' locomotion'].scale.x
  for side in ['left','right']:
   arm=O[n+' '+side+' arm bank'];shoulder=arm.matrix_world.translation
   for ob in arms[n][side]:
    for body in bodies[n]:
     seam=ob.name.startswith(n+' coat sleeve') and body.name==n+' coat torso'
     test(n,ob,body,shoulder if seam else None,.145*size if seam else None,'proximal sleeve/torso shoulder union' if seam else None)
   # Same-arm remote hand/upper-arm collisions remain independent of the elbow.
   upp=[o for o in arms[n][side] if o.name.startswith(n+' coat sleeve')]
   distal=[o for o in arms[n][side] if o.name.startswith((n+' hand',n+' finger'))]
   for a in upp:
    for b in distal:test(n,a,b)
  for a in arms[n]['left']:
   for b in arms[n]['right']:test(n,a,b)
 if f%48==0:print('ARM_SELF_FRAME',f,len(fail),len(joins),flush=True)
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':len(times),'actors':names,'raw_pre_union_contact_events':raw,'bounded_shoulder_construction_events':joins,'nonadjacent_contact_failures':fail,'passed':not fail,'scope':'Actual evaluated mesh and curve triangles at quarter frames plus authored support times. Each upper/forearm/hand/finger versus its own torso, neck, complete head geometry and lower-body geometry; seated girl also versus chair. All opposite-arm part pairs and same-arm hand/fingers versus upper arm. Closed solid containment checked when surfaces do not intersect. Only exact proximal sleeve/torso pair may form a construction union, and each actual triangle-intersection witness must stay within .145 actor metres of its shoulder. Adjacent elbow and wrist garment/skin construction interfaces are not scored here and remain separate review items. Open-ended curve solids support surface tests but not containment certification. Finite samples are not a swept-volume proof.'}
out=D/('checks/arm-self-quick-r4.json' if '--quick'in args else 'checks/arm-self-r4.json');out.write_text(json.dumps(report,indent=2));print('ARM_SELF_DONE',len(fail),len(joins),flush=True)
