"""Sample rigid surfaces in the camera performance, excluding decorative filaments."""
from pathlib import Path
import bpy,json,numpy as np
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;s=bpy.context.scene
def obj(n):return bpy.data.objects[n]
def rigid(root):
 return [o for o in root.children_recursive if o.type=='MESH' and not any(w in o.name.lower() for w in ['filament','down fil','breast down','wisps','eyelid','glossy eye'])]
baby=rigid(obj('Hatchling root'));cuckoo=rigid(obj('Cuckoo body swivel'))
shells=[obj('Broken eggshell lid'),obj('Eggshell cup')];shelf=obj('Nest shelf')
cart=[o for o in obj('Brass carriage').children_recursive if o.name.startswith(('Carriage chassis','Lathe turned wheel','Axle screw','Brass brake paddle'))]
groups=[('hatchling and shell',baby,shells),('adult and chick',cuckoo,baby),('wing and egg', [o for o in cuckoo if o.name.startswith(('Primary flight','Overlapping walnut'))],shells),('egg and shelf',shells,[shelf]),('moving carriage and fixed shelf',cart,[shelf]),('opened shell halves',[shells[0]],[shells[1]])]
allobjs=set(o for _,a,b in groups for o in a+b);mesh={}
for o in allobjs:
 v=np.zeros(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);o.data.calc_loop_triangles()
 tri=np.zeros(len(o.data.loop_triangles)*3,'i');o.data.loop_triangles.foreach_get('vertices',tri);mesh[o]=(v.reshape(-1,3),tri.reshape(-1,3).tolist())
hits={}
for t in np.arange(1,360.01,.5):
 s.frame_set(int(t),subframe=t%1);bounds={};trees={}
 for o in allobjs:
  v,tri=mesh[o];w=np.array(o.matrix_world);a=v@w[:3,:3].T+w[:3,3];bounds[o]=(a.min(axis=0),a.max(axis=0),a)
 def tree(o):
  if o not in trees:trees[o]=BVHTree.FromPolygons(bounds[o][2].tolist(),mesh[o][1],all_triangles=True)
  return trees[o]
 for label,aa,bb in groups:
  if label=='opened shell halves' and t<=76:continue
  for a in aa:
   p,q,_=bounds[a]
   for b in bb:
    u,v,_=bounds[b]
    if (q<u).any() or (v<p).any():continue
    if tree(a).overlap(tree(b)):
     key=label+' / '+a.name+' / '+b.name
     intervals=hits.setdefault(key,[])
     if intervals and intervals[-1][1]==t-.5:intervals[-1][1]=t
     else:intervals.append([t,t])
(D/'contacts.json').write_text(json.dumps({'sample_times':719,'interval_frames':.5,'checked_groups':[g[0] for g in groups],'overlaps':hits},indent=2))
print('Measured',len(hits),'pairs',flush=True)
