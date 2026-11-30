"""Genuine actor-front/side/rear actual extreme poses with projected mesh-derived skeleton data."""
import bpy,json,hashlib,sys,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
report_path=Path(args[args.index('--report')+1]) if '--report'in args else D/'checks/anatomy-r4.json'
out=Path(args[args.index('--out')+1]) if '--out'in args else D/'checks/anatomy-views-r4';out=out.resolve();out.mkdir(parents=True,exist_ok=True)
r=json.loads(report_path.read_text());sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();assert r['native_sha256']==sha
joint_path=report_path.parent/('joint-contacts.json' if '--control'in args else 'joint-contacts-r4.json');jr=json.loads(joint_path.read_text()) if joint_path.exists() else None
if jr and jr['native_sha256']!=sha:jr=None
control='--control'in args;names=['Guide','Child 2'] if control else r['actors'];jobs=[]
for n in names:
 metrics=['knee_axis_error_deg','knee_flexion_deg','shoulder_proxy_extreme_deg'] if control else ['hip_toe_twist_deg','knee_flexion_deg','shoulder_proxy_extreme_deg','elbow_flexion_deg','ankle_proxy_extreme_deg']
 frames=sorted(set(e['frame'] for e in r['extremes'] if e['actor']==n and e['metric']in metrics))
 if not control:
  wrists=[s for s in r['samples']if s['actor']==n and s['kind']=='elbow']
  if wrists:frames.append(max(wrists,key=lambda s:s['wrist_forearm_finger_axis_angle_deg'])['frame'])
 if jr:
  for key in ['contralateral_contacts','leg_terrain_contacts']:
   events=[e for e in jr[key] if e['actor']==n]
   if events:frames.append(max(events,key=lambda e:e['triangle_pairs'])['frame'])
 for f in sorted(set(frames)):jobs.append((n,f))
cutaway='--seated-chain'in args
if cutaway:jobs=[('Girl red coat',1)]
terrain_mode='--terrain-only'in args
if terrain_mode:
 jobs=[]
 for n in names:
  events=[e for e in jr['leg_terrain_contacts'] if e['actor']==n] if jr else []
  if events:jobs.append((n,max(events,key=lambda e:e['triangle_pairs'])['frame']))
if '--witness-only'in args:jobs=[('Child 3',251.0)];terrain_mode=True
arm_mode='--arm-contact-only'in args;arm_events=[]
if arm_mode:
 ar=json.loads((D/'checks/arm-self-r4.json').read_text());assert ar['native_sha256']==sha;arm_events=ar['nonadjacent_contact_failures'];jobs=[]
 for n in names:
  es=[e for e in arm_events if e['actor']==n]
  if es:jobs.append((n,max(es,key=lambda e:e['triangle_pairs'])['frame']))
for m in S.timeline_markers:m.camera=None
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=800;S.render.resolution_y=600;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.display.shading.light='STUDIO';S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.65,.65,.65);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True
cd=bpy.data.cameras.new('Genuine anatomy diagnostic');cam=bpy.data.objects.new(cd.name,cd);bpy.context.collection.objects.link(cam);S.camera=cam;cd.lens=45
if terrain_mode or arm_mode:S.display.shading.color_type='OBJECT'
manifest=[]
def pix(p):
 q=world_to_camera_view(S,cam,Vector(p));return [q.x*800,(1-q.y)*600,q.z]
