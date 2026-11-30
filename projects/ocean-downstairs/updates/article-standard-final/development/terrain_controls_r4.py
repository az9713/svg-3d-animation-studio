"""Actual rejected shoe/tread witness and deliberate shoe/rail crossing control."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
def tree(ob):
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();vs=[e.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return BVHTree.FromPolygons(vs,fs)
S.frame_set(251);bpy.context.view_layer.update();shoe=O['Child 3 shoe right'];st=tree(shoe);worst=(99,None)
for ob in O:
 if ob.type!='MESH' or not ('grounded riser'in ob.name or ob.name in ['Continuous museum floor','Upper gallery floor']):continue
 gt=tree(ob)
 for i,v in enumerate(shoe.data.vertices):
  p=shoe.matrix_world@v.co;hit=gt.ray_cast(Vector((p.x,p.y,30)),Vector((0,0,-1)))
  if hit[0] is not None and p.z-hit[0].z<worst[0]:worst=(p.z-hit[0].z,{'terrain':ob.name,'evaluated_mesh_vertex_index':i,'world_vertex_m':list(p),'world_vertical_surface_hit_m':list(hit[0]),'actual_triangle_intersection_pairs':len(st.overlap(gt))})
assert worst[0]<-.08 and worst[1]['actual_triangle_intersection_pairs']>0,worst
# Positive obstacle-control: move actual shoe through an actual post in this
# unsaved diagnostics process. Terrain remains untouched. This is a deliberate
# crossing, explicitly not a claim about the film's motion.
post=O['Stair rail post.007'];old=shoe.matrix_world.copy();mat=old.copy();mat.translation=post.matrix_world.translation;shoe.matrix_world=mat;bpy.context.view_layer.update();hits=tree(shoe).overlap(tree(post));assert hits
shoe.matrix_world=old
r={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'known_motion_penetration':{'frame':251,'shoe':shoe.name,'clearance_m':worst[0],**worst[1]},'deliberate_unsaved_rail_crossing_control':{'post':post.name,'shoe':shoe.name,'triangle_pairs':len(hits),'original_native_unchanged':True},'ground_classification':'Only actual grounded risers and floor surfaces provide vertical support. Rail posts and sloping rails remain physical obstacles tested by exact evaluated triangle intersections.'}
(D/'checks/control-anatomy-6990/terrain-controls.json').write_text(json.dumps(r,indent=2));print(json.dumps(r),flush=True)
