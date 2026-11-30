"""Preserve the two actual 497b grazing-ray false positives as instrument controls."""
import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from surface_solids_r4 import SurfaceTree
S=bpy.context.scene;O=bpy.data.objects;rows=[]
def old_parity(p,tr):
 d=Vector((1,.317,.613)).normalized();n=0;hits=[]
 for _ in range(128):
  h=tr.ray_cast(p,d)
  if h[0]is None:return bool(n%2),hits
  if h[3]<.000002:return False,hits
  hits.append(list(h[0]));p=h[0]+d*.000002;n+=1
 return False,hits
for f,name in [(135,'Cleaner coat button.001'),(136,'Cleaner cap visor')]:
 S.frame_set(f);bpy.context.view_layer.update();a=O[name];b=O['Mirror bronze upright.001'];dg=bpy.context.evaluated_depsgraph_get();ae=a.evaluated_get(dg);am=ae.to_mesh();point=ae.matrix_world@am.vertices[0].co;ae.to_mesh_clear();be=b.evaluated_get(dg);m=be.to_mesh();m.calc_loop_triangles();tr=SurfaceTree.FromPolygons([be.matrix_world@v.co for v in m.vertices],[tuple(t.vertices)for t in m.loop_triangles],all_triangles=True);be.to_mesh_clear();parity,hits=old_parity(point,tr);w=tr.winding_number(point);inside=tr.contains(point)
 rows.append({'frame':f,'source_actual_mesh':name,'target_actual_mesh':b.name,'source_evaluated_vertex_index':0,'actual_world_vertex_m':list(point),'old_single_ray_parity_inside':parity,'old_ray_hits_world_m':hits,'new_double_precision_winding_number':w,'new_inside':inside});assert parity and not inside,rows[-1]
v=[Vector((x,y,z))for x in [-1,1]for y in [-1,1]for z in [-1,1]];faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];cube=SurfaceTree.FromPolygons(v,faces);assert cube.contains(Vector())and not cube.contains(Vector((2,0,0)))
r={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'actual_grazing_controls':rows,'closed_cube_center_inside':cube.contains(Vector()),'closed_cube_exterior_outside':not cube.contains(Vector((2,0,0))),'scope':'Same actual evaluated mesh vertices that the497b full instrument misclassified. No geometry was moved or hidden. BVH triangle crossing remains unchanged; only the unreliable single stepped-ray containment is replaced by a signed solid-angle winding integral over actual triangles. Existing2micrometre boundary precision is retained; no physical clearance threshold is loosened.'}
(D/'checks/containment-instrument-control-497b.json').write_text(json.dumps(r,indent=2));print(json.dumps(r),flush=True)