for n,f in jobs:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();root=O[n+' locomotion'];keep=set([root]+list(root.children_recursive))
 if terrain_mode:keep.update(o for o in O if o.type=='MESH' and (o.name.startswith('Stair ') or o.name=='Continuous museum floor'))
 if n=='Girl red coat':keep.update([O['Wheelchair grounded chassis']]+list(O['Wheelchair grounded chassis'].children_recursive))
 for ob in O:
  if ob.type in {'MESH','CURVE','SURFACE','FONT'}:
   ob.hide_render=ob not in keep
   if cutaway and (ob.name=='Red wool skirt on lap' or ob.name.startswith(('Wheelchair sculpted seat','Wheelchair padded seat','Wheelchair leather seat'))):ob.hide_render=True
   if terrain_mode:ob.color=(.65,.65,.65,1) if not ob.name.startswith('Stair ') else (.65,.55,.35,1)
 if arm_mode:
  for ob in keep:
   if ob.type in {'MESH','CURVE'}:ob.color=(.65,.65,.65,1)
  for event in arm_events:
   if event['actor']==n and event['frame']==f:
    for part in event['parts']:O[part].color=(.95,.08,.06,1)
 if terrain_mode:
  for event in jr['leg_terrain_contacts']:
   if event['actor']==n and event['frame']==f:O[event['parts'][0]].color=(.95,.06,.05,1)
 target=root.matrix_world.translation+Vector((0,0,.9*root.scale.x));front=(root.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();right=(root.matrix_world.to_3x3()@Vector((1,0,0))).normalized()
 samples=[s for s in r['samples'] if s['actor']==n and s['frame']==f]
 for label,direction in [('front',front),('side',-right if terrain_mode else right),('rear',-front)]:
  cam.location=target+direction*(3.8*root.scale.x);cam.location.z=root.matrix_world.translation.z+1.6;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
  file=out/(n.replace(' ','-')+f'-{f:.5f}-{label}.png');S.render.filepath=str(file);bpy.ops.render.render(write_still=True);assert S.camera==cam
  joints=[]
  for sample in samples:
   if sample['kind']=='knee':
    points=sample['hip_knee_ankle_world_m'];shoe=O[('Girl polished shoe'+(''if sample['side']=='left'else'.001'))if n=='Girl red coat'else n+' shoe '+sample['side']];toe=(shoe.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();axis=(root.matrix_world.to_3x3()@Vector(sample['hinge_axis_actor_local'])).normalized();expected=(root.matrix_world.to_3x3()@Vector(sample['expected_axis_actor_local'])).normalized();k=Vector(points[1]);a=Vector(points[2])
    joints.append({'kind':'knee','side':sample['side'],'anatomical_side':sample.get('anatomical_side','right' if sample['side']=='left' else 'left'),'pixels':[pix(p) for p in points],'toe_arrow':[pix(a),pix(a+toe*.24)],'hinge_arrow':[pix(k),pix(k+axis*.18)],'expected_hinge_arrow':[pix(k),pix(k+expected*.18)],'signed_flexion_deg':sample['signed_flexion_deg'],'axis_error_deg':sample['hinge_axis_error_to_toe_femur_plane_deg']})
   else:
    arm=O[n+' '+sample['side']+' arm bank'];ew=Vector(sample['shoulder_elbow_wrist_palm_world_m'][1]);axis=(arm.matrix_world.to_3x3()@Vector(sample['hinge_axis_humerus_parent_local'])).normalized();expected=(arm.matrix_world.to_3x3()@O[n+' elbow '+sample['side']].location.cross(O[n+' wrist '+sample['side']].location)).normalized()
    joints.append({'kind':'elbow','side':sample['side'],'anatomical_side':sample['anatomical_side'],'pixels':[pix(p)for p in sample['shoulder_elbow_wrist_palm_world_m']],'flexion_deg':sample['flexion_deg'],'signed_flexion_deg':sample['signed_flexion_deg'],'hinge_error_deg':sample['hinge_error_to_rest_humerus_plane_deg'],'wrist_axis_angle_proxy_deg':sample['wrist_forearm_finger_axis_angle_deg'],'forearm_roll_deg':sample['forearm_roll_measured_separately_deg'],'hinge_arrow':[pix(ew),pix(ew+axis*.18)],'expected_hinge_arrow':[pix(ew),pix(ew+expected*.18)]})
  manifest.append({'actor':n,'frame':f,'view':label,'raw_png':str(file),'camera_location':list(cam.location),'camera_matrix_world':[list(row) for row in cam.matrix_world],'projected_joints':joints,'cutaway_hidden_occluders':[o.name for o in keep if o.type in {'MESH','CURVE'}and o.hide_render]if cutaway else[]})
(out/'manifest.json').write_text(json.dumps({'native_sha256':sha,'audit':str(report_path),'scope':'Actual native mesh geometry, isolated human; girl retains wheelchair. Terrain mode retains actual stairs and marks colliding calf red; no geometry edits. Genuine actor-local front/side/rear cameras after marker camera bindings cleared. Projected overlay data derive from actual visible mesh cap centers. Occluded centers are still marked in overlays; no fabricated seated thigh/knee overlay.','renders':manifest},indent=2));print('ANATOMY_VIEWS_DONE',len(manifest),flush=True)
