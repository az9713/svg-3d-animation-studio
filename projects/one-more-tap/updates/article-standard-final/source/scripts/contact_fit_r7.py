"""Additional bounded actual hand/prop surfaces with Boolean apertures enabled.
No edits or native save; explicit negative control places an evaluated body vertex in a rung.
"""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];OUT=D/'checks/r7-final';S=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
def vertices(ob):
 ev=ob.evaluated_get(dg);me=ev.to_mesh();vs=[ev.matrix_world@v.co for v in me.vertices];faces=[tuple(p.vertices) for p in me.polygons];ev.to_mesh_clear();return vs,faces
def tree(ob):
 vs,faces=vertices(ob);return BVHTree.FromPolygons(vs,faces)
rows=[]
for f in (33,154,247,264,280,299,306,316,323,330,344,378):
 S.frame_set(f);bpy.context.view_layer.update()
 for side in (-1,1):
  props=[]
  if side==-1 and (f<=247 or f>=344):props=['Ash hammer handle']
  elif 258<=f<=306:props=['Hatch ladder rail' if side==1 else 'Hatch ladder rail.001']
  elif side==1 and 306<f<=333:props=[o.name for o in bpy.data.objects if o.name.startswith('Fixed stage plank') and abs(o.location.x-.5)<.01]
  for n in props:
   ob=bpy.data.objects[n];t=tree(ob);vs,_=vertices(bpy.data.objects['JO continuous sculpted glove'+str(side)]);inside=0;depth=0;nearest=1e9
   for v in vs[::2]:
    hit,normal,index,d=t.find_nearest(v)
    if hit is None:continue
    nearest=min(nearest,d)
    if (v-hit).dot(normal)<-.001 and d>.001:inside+=1;depth=max(depth,d)
   rows.append({'frame':f,'side':side,'prop':n,'tested_glove_vertices':(len(vs)+1)//2,'nearest_surface_distance_m':nearest,'inside_vertex_count':inside,'max_inside_depth_m':depth,'rejecting_penetration_threshold_m':.001,'failed':inside>0})
# Actual evaluated mesh moved so one chosen surface vertex sits inside a closed rung.
S.frame_set(378);bpy.context.view_layer.update();body=bpy.data.objects['JO continuous pelvis articulated legs'];rung=bpy.data.objects['R6 rung 00'];before=body.matrix_world.copy();vs,_=vertices(body);matrix=body.matrix_world.copy();matrix.translation+=rung.matrix_world.translation-vs[0];body.matrix_world=matrix;bpy.context.view_layer.update();vs,_=vertices(body);hit,normal,index,d=tree(rung).find_nearest(vs[0]);rejected=hit is not None and (vs[0]-hit).dot(normal)<-.001 and d>.001;body.matrix_world=before;bpy.context.view_layer.update()
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'12 stated frames; every second actual evaluated JO glove vertex; actual Boolean grip apertures enabled; nearest signed surface test against individual closed convex hammer handle/rails/plank. Does not prove edge-only crossings, enclosure or continuous-time contact.','rows':rows,'failed_rows':sum(r['failed'] for r in rows),'rejecting_control':{'control':'actual lower-body mesh translated to place evaluated surface vertex at closed rung center','inside_depth_m':d,'rejected':rejected},'status':'UNAPPROVED; no repair after final candidate freeze'}
(OUT/'actual-grip-surfaces.json').write_text(json.dumps(report,indent=2));print('R7_ACTUAL_GRIPS',report['failed_rows'],'CONTROL',rejected,flush=True)
