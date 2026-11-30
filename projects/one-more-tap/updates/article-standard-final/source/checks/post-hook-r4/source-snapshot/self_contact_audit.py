import bpy,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];tag=args[0] if args else 'current'
def under(o,p):
 while o:
  if o==p:return True
  o=o.parent
 return False
def tree(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=[e.matrix_world@p.co for p in m.vertices];f=[tuple(p.vertices) for p in m.polygons];t=BVHTree.FromPolygons(v,f);e.to_mesh_clear();return t
parts={s:[o for o in bpy.data.objects if o.type in ['MESH','CURVE'] and (o.name in ['JO thigh'+str(s),'JO shin'+str(s),'JO silver tap plate'+str(s)] or under(o,bpy.data.objects['JO tap shoe'+str(s)]))] for s in [-1,1]};collisions=[]
for half in range(2*326,2*348):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();trees={o.name:tree(o) for s in parts for o in parts[s]}
 for a in parts[-1]:
  for b in parts[1]:
   if trees[a.name].overlap(trees[b.name]):collisions.append(dict(frame=f,part_a=a.name,part_b=b.name))
r=dict(frame_range=[326,347.5],sampling_interval_frames=.5,samples=44,opposite_leg_surface_intersections=collisions,passed=not collisions,scope='Evaluated opposite-leg thighs/shins/shoe uppers/heels/stitches/plates, including the closing crossing step. Not a whole-body self-contact certificate.')
(D/'checks'/('leg-self-contact-r4-'+tag+'.json')).write_text(json.dumps(r,indent=2));print('LEG_SELF_CONTACT',tag,'PASS' if r['passed'] else 'FAIL',len(collisions),flush=True)
if tag=='current':assert r['passed'],collisions[:20]
