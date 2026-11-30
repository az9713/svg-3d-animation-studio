"""Actual evaluated native segment invariance, separate from endpoint/hinge orientation."""
import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;TOL=.00001;stats={};failures=[];reach=[]
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.name=='Fitted opposing grip aperture':mod.show_viewport=False
for actor in ['ADA','JO']:
 rig=bpy.data.objects[actor+' anatomical deformation']
 for bone in rig.data.bones:
  if bone.name!='body':stats[actor+'/'+bone.name]={'actor':actor,'bone':bone.name,'anatomical_side':'RIGHT' if bone.name.endswith('-1') else 'LEFT','rest_length_m':bone.length,'minimum_actual_length_m':1e9,'maximum_actual_length_m':0,'minimum_frame':None,'maximum_frame':None,'maximum_absolute_scale_deviation':0}
for half in range(2,769):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 for actor in ['ADA','JO']:
  rig=bpy.data.objects[actor+' anatomical deformation']
  for bone in rig.pose.bones:
   if bone.name=='body':continue
   p=rig.matrix_world@bone.head;q=rig.matrix_world@bone.tail;actual=(q-p).length;row=stats[actor+'/'+bone.name];rest=row['rest_length_m'];scale_error=max(abs(v-1) for v in bone.scale);row['maximum_absolute_scale_deviation']=max(row['maximum_absolute_scale_deviation'],scale_error)
   if actual<row['minimum_actual_length_m']:row['minimum_actual_length_m']=actual;row['minimum_frame']=f
   if actual>row['maximum_actual_length_m']:row['maximum_actual_length_m']=actual;row['maximum_frame']=f
   if abs(actual-rest)>TOL or scale_error>TOL:failures.append({'frame':f,'actor':actor,'bone':bone.name,'anatomical_side':row['anatomical_side'],'rest_length_m':rest,'actual_length_m':actual,'length_error_m':actual-rest,'native_pose_scale':list(bone.scale)})
  for side in [-1,1]:
   for label,parts in [('arm',('upperarm','forearm')),('leg',('thigh','shin'))]:
    a=rig.pose.bones[parts[0]+str(side)];b=rig.pose.bones[parts[1]+str(side)];d=(a.head-b.tail).length;length=rig.data.bones[a.name].length+rig.data.bones[b.name].length
    reach.append({'frame':f,'actor':actor,'raw_side':side,'anatomical_side':'RIGHT' if side<0 else 'LEFT','chain':label,'endpoint_distance_m':d,'fixed_rest_chain_length_m':length,'reach_excess_m':max(0,d-length)})
r={'native_sha256':hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),'samples':767,'frames':[1,384],'subframe_interval':.5,'length_tolerance_m':TOL,'scale_tolerance':TOL,'handedness':'front -Y, up +Z, raw side -1 anatomical RIGHT, +1 anatomical LEFT','segment_summary':list(stats.values()),'scale_or_length_failures':failures,'chain_reach_samples':reach,'maximum_reach_excess_m':max(x['reach_excess_m'] for x in reach),'passed':not failures and max(x['reach_excess_m'] for x in reach)<=TOL,'scope':'Actual native pose-bone head/tail world distances and pose scale, every frame and half frame, both actors. Connected endpoints or correct flexion planes alone do not satisfy this gate.'}
(D/'checks/r5-segment-invariance-audit.json').write_text(json.dumps(r,indent=2));print('SEGMENT_INVARIANCE',r['passed'],len(failures),'max_reach_excess',r['maximum_reach_excess_m'],flush=True)
