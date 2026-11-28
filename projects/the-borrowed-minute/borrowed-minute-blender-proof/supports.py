"""Measure the gap to the solid landing perch and the underside of the swing."""
import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;s=bpy.context.scene;O=bpy.data.objects
def tree(o):
 vs=[o.matrix_world@v.co for v in o.data.vertices];o.data.calc_loop_triangles()
 return BVHTree.FromPolygons(vs,[t.vertices[:] for t in o.data.loop_triangles],all_triangles=True)
toes=[o for o in O if o.name.startswith('Gripping toe')]
results={};wing_shell=[]
for tick in range(95):
 t=1+tick/2;s.frame_set(int(t),subframe=t%1)
 if tree(O['wing']).overlap(tree(O['Hollow cracked shell'])):wing_shell.append(t)
 if t not in (1,29,48):continue
 perch=tree(O['Landing twig']);bed=tree(O['Soft nest bed'])
 start=[tree(o) for o in O if o.name.startswith('Inner nest foothold')]+[tree(O['Inner shell nest lining'])]
 branches=start if t==1 else [perch,bed]
 ds=[]
 for o in toes:
  vv=[o.matrix_world@v.co for v in o.data.vertices]
  ds.append((o.name,round(min(tr.find_nearest(v)[3] for v in vv for tr in branches),2)))
 results[t]=ds
print(results,wing_shell)
(D/'supports.json').write_text(json.dumps({'toe_surface_sample_distances':results,'wooden_wing_shell_intersection_frames':wing_shell},indent=2))

