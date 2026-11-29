"""Measured ray paths and hard contacts in the saved, animated Blender scene."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
def tree(objects):
 vs=[];fs=[]
 for o in objects:
  off=len(vs);vs.extend([o.matrix_world@v.co for v in o.data.vertices]);fs.extend([tuple(off+i for i in p.vertices) for p in o.data.polygons])
 return BVHTree.FromPolygons(vs,fs)
S.frame_set(175);bpy.context.view_layer.update()
walls=tree([O['Upper gallery solid parapet'],O['Parapet carved cap']])
eyes=[o for o in O if o.name.startswith('Girl red coat pupil')]
E=sum((o.matrix_world.translation for o in eyes),Vector())/len(eyes)
def reflect_hit(origin,target,pivot,normal):
 virtual=target-2*(target-pivot).dot(normal)*normal
 d=(virtual-origin).normalized();distance=(pivot-origin).dot(normal)/d.dot(normal)
 return origin+d*distance
samples=[];grip=[];wheel=[];support=[];direct_all=[];after_all=[];angles=[]
for f in range(1,385):
 S.frame_set(f);bpy.context.view_layer.update()
 ray=O['Ray path master'].matrix_world.translation
 mirror=O['True specular mirror surface'];M=mirror.matrix_world;C=M.translation;N=(M.to_3x3()@Vector((0,0,1))).normalized()
 # Fixed seated eye anchor avoids confusing the ending head turn with the optical aim.
 direct=walls.ray_cast(E,(ray-E).normalized(),(ray-E).length)
 hit=reflect_hit(E,ray,C,N);local=M.inverted()@hit
 raydir=(ray-hit).normalized();bounced=raydir-2*raydir.dot(N)*N;want=(E-hit).normalized()
 err=math.degrees(math.acos(max(-1,min(1,(-bounced).dot(want)))))
 bypass=walls.ray_cast(hit+raydir*.01,raydir,(ray-hit).length-.01)
 direct_all.append(direct[0] is not None);angles.append(err)
 if f>=168:after_all.append(abs(local.x)<2.18 and abs(local.y)<1.32 and bypass[0] is None)
 a=O['Cleaner right arm bank'];hand=a.matrix_world@Vector((.423,-.09,-.42));target=O['Positive mirror locking knob'].matrix_world.translation
 grip.append((hand-target).length)
 if f in [1,96,121,144,168,175,192,264,325,368,384]:
  samples.append({'frame':f,'direct_center_blocked_by_parapet':direct[0] is not None,'reflected_ray_clears_parapet':bypass[0] is None,'mirror_hit_local_m':list(local),'inside_active_mirror':abs(local.x)<2.18 and abs(local.y)<1.32,'reflection_angle_error_degrees':err,'reflected_ray_height_m':hit.z})
 for o in [o for o in O if o.name.startswith('Rear tyre') or o.name.startswith('Front caster tyre')]:
  z=min((o.matrix_world@v.co).z for v in o.data.vertices);wheel.append(z)
 for o in [o for o in O if o.name.startswith('Mirror floor foot')]:
  support.append(min((o.matrix_world@v.co).z for v in o.data.vertices))
assert all(x['direct_center_blocked_by_parapet'] for x in samples),samples
assert all(direct_all) and all(after_all)
assert all(x['inside_active_mirror'] and x['reflected_ray_clears_parapet'] for x in samples if x['frame']>=168),samples
assert max(grip)<.001,max(grip)
assert max(abs(x) for x in wheel)<.0001,(min(wheel),max(wheel))
assert max(abs(x) for x in support)<.0001,(min(support),max(support))
report={'frames_checked':384,'eye_world_m':list(E),'all_384_direct_center_paths_blocked':all(direct_all),'all_217_post_reveal_paths_inside_and_clear':all(after_all),'maximum_optical_residual_degrees':max(angles),'optical_samples':samples,'cleaner_pivot_grip_max_error_m':max(grip),'wheel_floor_contact_z_range_m':[min(wheel),max(wheel)],'mirror_support_floor_contact_z_range_m':[min(support),max(support)],'scope':'True mirror normal and single ray center, opaque parapet BVH, exact hand endpoint, rendered tyre meshes, support meshes. Not a full collision or biomechanics simulation.'}
(D/'checks/physical.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
