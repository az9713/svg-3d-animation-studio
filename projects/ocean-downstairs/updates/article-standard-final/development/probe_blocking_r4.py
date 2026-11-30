import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from surface_solids_r4 import SurfaceTree as BVH
from arm_ik_r4 import free_arm_pose,solve,palm_orientation
O=bpy.data.objects;S=bpy.context.scene
geoms=lambda r:[o for o in r.children_recursive if o.type in {'MESH','CURVE'}]
allhuman=sum([geoms(O[n+' locomotion'])for n in ['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner']],[]);ex=set(allhuman+geoms(O['Wheelchair grounded chassis'])+geoms(O['Ray path master']))
external=[o for o in O if o.type in {'MESH','CURVE'}and o not in ex]
cache={}
def data(o):
 if o.name not in cache:
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();m.calc_loop_triangles();cache[o.name]=([v.co.copy()for v in m.vertices],[tuple(t.vertices)for t in m.loop_triangles]);e.to_mesh_clear()
 return cache[o.name]
def surface(o):
 vs,ts=data(o);pts=[o.matrix_world@p for p in vs];return BVH.FromPolygons(pts,ts,all_triangles=True),([min(p[i]for p in pts)for i in range(3)],[max(p[i]for p in pts)for i in range(3)])
def collisions(parts,others):
 trees={o.name:surface(o)for o in parts+others};events=[]
 for a in parts:
  at,ab=trees[a.name]
  for b in others:
   if a==b:continue
   bt,bb=trees[b.name]
   if not all(ab[0][i]<=bb[1][i]and bb[0][i]<=ab[1][i]for i in range(3)):continue
   hit=at.overlap(bt)
   if hit:events.append([a.name,b.name,len(hit)])
 return events
rows=[]
for f in [337,370.125,384]:
 for y in [.2,.45,.7,.9,1.1,1.3,1.5,1.7]:
  S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();free_arm_pose('Child 3',-1,-.126,y,0,(f-1)/24,lambda *a:None,f);bpy.context.view_layer.update();parts=geoms(O['Child 3 left arm bank']);others=[o for o in geoms(O['Child 3 locomotion'])if o not in parts and not o.name.startswith('Child 3 coat torso')]+external
  rows.append({'kind':'child3-near-wing','frame':f,'angle':y,'contacts':collisions(parts,others)})
for f in [1,175,345,370.125,384]:
 for x,y,z in [(x,y,z)for x in [.30,.40]for y in [-.28,-.40]for z in [1.12,1.25]]:
  S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();root=O['Guide locomotion'];radial=(root.matrix_world.to_3x3()@Vector((1,0,0))).normalized();center=root.matrix_world@Vector((x,y,z));err=None
  try:solve('Guide',1,center,palm_orientation(radial,Vector((0,0,1))),lambda *a:None,f)
  except AssertionError as e:err=str(e)
  bpy.context.view_layer.update();parts=geoms(O['Guide right arm bank']);parts+= [o for o in geoms(O['Guide pennant grip'])if o not in parts];others=[o for o in geoms(O['Guide locomotion'])if o not in parts and not o.name.startswith('Guide coat torso')]+external
  rows.append({'kind':'Guide-held-arm','frame':f,'center':[x,y,z],'error':err,'contacts':collisions(parts,others) if err is None else []})
(D/'checks/blocking-probe-028b.json').write_text(json.dumps(rows,indent=2));print('BLOCKING_PROBE_DONE',len(rows),flush=True)
