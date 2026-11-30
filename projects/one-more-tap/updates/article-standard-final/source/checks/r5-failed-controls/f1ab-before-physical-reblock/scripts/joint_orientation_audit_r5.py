"""Audits actual r5 armature axes/landmarks at every native and half frame."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;rows=[];failures=[];skin=[];TOL=.005
# Hand aperture booleans do not change armature landmarks or the four body skins measured here.
# Their actual evaluated contact surfaces are tested in the separate rail/contact audits.
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.name=='Fitted opposing grip aperture':mod.show_viewport=False

def project(v,axis):return v-axis*v.dot(axis)
def angle(a,b):return math.degrees(a.normalized().angle(b.normalized())) if a.length and b.length else 0
for half in range(2,769):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 for actor in ['ADA','JO']:
  rig=bpy.data.objects[actor+' anatomical deformation'];R=bpy.data.objects[actor+' MASTER'].matrix_world.to_3x3()
  for side in [-1,1]:
   for label,parts in [('knee',('thigh','shin')),('elbow',('upperarm','forearm'))]:
    up=rig.pose.bones[parts[0]+str(side)];lo=rig.pose.bones[parts[1]+str(side)];a=up.head.copy();b=(up.tail+lo.head)*.5;c=lo.tail.copy();axis=(c-a).normalized();bend=project(b-(a+c)*.5,axis)
    if label=='knee':
     shoe=bpy.data.objects[actor+' tap shoe'+str(side)];direction=shoe.matrix_local.to_3x3()@Vector((0,-1,0));expected=project(direction,axis)
    else:expected=project(a+Vector((side*(.25 if actor=='ADA' else .30),-.60,(-.22 if actor=='ADA' else (.65 if side<0 else .25))))-(a+c)*.5,axis)
    alignment=bend.normalized().dot(expected.normalized()) if bend.length>.00001 and expected.length>.00001 else 1
    cross=(b-a).cross(c-b);hinge=up.matrix.to_3x3().col[0].normalized();hinge_error=angle(hinge,cross) if cross.length>.000001 else 0
    joint_gap=(up.tail-lo.head).length;flexion=180-angle(a-b,c-b)
    row={'frame':f,'actor':actor,'side':side,'anatomical_side':'RIGHT' if side<0 else 'LEFT','joint':label,'native_upper_bone':up.name,'native_lower_bone':lo.name,'local_landmarks':[list(a),list(b),list(c)],'flexion_degrees':flexion,'anterior_or_declared_elbow_pole_alignment':alignment,'native_hinge_axis_error_degrees':hinge_error,'native_joint_endpoint_gap_m':joint_gap,'native_hinge_axis':list(hinge),'longitudinal_axis':list(up.matrix.to_3x3().col[1].normalized())}
    reasons=[]
    if alignment<.95:reasons.append('bend plane deviates from anatomical pole')
    if hinge_error>5:reasons.append('native hinge axis fails to track flexion normal')
    if joint_gap>TOL:reasons.append('native joint endpoint separation exceeds 5mm')
    if flexion>155:reasons.append('extreme flexion above declared 155 degree stylized bound')
    if reasons:failures.append(dict(**row,reasons=reasons))
    rows.append(row)
  for side in [-1,1]:
   fore=rig.pose.bones['forearm'+str(side)];hand=bpy.data.objects[actor+' glove'+str(side)];prox=(fore.head-fore.tail).normalized();handup=(hand.matrix_local.to_3x3()@Vector((0,0,1))).normalized();wrist_angle=angle(prox,handup)
   shin=rig.pose.bones['shin'+str(side)];shoe=bpy.data.objects[actor+' tap shoe'+str(side)];up=(shoe.matrix_local.to_3x3()@Vector((0,0,1))).normalized();toe=(shoe.matrix_local.to_3x3()@Vector((0,-1,0))).normalized();right=(shoe.matrix_local.to_3x3()@Vector((1,0,0))).normalized();tibia=(shin.head-shin.tail).normalized();dorsi=math.degrees(math.atan2(tibia.dot(toe),tibia.dot(up)));inversion=math.degrees(math.atan2(tibia.dot(right),tibia.dot(up)))
   for joint,measurement,limit in [('wrist_alignment',wrist_angle,75),('ankle_dorsiflexion',dorsi,45),('ankle_inversion',abs(inversion),30)]:
    row={'frame':f,'actor':actor,'side':side,'anatomical_side':'RIGHT' if side<0 else 'LEFT','joint':joint,'degrees':measurement,'declared_limit_degrees':limit};rows.append(row)
    if measurement>limit or joint=='ankle_dorsiflexion' and measurement < -55:failures.append(dict(**row,reasons=['local wrist/ankle alignment exceeds declared screening bound; requires pose review']))
  if f in [1,108,154,254,280,318,326,338,340,344,356,384]:
   for name in [actor+' continuous shoulder elbow anatomy',actor+' continuous pelvis articulated legs']:
    ob=bpy.data.objects[name];ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();vv=[ev.matrix_world@v.co for v in me.vertices];ff=[tuple(p.vertices) for p in me.polygons];tree=BVHTree.FromPolygons(vv,ff)
    for side in [-1,1]:
     joint='elbow' if 'shoulder' in name else 'knee';bone=rig.pose.bones[('upperarm' if joint=='elbow' else 'thigh')+str(side)];p=rig.matrix_world@bone.tail;near=tree.find_nearest(p);skin.append({'frame':f,'actor':actor,'side':side,'anatomical_side':'RIGHT' if side<0 else 'LEFT','joint':joint,'evaluated_mesh':name,'evaluated_vertices':len(vv),'bone_landmark_to_actual_skin_surface_m':near[3] if near else None})
    ev.to_mesh_clear()
 if half%48==0:print('R5_JOINT_PROGRESS',f,len(failures),flush=True)
r={'native_sha256':hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),'source_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [D/'scripts/build.py',D/'scripts/reconstruct_r5.py']},'frame_range':[1,384],'sample_interval_frames':.5,'samples':767,'joint_samples':len(rows),'actual_native_bones_not_hidden_primitives':True,'definitions':{'coordinates':'Actor-local +X is anatomical LEFT, -X anatomical RIGHT, +Y rear, +Z up; actual face front and shoe toe are -Y. RIGHT = forward cross up = -X. Raw source side signs and bone/object names are unchanged. Each limb bone native Y follows proximal-to-distal anatomy; native X is the computed flexion hinge normal, Z = X cross Y. Shoulder and hip are free multi-axis roots; hand/forearm roll is separate from elbow bending.','knees':'Anterior pole = actual current shoe toe axis projected perpendicular to actual native hip-ankle chord. Knee must project in that same direction, bilaterally.','elbows':'Humeral flexion plane is established by an actor-local anterior/outward/down pole (side*0.25 ADA or side*0.30 JO, -0.60, -0.22 ADA / +0.65 JO hammer arm / +0.25 JO brace arm) from shoulder; native humerus X and forearm X share the hinge normal. Palm roll is independently keyed.','thresholds':'Alignment >=0.95; native hinge normal error <=5 degrees; articulated bone endpoint gap <=5mm; flexion <=155 degrees. No claim that these alone certify anatomical realism.'},'failures':failures,'passed':not failures,'rows':rows,'evaluated_skin_landmark_checks':skin,'limits':['Evaluated native bones and selected actual deformed skin landmarks, not the deleted oval controls.','A pole/axis check cannot certify muscle volume, anatomical proportions, realistic forces, full whole-body contact or medical anatomy.','Arm lengths retain stylized reach scaling required by the authored contact staging. Wrists/ankles and extreme pose appearance require the accompanying side/front/rear image inspection.']}
(D/'checks/r5-joint-orientation-audit.json').write_text(json.dumps(r,indent=2));print('R5_JOINT_AUDIT',r['passed'],len(failures),flush=True)
