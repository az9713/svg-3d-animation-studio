"""Measured ray paths and hard contacts in the saved, animated Blender scene."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects;native_sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
def tree(objects):
 vs=[];fs=[]
 for o in objects:
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();off=len(vs);vs.extend([e.matrix_world@v.co for v in m.vertices]);fs.extend([tuple(off+i for i in p.vertices) for p in m.polygons]);e.to_mesh_clear()
 return BVHTree.FromPolygons(vs,fs)
S.frame_set(175);bpy.context.view_layer.update()
walls=tree([O['Upper gallery solid parapet'],O['Parapet carved cap']])
eyes=[o for o in O if o.name.startswith('Girl red coat pupil')]
E=sum((o.matrix_world.translation for o in eyes),Vector())/len(eyes)
def reflect_hit(origin,target,pivot,normal):
 virtual=target-2*(target-pivot).dot(normal)*normal
 d=(virtual-origin).normalized();distance=(pivot-origin).dot(normal)/d.dot(normal)
 return origin+d*distance
plate_tree=tree([o for o in O if o.name.startswith('Wheelchair foot plate')]);seated_feet=[]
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
 wrist=O['Cleaner wrist left'];palm=next(o for o in wrist.children if o.name.startswith('Cleaner hand'));knob=tree([O['Positive mirror locking knob']]);grip.append(min((palm.matrix_world@v.co-knob.find_nearest(palm.matrix_world@v.co)[0]).length for v in palm.data.vertices))
 if f in [1,96,121,144,168,175,192,264,325,368,384]:
  samples.append({'frame':f,'direct_center_blocked_by_parapet':direct[0] is not None,'reflected_ray_clears_parapet':bypass[0] is None,'mirror_hit_local_m':list(local),'inside_active_mirror':abs(local.x)<2.18 and abs(local.y)<1.32,'reflection_angle_error_degrees':err,'reflected_ray_height_m':hit.z})
 for o in [o for o in O if o.name.startswith('Rear tyre') or o.name.startswith('Front caster tyre')]:
  z=min((o.matrix_world@v.co).z for v in o.data.vertices);wheel.append(z)
 for shoe in [o for o in O if o.name.startswith('Girl polished shoe')]:
  low=min((shoe.matrix_world@v.co for v in shoe.data.vertices),key=lambda p:p.z);floorhit=plate_tree.ray_cast(low+Vector((0,0,1)),Vector((0,0,-1)));assert floorhit[0] is not None;seated_feet.append(abs(low.z-floorhit[0].z))
 for o in [o for o in O if o.name.startswith('Mirror floor foot')]:
  support.append(min((o.matrix_world@v.co).z for v in o.data.vertices))
assert all(x['direct_center_blocked_by_parapet'] for x in samples),samples
assert all(direct_all) and all(after_all)
assert all(x['inside_active_mirror'] and x['reflected_ray_clears_parapet'] for x in samples if x['frame']>=168),samples
assert max(seated_feet)<.0001,max(seated_feet)
grip_passed=max(grip)<.001
assert max(abs(x) for x in wheel)<.0001,(min(wheel),max(wheel))
assert max(abs(x) for x in support)<.0001,(min(support),max(support))
report={'native_sha256':native_sha,'frames_checked':384,'eye_world_m':list(E),'all_384_direct_center_paths_blocked':all(direct_all),'all_217_post_reveal_paths_inside_and_clear':all(after_all),'maximum_optical_residual_degrees':max(angles),'optical_samples':samples,'seated_shoe_footplate_max_gap_m':max(seated_feet),'cleaner_pivot_grip_max_error_m':max(grip),'wheel_floor_contact_z_range_m':[min(wheel),max(wheel)],'mirror_support_floor_contact_z_range_m':[min(support),max(support)],'scope':'True mirror normal and single ray center, opaque parapet BVH, exact hand endpoint, rendered tyre meshes, support meshes. Not a full collision or biomechanics simulation.'}
(D/'checks/physical.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
# Inspect the actual saved shoes against the modeled tread/floor BVH. The authored
# plan supplies only which foot claims to be planted; geometry proves its contact.
ground=tree([o for o in O if o.type=='MESH' and ((' grounded riser' in o.name and o.name.startswith('Stair ')) or o.name in ['Continuous museum floor','Upper gallery floor'] or o.name.startswith(('Terracotta floor inlay','Crossing floor inlay')))])
plan=json.loads((D/'checks/planted-gait-plan.json').read_text());by_frame={}
for row in plan:by_frame.setdefault(row['frame'],[]).append(row)
previous_support={};max_support_slide=0.;max_plant_gap=0.;minimum_vertex_clearance=99.;max_plan_error=0.;max_root_step=0.;previous_roots={};worst=None
for f in sorted(by_frame):
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
 for row in by_frame[f]:
  name=row['actor'];r=O[name+' locomotion'];prior=previous_roots.get(name)
  if prior is not None:max_root_step=max(max_root_step,(r.matrix_world.translation-prior[1]).length/(f-prior[0]))
  previous_roots[name]=(f,r.matrix_world.translation.copy())
  for ix,suffix in enumerate(['left','right']):
   shoe=O[name+' shoe '+suffix];vertices=[shoe.matrix_world@v.co for v in shoe.data.vertices]
   low=min(vertices,key=lambda p:p.z);hit=ground.ray_cast(Vector((low.x,low.y,30)),Vector((0,0,-1)))
   support_key=(name,ix);prior_support=previous_support.get(support_key)
   if row['planted'][ix] and prior_support and prior_support[0] and (Vector(row['sole_targets'][ix])-prior_support[2]).length<.00001:
    max_support_slide=max(max_support_slide,max((a-b).length for a,b in zip(vertices,prior_support[1])))
   previous_support[support_key]=(row['planted'][ix],vertices,Vector(row['sole_targets'][ix]))
   if row['planted'][ix]:
    assert hit[0] is not None
    max_plant_gap=max(max_plant_gap,abs(low.z-hit[0].z))
   target=Vector(row['sole_targets'][ix]);actual=shoe.matrix_world.translation-Vector((0,0,.065*r.scale.x));max_plan_error=max(max_plan_error,(actual-target).length)
   for vertex in vertices:
    surface=ground.ray_cast(Vector((vertex.x,vertex.y,30)),Vector((0,0,-1)))
    if surface[0] is not None:
     clearance=vertex.z-surface[0].z
     if clearance<minimum_vertex_clearance:minimum_vertex_clearance=clearance;worst={'actor':name,'frame':f,'shoe':suffix,'gap':clearance}
gait={'native_sha256':native_sha,'frames':384,'sample_times':len(by_frame),'actors':4,'actual_shoe_mesh_samples_stride':1,'maximum_planted_surface_displacement_m':max_support_slide,'maximum_planted_sole_gap_m':max_plant_gap,'minimum_shoe_vertex_terrain_clearance_m':minimum_vertex_clearance,'maximum_actual_sole_to_plan_error_m':max_plan_error,'maximum_root_displacement_per_frame_m':max_root_step,'worst_terrain_sample':worst,'scope':'Every authored shoe vertex against actual static tread/floor BVH at every integer, quarter frame and support-boundary samples quantized to 1/64 frame (nearest-time error at most 0.326 ms). Lowest sole vertex contact checked for each planned planted foot; every planted surface vertex checked for displacement while target is unchanged. Root displacement normalized to one frame using actual elapsed fractional frames. No biomechanical or dynamic simulation.'}
gait['passed']=max_support_slide<.0001 and max_plant_gap<.0001 and minimum_vertex_clearance>-.001 and max_plan_error<.0001 and max_root_step<.18
(D/'checks/planted-gait-qa.json').write_text(json.dumps(gait,indent=2));print(json.dumps(gait,indent=2));assert gait['passed']
assert grip_passed,max(grip)
