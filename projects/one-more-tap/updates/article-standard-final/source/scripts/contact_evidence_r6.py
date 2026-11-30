"""Bounded evaluated JO leg/contact instrument and Workbench transfer evidence.
No artistic self-score. Sampling is not continuous collision proof.
"""
import bpy,sys,math,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'scripts'))
import contact_plan_r6 as plan
S=bpy.context.scene;OUT=D/'checks/r6-contact-trial';rig=bpy.data.objects['JO anatomical deformation'];dg=bpy.context.evaluated_depsgraph_get()
# Grip bores do not affect legs or static support queries. Disable their expensive
# evaluation in this read-only instrument; the saved trial retains original modifiers.
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.type=='BOOLEAN':mod.show_viewport=False
def tree(ob):
 ev=ob.evaluated_get(dg);me=ev.to_mesh();verts=[ev.matrix_world@v.co for v in me.vertices];faces=[tuple(p.vertices) for p in me.polygons];ev.to_mesh_clear();return BVHTree.FromPolygons(verts,faces)
supports={o.name:tree(o) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('R6 rung','Fixed stage plank','Understage floor'))}
obstacles={o.name:tree(o) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('R6 rung','Fixed stage plank','Hatch ladder rail'))}
bounds={}
for n in obstacles:
 ob=bpy.data.objects[n];ev=ob.evaluated_get(dg);me=ev.to_mesh();vs=[ev.matrix_world@v.co for v in me.vertices];ev.to_mesh_clear()
 bounds[n]=([min(v[i] for v in vs)-.00001 for i in range(3)],[max(v[i] for v in vs)+.00001 for i in range(3)])
shoe_points={}
for side in (-1,1):
 shoe=bpy.data.objects['JO tap shoe'+str(side)];points=[]
 for ob in bpy.data.objects:
  if ob.parent==shoe and ob.type=='MESH':
   ev=ob.evaluated_get(dg);me=ev.to_mesh();M=shoe.matrix_world.inverted()@ev.matrix_world
   points.extend(M@v.co for v in me.vertices);ev.to_mesh_clear()
 shoe_points[side]=points
fail=[];stats={};contact=[];min_clearance=(1e9,None);max_ankle=(0,None);max_gap=(0,None);max_length=(0,None);max_scale=0.
# Integer and half frames throughout; eighth-frame off-grid checks at every
# release, settle and intermediate transfer stage.
samples=set(i/2 for i in range(2,769))
for s,a,b,p,y,n in plan.STEPS:
 for anchor in [a+(b-a)*t for t in (0,.22,.24,.42,.5,.72,.76,1)]:
  for dt in (-.125,0,.125):
   if 1<=anchor+dt<=384:samples.add(round(anchor+dt,6))
