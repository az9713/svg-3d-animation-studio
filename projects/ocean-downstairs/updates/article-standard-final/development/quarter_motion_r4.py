"""Supplementary actual-native quarter-frame speed, transition, and prop check."""
import bpy,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
phase_path=D/'checks/gait-phases-r4.json';phases={r['actor']:r for r in json.loads(phase_path.read_text())} if phase_path.exists() else {}
names=['Guide','Child 1','Child 2','Child 3'];feet=[O[n+' shoe '+s] for n in names for s in ['left','right']]
palm=next(o for o in O['Guide wrist right'].children if o.name.startswith('Guide hand'));surface_objects=feet+[palm,O['Blue pennant staff'],O['Editable blue pennant cloth']];surface_coords={};surface_previous={};surface_max={};surface_transition={};surface_turnback={}
S.frame_set(1);bpy.context.view_layer.update()
for ob in surface_objects:
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();surface_coords[ob.name]=np.array([[*v.co,1.]for v in m.vertices]);e.to_mesh_clear()
prev={};maxfeet={};transition={};turnback={};grip=[];roots={};rootprev={}
for j in range(1533):
 f=1+j*.25;S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
 for o in feet:
  p=o.matrix_world.translation.copy()
  if o.name in prev:
   q=prev[o.name];speed=(p-q).length*96;row={'object':o.name,'frame':f,'metres_per_second':speed,'quarter_frame_delta_m':speed/96,'equivalent_frame_delta_m':speed/24}
   if speed>maxfeet.get(o.name,{}).get('metres_per_second',-1):maxfeet[o.name]=row
   actor=o.name.split(' shoe ')[0];turn_end=phases.get(actor,{}).get('descent_start',{'Guide':8.6,'Child 1':8.7,'Child 2':7.3,'Child 3':7.4}[actor])
   if turn_end-2.1<=(f-1)/24<=turn_end and speed>turnback.get(o.name,{}).get('metres_per_second',-1):turnback[o.name]=row
   down_end=phases.get(actor,{}).get('descent_end',{'Guide':12.3,'Child 1':11.9,'Child 2':10.1,'Child 3':9.8}[actor])
   if down_end-.85<=(f-1)/24<=down_end+.55 and -1.35<p.y<-.25 and p.z<.65 and speed>transition.get(o.name,{}).get('metres_per_second',-1):transition[o.name]=row
  prev[o.name]=p
 for ob in surface_objects:
  points=(surface_coords[ob.name]@np.array(ob.matrix_world).T)[:,:3]
  if ob.name in surface_previous:
   deltas=points-surface_previous[ob.name];ds=np.einsum('ij,ij->i',deltas,deltas);ix=int(np.argmax(ds));speed=float(math.sqrt(ds[ix])*96);row={'object':ob.name,'frame':f,'actual_evaluated_vertex':ix,'metres_per_second':speed,'quarter_frame_delta_m':speed/96,'equivalent_frame_delta_m':speed/24,'previous_world_m':surface_previous[ob.name][ix].tolist(),'world_m':points[ix].tolist()}
   if speed>surface_max.get(ob.name,{}).get('metres_per_second',-1):surface_max[ob.name]=row
   if ob in feet:
    actor=ob.name.split(' shoe ')[0];phase=phases[actor];t=(f-1)/24
    if phase['stair_turn_start']<=t<=phase['descent_start'] and speed>surface_turnback.get(ob.name,{}).get('metres_per_second',-1):surface_turnback[ob.name]=row
    point=ob.matrix_world.translation
    if phase['descent_end']-.85<=t<=phase['descent_end']+.55 and -1.35<point.y<-.25 and point.z<.65 and speed>surface_transition.get(ob.name,{}).get('metres_per_second',-1):surface_transition[ob.name]=row
  surface_previous[ob.name]=points
 for n in names:
  p=O[n+' locomotion'].matrix_world.translation.copy()
  if n in rootprev:roots[n]=max(roots.get(n,0),(p-rootprev[n]).length*96)
  rootprev[n]=p
 wrist=O['Guide wrist right'];palm=next(o for o in wrist.children if o.name.startswith('Guide hand'));point=min(palm.data.vertices,key=lambda v:v.co.x*v.co.x+v.co.y*v.co.y).co;hand=palm.matrix_world@point;pole=O['Guide pennant grip'].matrix_world@Vector((0,0,.030))
 grip.append({'frame':f,'error_m':abs((hand-pole).length-.015*O['Guide locomotion'].scale.x)})
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'sample_times':1533,'stride_frames':.25,'maximum_foot_origin_speed':sorted(maxfeet.values(),key=lambda r:r['metres_per_second'],reverse=True),'maximum_turnback_speed':sorted(turnback.values(),key=lambda r:r['metres_per_second'],reverse=True),'maximum_stair_floor_transition_speed':sorted(transition.values(),key=lambda r:r['metres_per_second'],reverse=True),'maximum_actual_surface_speed':sorted(surface_max.values(),key=lambda r:r['metres_per_second'],reverse=True),'maximum_surface_turnback_speed':sorted(surface_turnback.values(),key=lambda r:r['metres_per_second'],reverse=True),'maximum_surface_stair_floor_transition_speed':sorted(surface_transition.values(),key=lambda r:r['metres_per_second'],reverse=True),'maximum_root_speed_m_s':roots,'guide_grip_worst':max(grip,key=lambda r:r['error_m']),'scope':'Actual saved-native transforms at quarter frames. Finite-difference speed estimate, not continuous maximum velocity/acceleration. Stair-floor window: authored descent end minus .85s through plus .55s; shoe center y between-1.35 and-.25m, z below.65m. Origin metrics remain labeled separately. Additional surface metrics measure every evaluated rigid shoe, Guide gripping hand, staff and pennant cloth vertex at the same quarter frames, with actual vertex/world witnesses; local evaluated topology cached because these film shapes are rigid. This is not an exhaustive all-body maximum or a continuous-time velocity bound. physical.py and all_human_support separately check actual support surfaces.'}
(D/'checks/quarter-motion-r4.json').write_text(json.dumps(report,indent=2));print('R4_QUARTER_MOTION',json.dumps(report),flush=True)
