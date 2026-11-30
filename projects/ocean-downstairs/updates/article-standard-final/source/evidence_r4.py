"""r4 read-only diagnostic renders. No save. Explicit camera binding ledger."""
import bpy,json,hashlib,sys,time
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
out=D/'checks/evidence-ec79';out.mkdir(exist_ok=True);rows=[]
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2
S.render.resolution_x=800;S.render.resolution_y=450;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB'
S.display.shading.light='STUDIO';S.display.shading.color_type='MATERIAL';S.display.shading.show_shadows=True
S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='WORLD'

def render(f,label,cam,kind):
 S.frame_set(int(f),subframe=f%1);S.camera=cam;bpy.context.view_layer.update()
 S.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
 if kind!='current movie camera':assert S.camera==cam,'Unexpected camera binding override'
 rows.append({'frame':f,'path':S.render.filepath,'camera':S.camera.name,'location':list(S.camera.matrix_world.translation),'kind':kind,'engine':S.render.engine,'width':S.render.resolution_x,'height':S.render.resolution_y})
# Retain actual movie-camera states before removing the bindings from this in-memory copy.
if '--contact-only'not in sys.argv:
 for f,label in [(48,'movie-0048-ascent'),(264,'movie-0264-descent'),(304,'movie-0304-exit'),(368,'movie-0368-flock')]:
  S.frame_set(f);render(f,label,S.camera,'current movie camera')
bindings=[{'frame':m.frame,'camera':m.camera.name} for m in S.timeline_markers if m.camera]
for m in S.timeline_markers:m.camera=None
cd=bpy.data.cameras.new('r4 genuine diagnostic camera');cam=bpy.data.objects.new(cd.name,cd);bpy.context.collection.objects.link(cam);cd.lens=48

def aim(loc,target,lens=48):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
# Actual evaluated near-contact time, selected by the saved-native surface audit.
audit=json.loads((D/'checks/actor-contact-r4.json').read_text());assert audit['scene_sha256']==hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),'Stale actor audit';failure=max(audit['overlaps'],key=lambda e:e['triangle_pairs'])if audit['overlaps']else None;actors=failure['actors']if failure else['Child 3','Girl red coat'];f=failure['frame']if failure else audit.get('closest_child3_girl_sample',{}).get('frame',304)
S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
p=O[actors[0]+' locomotion'].matrix_world.translation;q=O[actors[1]+' locomotion'].matrix_world.translation;target=(p+q)/2+Vector((0,0,1.0))
contact_hidden={o.name:o.hide_render for o in O}
contact_keep=set(O[n+' locomotion']for n in actors)
if 'Girl red coat'in actors:contact_keep.add(O['Wheelchair grounded chassis'])
for ob in list(contact_keep):contact_keep.update(ob.children_recursive)
for ob in O:
 if ob.type in {'MESH','CURVE','SURFACE','FONT'}:ob.hide_render=ob not in contact_keep and ob.name!='Continuous museum floor'
S.display.shading.color_type='OBJECT'
for ob in contact_keep:
 if ob.type in {'MESH','CURVE','FONT','SURFACE'}:ob.color=(.64,.64,.64,1)
if failure:
 for pair in failure['surface_pairs']:
  for name in pair:O[name].color=(.95,.08,.06,1)
reference=O[actors[0]+' locomotion'].matrix_world.to_3x3();front=(reference@Vector((0,-1,0))).normalized();right=(reference@Vector((1,0,0))).normalized()
for label,offset in [('front',front*4),('side',right*4),('rear',front*-4)]:
 loc=target+offset;loc.z=1.6;aim(loc,target);render(f,'contact-'+label,cam,'actual worst recorded interactor failure; both complete actors retained; offending surfaces red')
for ob in O:ob.hide_render=contact_hidden.get(ob.name,ob.hide_render)
if '--contact-only'in sys.argv:
 (out/'manifest.json').write_text(json.dumps({'scene_sha256':hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),'renders':rows,'removed_marker_bindings_in_diagnostic_copy':bindings,'native_saved':False,'actual_failed_contact':failure,'status':'Final capped candidate physicalFAIL. Three true actor-front/side/rear Workbench witnesses, not an artistic score or a repaired native. Actual colliding meshes colored red; other parts of both actors and floor retained.'},indent=2));print('R4_CONTACT_WITNESSES_DONE',flush=True);raise SystemExit(0)
