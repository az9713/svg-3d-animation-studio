"""Project the evaluated flight meshes into the moving camera, test separation from the oak."""
import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;p=Path(bpy.data.filepath).parent
parts=[o for o in s.objects if o.name.startswith(('European robin •','Robin • hooked'))]
assert len(parts)==3
oak=next(o for o in s.objects if o.name.startswith('05 • Hollow oak'))
def geometry(o):
    obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=obj.data
    return [obj.matrix_world@v.co for v in me.vertices],[tuple(poly.vertices) for poly in me.polygons]
ov,of=geometry(oak);trunk=BVHTree.FromPolygons(ov,of)
in_view=[];collisions=[];boxes={}
for f in range(199,385):
    s.frame_set(f)
    corners=[]
    for o in parts:
        obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        from mathutils import Vector
        corners.extend([world_to_camera_view(s,s.camera,obj.matrix_world@Vector(v)) for v in obj.bound_box])
        if 214<=f<=242:
            v,faces=geometry(o)
            if trunk.overlap(BVHTree.FromPolygons(v,faces)):collisions.append([f,o.name])
    box=(min(v.x for v in corners),max(v.x for v in corners),min(v.y for v in corners),max(v.y for v in corners))
    visible=box[1]>0 and box[0]<1 and box[3]>0 and box[2]<1
    if visible:in_view.append(f)
    if f%5==0:boxes[str(f)]=[round(n,4) for n in box]
result={'checked_robin_meshes':[o.name for o in parts],'last_frame_bounding_box_intersects_view':max(in_view),'first_snow_spawn_lower_bound_frame':259,'winter_camera_intersections':[f for f in in_view if f>=259],'oak_mesh_contacts_during_flight':collisions,'screen_bounds_by_fifth_frame':boxes}
(p/'proofs/flight-check.json').write_text(json.dumps(result,indent=2))
print({k:v for k,v in result.items() if 'screen_bounds' not in k})
assert not result['winter_camera_intersections'] and not collisions
