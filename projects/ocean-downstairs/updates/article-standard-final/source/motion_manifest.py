"""Inventory and motion deltas of the current saved scene; no edits or rendering."""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
names=['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner']
rigs={n:[O[n+' locomotion']]+list(O[n+' locomotion'].children_recursive) for n in names}
previous={};max_delta={};roots={n:[] for n in names};anchor=[];grip=[]
for f in range(1,385):
 S.frame_set(f);bpy.context.view_layer.update()
 for n,obs in rigs.items():
  r=O[n+' locomotion'];p=r.matrix_world.translation
  if f in [1,48,96,144,192,240,264,288,304,326,368,384]:roots[n].append({'frame':f,'xyz_m':list(p),'yaw_degrees':math.degrees(r.rotation_euler.z)})
  for o in obs:
   p=o.matrix_world.translation.copy();q=o.matrix_world.to_quaternion()
   if o.name in previous:
    pp,pq=previous[o.name];d=(p-pp).length;angle=math.degrees(min(pq.rotation_difference(q).angle,2*math.pi-pq.rotation_difference(q).angle))
    if d>max_delta.get(o.name,{}).get('translation_m',-1):max_delta[o.name]={'translation_m':d,'frame':f,'rotation_degrees_same_frame':angle}
   previous[o.name]=(p,q)
 anchor.append(list(O['Girl red coat locomotion'].matrix_world.translation))

inventory={n:[{'name':o.name,'type':o.type,'data':o.data.name if o.data else None,'parent':o.parent.name if o.parent else None} for o in obs] for n,obs in rigs.items()}
report={'scene':str(D/'An Ocean Downstairs.blend'),'sha256':hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),
 'frame_start':S.frame_start,'frame_end':S.frame_end,'fps':S.render.fps,'seconds':384/S.render.fps,
 'root_samples':roots,'inventory':inventory,'largest_object_origin_deltas':sorted([{'object':n,**v} for n,v in max_delta.items()],key=lambda x:x['translation_m'],reverse=True)[:25],
 'seated_anchor_max_drift_m':max((Vector(a)-Vector(anchor[0])).length for a in anchor),
 'grasp_surface_evidence':'checks/grasp-solids-r4.json',
 'cameras':[{'frame':m.frame,'camera':m.camera.name} for m in S.timeline_markers if m.camera],
 'scope':'Persistent native datablocks and hierarchy, root positions, all child object origin frame deltas, girl seated root anchor. Origin deltas are not max surface-vertex displacements or biomechanics.'}
(D/'checks/native-motion-r4.json').write_text(json.dumps(report,indent=2));print('NATIVE_MOTION_DONE',report['seated_anchor_max_drift_m'],report['largest_object_origin_deltas'][:3],report['grasp_surface_evidence'],flush=True)