# Six explicitly bounded geometry families; scores are left to a fresh reviewer.
S.frame_set(384);bpy.context.view_layer.update()
baseline_hidden={o.name:o.hide_render for o in O}
for family,rootname in [('guide','Guide locomotion'),('child1','Child 1 locomotion'),('child2','Child 2 locomotion'),('child3','Child 3 locomotion'),('girl','Girl red coat locomotion'),('cleaner','Cleaner locomotion')]:
 root=O[rootname];keep=set([root]+list(root.children_recursive))
 if family=='girl':keep.update([O['Wheelchair grounded chassis']]+list(O['Wheelchair grounded chassis'].children_recursive))
 for ob in O:
  if ob.type in {'MESH','CURVE','SURFACE','FONT'}:ob.hide_render=ob not in keep and ob.name!='Continuous museum floor'
 target=root.matrix_world.translation+Vector((0,0,.9));yaw=root.rotation_euler.z
 from math import sin,cos
 front=Vector((sin(yaw),-cos(yaw),0));right=Vector((cos(yaw),sin(yaw),0))
 for label,offset in [('face',front*3.8),('three-quarter',(front+right).normalized()*3.8)]:
  loc=target+offset;loc.z=1.6;aim(loc,target,44);render(384,f'family-{family}-{label}',cam,'isolated geometry-only bounded family')
 # A joined / moving-part crop; actual mesh, all native modifiers retained.
 if family=='guide':detail=O['Guide pennant grip'].matrix_world.translation
 elif family=='cleaner':detail=O['Cleaner wrist left'].matrix_world.translation
 elif family=='girl':detail=O['Girl red coat right arm bank'].matrix_world.translation
 else:detail=O[rootname.replace(' locomotion',' knee left')].matrix_world.translation
 loc=detail+(front+right).normalized()*1.5;loc.z=1.6;aim(loc,detail,55);render(384,f'family-{family}-joint-detail',cam,'isolated geometry-only joint/moving-part crop')
for ob in O:ob.hide_render=baseline_hidden.get(ob.name,ob.hide_render)
# Two-second native-motion proof around the largest audited quarter-frame foot-origin speed.
motion=json.loads((D/'checks/quarter-motion-r4.json').read_text());assert motion['native_sha256']==hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),'Stale motion audit';feet=motion.get('maximum_surface_stair_floor_transition_speed',motion['maximum_stair_floor_transition_speed'])
def clip_proof(worst_row,subdir,is_turn):
 worst=worst_row['frame'];begin=max(1,min(337,int(worst)-24))
 S.frame_set(int(worst),subframe=worst%1);bpy.context.view_layer.update();p=O[worst_row['object']].matrix_world.translation.copy()
 target=p+Vector((0,0,.8));loc=Vector((max(-7.8,p.x-3),p.y-3,p.z+1.6 if is_turn else 1.6));aim(loc,target,35)
 S.render.resolution_x=640;S.render.resolution_y=360;clip=out/subdir;clip.mkdir(exist_ok=True)
 for n,f in enumerate(range(begin,begin+48)):
  S.frame_set(f);S.camera=cam;S.render.filepath=str(clip/f'{n:04d}.png');bpy.ops.render.render(write_still=True)
 return {'native_frames':[begin,begin+47],'selected_worst':worst_row,'camera':cam.name,'camera_location':list(cam.location),'resolution':[640,360],'fps':24,'count':48}
if '--stills-only'not in sys.argv:
 transition_meta=clip_proof(feet[0],'transition',False)
 turnback_meta=clip_proof(motion.get('maximum_surface_turnback_speed',motion['maximum_turnback_speed'])[0],'turnback',True)
 floor_launch_meta=clip_proof(motion['maximum_actual_surface_speed'][0],'floor-launch',False)
 S.camera=O['03 Girl leads the whole flock'];end_dir=out/'ending';end_dir.mkdir(exist_ok=True)
 for n,f in enumerate(range(337,385)):
  S.frame_set(f);S.camera=O['03 Girl leads the whole flock'];S.render.filepath=str(end_dir/f'{n:04d}.png');bpy.ops.render.render(write_still=True)
 ending_meta={'native_frames':[337,384],'camera':S.camera.name,'resolution':[640,360],'fps':24,'count':48,'kind':'Actual movie camera, geometry-only ending proof'}
else:
 transition_meta={'native_frames':[205,252],'selected_worst':feet[0],'rendered_by_this_worker':False,'parent_extracts_from_single_full_movie':True}
 turnback_meta={'native_frames':[144,191],'selected_worst':motion['maximum_surface_turnback_speed'][0],'rendered_by_this_worker':False,'parent_extracts_from_single_full_movie':True}
 floor_launch_meta={'native_frames':[286,333],'selected_worst':motion['maximum_actual_surface_speed'][0],'rendered_by_this_worker':False,'parent_extracts_from_single_full_movie':True}
 ending_meta={'native_frames':[337,384],'rendered_by_this_worker':False,'parent_extracts_from_single_full_movie':True}
(out/'manifest.json').write_text(json.dumps({'scene_sha256':hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),'renders':rows,'removed_marker_bindings_in_diagnostic_copy':bindings,'native_saved':False,'transition':transition_meta,'turnback':turnback_meta,'floor_launch':floor_launch_meta,'ending':ending_meta,'status':'Draft local geometry diagnostics; no independent artistic acceptance. Workbench lacks mirror reflections; movie-camera optical payoff needs Cycles evidence.'},indent=2))
print('R4_DIAGNOSTICS_DONE',flush=True)