for index,f in enumerate(sorted(samples)):
 S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 for side in (-1,1):
  fp=plan.foot(f,side);ankle=Vector(fp['position']);pb=rig.pose.bones['shin'+str(side)];actual=rig.matrix_world@pb.tail;error=(actual-ankle).length
  if error>max_ankle[0]:max_ankle=(error,(f,side))
  for part in ('thigh','shin'):
   pb=rig.pose.bones[part+str(side)];length=(rig.matrix_world@pb.tail-rig.matrix_world@pb.head).length;err=abs(length-plan.LEG_LENGTH)
   max_scale=max(max_scale,max(abs(v-1) for v in pb.scale))
   if err>max_length[0]:max_length=(err,(f,side,part,length))
  sole=bpy.data.objects['JO silver tap plate'+str(side)];ev=sole.evaluated_get(dg);me=ev.to_mesh();verts=[ev.matrix_world@v.co for v in me.vertices];ev.to_mesh_clear()
  sole_z=min(v.z for v in verts)
  # Real mesh downward ray hits from the centre of the sole, rather than using
  # a nominal marker. The bottom plane spans this point on the actual tap plate.
  found=[]
  for n,t in supports.items():
   hit,normal,face,dist=t.ray_cast(Vector((ankle.x,ankle.y,ankle.z+.25)),Vector((0,0,-1)),4.)
   if hit is not None and hit.z<=ankle.z+.001:found.append((hit.z,n))
  if fp['phase']=='stance':
   appropriate=[v for v in found if v[1].startswith(fp['support'])]
   if not appropriate:fail.append(dict(frame=f,side=side,kind='missing_actual_support',expected=fp['support']))
   else:
    z,n=max(appropriate);gap=sole_z-z
    if abs(gap)>max_gap[0]:max_gap=(abs(gap),(f,side,n,gap))
    if abs(gap)>.002:fail.append(dict(frame=f,side=side,kind='sole_support_gap',support=n,gap=gap))
  # Actual plate vertices checked against every obstacle mesh. A signed nearest
  # surface distance detects penetration even when one shape contains the other.
  shoe=bpy.data.objects['JO tap shoe'+str(side)];foot_verts=verts+[shoe.matrix_world@v for v in shoe_points[side]]
  flo=[min(v[i] for v in foot_verts) for i in range(3)];fhi=[max(v[i] for v in foot_verts) for i in range(3)]
  for n,t in obstacles.items():
   lo,hi=bounds[n]
   if any(fhi[i]<lo[i] or flo[i]>hi[i] for i in range(3)):continue
   for v in foot_verts:
    if any(v[i]<lo[i] or v[i]>hi[i] for i in range(3)):continue
    hit,normal,face,dist=t.find_nearest(v)
    if hit is None:continue
    signed=(v-hit).dot(normal)
    if signed<-.001 and dist>.001:
     # nearest-negative is an inside test only for a closed convex support. These
     # individual bevelled boxes/cylinders/ellipsoidal rails are convex solids.
     fail.append(dict(frame=f,side=side,kind='actual_footwear_inside_obstacle',object=n,depth_m=dist));break
  # Explicit stance immobility follows from parentless sole/shoe world keys;
  # additionally measure world centre against the executable schedule.
  drift=(sole.matrix_world.translation+Vector((0,0,.086))-ankle).length
  if fp['phase']=='stance' and drift>.00002:fail.append(dict(frame=f,side=side,kind='stance_sliding',distance_m=drift))
 if index%150==0:print('R6_CHECK_PROGRESS',index,len(samples),flush=True)
report=dict(native_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),instrument_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),samples=len(samples),sample_frames=sorted(samples),integer_half_and_transition_eighth_samples=True,maximum_actual_segment_error_m=max_length,maximum_pose_scale_error=max_scale,maximum_actual_ankle_to_plan_error_m=max_ankle,maximum_stance_sole_support_gap_m=max_gap,failures=fail,passed=not fail and max_length[0]<.00001 and max_ankle[0]<.002,scope='JO actual pose bone leg lengths; actual tap plate world stance/support rays plus evaluated leather-upper/heel/plate vertex containment in each fixed closed convex support/rail. Does not certify edge-only crossings, leg skin/clothing, arms, hands, dynamics or whole-film art. Sampling is not a continuous-time proof.')
(OUT/'physical-measurements.json').write_text(json.dumps(report,indent=2))
print('R6_CONTACT_CHECK',report['passed'],'failures',len(fail),'ankle',max_ankle,'length',max_length,flush=True)
# Actual geometry-only Workbench renders, no textures and no GPU/Cycles workload.
S.timeline_markers.clear();S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2
S.render.resolution_x=960;S.render.resolution_y=720;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
S.display.shading.light='STUDIO';S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.57,.57,.57);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='WORLD';S.world.color=(.05,.05,.05)
for ob in bpy.data.objects:
 if ob.type in ('MESH','CURVE','FONT'):ob.hide_render=not(ob.name.startswith(('JO ','R6 rung','Hatch ladder','Fixed stage plank')))
camdata=bpy.data.cameras.new('R6 contact evidence camera');cam=bpy.data.objects.new('R6 contact evidence camera',camdata);bpy.context.collection.objects.link(cam);S.camera=cam;camdata.type='ORTHO';camdata.ortho_scale=3.85
ledger=[]
for f in (316,323,330,337,344,366,378):
 S.frame_set(f);target=Vector((.95,.75,.45))
 for name,offset in [('front',(0,-7,0)),('side',(-7,0,0))]:
  cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();path=OUT/('transfer-%03d-%s.png'%(f,name));S.render.filepath=str(path);bpy.ops.render.render(write_still=True)
  ledger.append(dict(frame=f,view=name,path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
(OUT/'render-receipt.json').write_text(json.dumps(dict(native_sha256=report['native_sha256'],renderer='BLENDER_WORKBENCH actual saved-scene geometry, single clay colour, textures disabled',renders=ledger,artistic_verdict='UNVERIFIED; fresh parent-commissioned review required'),indent=2))
print('R6_EVIDENCE_COMPLETE',len(ledger),flush=True)
