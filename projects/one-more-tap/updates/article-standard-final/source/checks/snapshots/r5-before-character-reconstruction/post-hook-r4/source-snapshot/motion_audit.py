import bpy,json,sys
from pathlib import Path
S=bpy.context.scene;D=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];tag=args[0] if args else 'r4'
rows=[];last={};dt=1/(2*S.render.fps);control_rows=[];control_last={};bone_rows=[]
controls=[bpy.data.objects[n] for n in ['JO MASTER','ADA MASTER','JO expressive head','ADA expressive head','JO glove-1','JO glove1','ADA glove-1','ADA glove1','HAMMER grip']]
for half in range(2*240,2*345+1):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 for o in controls:
  point=o.matrix_world.translation.copy()
  if o.name in control_last:
   dist=(point-control_last[o.name]).length;control_rows.append(dict(frame=f,name=o.name,displacement_m=dist,elapsed_s=dt,speed_m_per_s=dist/dt))
  control_last[o.name]=point
 for o in bpy.data.objects:
  if o.name.startswith(('JO thigh','JO shin')):bone_rows.append(dict(frame=f,name=o.name,joint_to_joint_length_m=2*(o.scale.z-.3*o.scale.x)))
 for side in [-1,1]:
  o=bpy.data.objects['JO silver tap plate'+str(side)];v=o.matrix_world.translation.copy()
  if side in last:
   prev,point=last[side];d=(v-point).length;rows.append(dict(from_frame=prev,to_frame=f,side=side,distance_m=d,elapsed_s=dt,speed_m_per_s=d/dt))
  last[side]=(f,v)
worst=max(rows,key=lambda x:x['speed_m_per_s']);report=dict(tag=tag,fps=S.render.fps,sampling_interval_frames=.5,sampling_interval_s=dt,shoe_speed_limit_m_per_s=5.0,worst=worst,passed=worst['speed_m_per_s']<=5.0,rows=rows)
report['control_motion_maxima']={o.name:max((r for r in control_rows if r['name']==o.name),key=lambda r:r['speed_m_per_s']) for o in controls};report['longest_leg_segment']=max(bone_rows,key=lambda r:r['joint_to_joint_length_m']);report['shortest_leg_segment']=min(bone_rows,key=lambda r:r['joint_to_joint_length_m'])
(D/'checks'/('motion-'+tag+'.json')).write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2));print('MOTION_GATE_'+('PASS' if report['passed'] else 'FAIL'),flush=True)
if tag!='r3-known-bad':assert report['passed'],worst
