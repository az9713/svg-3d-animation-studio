"""Read-only bounded Workbench diagnostics from the actual frozen Eeb edition.
No old R4/R5 script is executed. Nothing is saved to the native or old QA.
"""
from pathlib import Path
import bpy,json,hashlib,csv,datetime
from mathutils import Vector
Q=Path(__file__).resolve().parent;N=Path(bpy.data.filepath);EXPECTED='eebc674ca9de3b6ec3ddb744fb8e4a216f69490d823faf9214039517d3926b9e'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(N)==EXPECTED
S=bpy.context.scene;O=bpy.data.objects;original_camera=S.camera;original_hidden={o.name:o.hide_render for o in O};geometry_types={'MESH','CURVE','FONT','SURFACE','META'};geometry={o.name for o in O if o.type in geometry_types}
hand=O.get('CHILD hand contact rig');root=O.get('GLOBE assembly anchored station + man');stage=O.get('MINIATURE fixed stage');assert hand and root and stage
hand_names={o.name for o in hand.children_recursive if o.type in geometry_types};assembly={o.name for o in root.children_recursive if o.type in geometry_types};glass={o.name for o in O if o.type=='MESH' and o.name.startswith('GLASS')};assert len(glass)==1
container=glass|{o.name for o in O if o.name.startswith(('Walnut plinth','Felt underside contact pad','Turned brass plinth inlay','Glass gasket seated on base','Walnut fluting'))}
interior=assembly-glass-hand_names
S.frame_set(154);bpy.context.view_layer.update();hand_pose={o.name:dict((k.name,k.value) for k in o.data.shape_keys.key_blocks) for o in hand.children_recursive if o.type=='MESH' and o.data.shape_keys}
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.use_sequencer=False;S.display.render_aa='16';S.display.shading.light='STUDIO';S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.61,.64,.67);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.show_specular_highlight=False;S.display.shading.show_object_outline=False;S.display.shading.background_type='VIEWPORT';S.display.shading.background_color=(.085,.09,.10);S.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('UNSAVED whole-film geometry diagnostic camera',bpy.data.cameras.new('UNSAVED whole-film geometry diagnostic camera'));S.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.clip_start=.01;cam.data.clip_end=1000
shots=[
 ('giant-hand-palm',hand_names,hand,(4.5,-10,4.2),(4.5,.15,3.4),9.5,'Palm-facing; long offscreen sleeve intentionally exceeds crop. Thumb/web and distal overlaps limit visibility.'),
 ('giant-hand-true-side',hand_names,hand,(14,.2,3.4),(4.5,.2,3.4),9.5,'True longitudinal side; digits overlap in projection. This view does not independently certify each digit or thumb opposition.'),
 ('giant-hand-dorsal',hand_names,hand,(4.4,10,4.6),(4.5,.2,3.4),9.5,'Dorsal/nail-facing; palm pads and several web surfaces occluded.'),
 ('globe-container-front-opaque',container,root,(0,-10,.7),(0,0,-.4),6.4,'Opaque neutral shell deliberately blocks the interior; outer shell, gasket and turned plinth geometry only.'),
 ('globe-house-front-shell-hidden',interior,root,(0,-10,.2),(0,0,-.8),5.9,'Glass and the separately documented giant hand/sleeve are excluded from this assembly selector. Forecaster/props/scenery remain actual and can occlude the chalet.'),
 ('globe-house-true-side-shell-hidden',interior,root,(10,0,.2),(0,0,-.8),5.9,'Side of actual assembly; house far wall, instruments and porch can overlap. External snowflake objects are excluded from this root selector.'),
 ('globe-house-rear-shell-hidden',interior,root,(0,10,.2),(0,0,-.8),5.9,'Rear of assembly; roof/mountains hide some house/porch parts. No moved or exploded parts.'),
 ('original-camera-context-shell-hidden',geometry-glass,None,None,None,None,'Original film camera, actual geometry; glass hidden to reveal internal contents. This is a diagnostic visibility exception, not an optical render.'),
 ('original-camera-context-shell-opaque',geometry,None,None,None,None,'Original film camera, actual opaque Workbench shell. Internal house/man are occluded; context shows hand/container/stage relationship without shader textures.')]
rows=[]
for label,names,frame,pos,target,scale,limits in shots:
 for o in O:
  if o.type in geometry_types:o.hide_render=(o.name not in names) or original_hidden.get(o.name,False)
 if frame is not None:
  S.camera=cam;S.render.resolution_x=900;S.render.resolution_y=900;cam.location=frame.matrix_world@Vector(pos);tar=frame.matrix_world@Vector(target);cam.rotation_euler=(tar-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
 else:S.camera=original_camera;S.render.resolution_x=1280;S.render.resolution_y=720
 p=Q/(label+'.png');S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 visible=sorted(n for n in names if n in O and not O[n].hide_render);rows.append({'path':p.name,'sha256':sha(p),'frame':154,'resolution':[S.render.resolution_x,S.render.resolution_y],'engine':'BLENDER_WORKBENCH','textures_disabled':True,'selector_names':sorted(names),'render_enabled_names':visible,'camera':S.camera.name,'camera_world_matrix':[list(r) for r in S.camera.matrix_world],'ortho_scale':S.camera.data.ortho_scale,'occlusion_limits':limits});print('CURRENT_EEB_GEOMETRY_RENDER',p.name,len(visible),flush=True)
# Named inventory is coverage, not an artistic or physical acceptance claim.
inventory=[]
for name in sorted(geometry):
 o=O[name];inventory.append({'name':name,'type':o.type,'parent':o.parent.name if o.parent else None,'native_hide_render':original_hidden[name],'in_hand':name in hand_names,'in_globe_assembly':name in assembly,'is_glass':name in glass,'current_image_paths':[r['path'] for r in rows if name in r['render_enabled_names']],'native_mesh_vertices':len(o.data.vertices) if o.type=='MESH' else None})
with (Q/'named-object-coverage.csv').open('w',newline='',encoding='utf-8') as f:
 writer=csv.DictWriter(f,fieldnames=list(inventory[0]));writer.writeheader();writer.writerows(inventory)
manifest={'native_relative_to_film':'checks/joint-orientation/rebuild-control/source-rebuild-final-v9-attempt-01/scene.blend','native_sha256_before':EXPECTED,'native_sha256_after':sha(N),'native_unchanged':sha(N)==EXPECTED,'helper':'render_current_geometry.py','helper_sha256':sha(Path(__file__)),'cost_usd':0,'frame':154,'render_threads':2,'renderer':'Workbench studio single-neutral geometry; no material nodes/textures/Cycles','image_count':len(rows),'images':rows,'named_object_inventory':inventory,'hand_master':hand.name,'hand_skin_objects':[n for n in sorted(hand_names) if 'continuous palm' in n],'actual_hand_shape_key_values':hand_pose,'globe_master':root.name,'miniature_stage':stage.name,'glass_objects':sorted(glass),'hand_selected_object_count':len(hand_names),'assembly_selected_object_count':len(assembly),'house_interior_selector_count':len(interior),'all_geometry_object_count':len(geometry),'scope':'Read-only current Eeb whole-film geometry evidence. No old R5 blockout native or clay was substituted. No source/key/mesh/material-node edits or new physics tests. Existing current Forecaster views remain separate.','limits':['Only listed frame154/views; no new motion/physics/anatomy gate.','Named inventory means selected/render-enabled, not unique visibility; self-occlusion, opaque shell, rear walls, the crop and tiny parts remain unverified.','Current giant master is the actual saved continuous skin/shape-key system. R5 skeletal candidate evidence is not borrowed. Thumb CMC/opposition, per-digit biological axes and force mechanics remain unverified.','Workbench opaque glass cannot reveal its thickness/optical transmission or internal contents; separate shell-hidden views show contents and are labeled.','Offscreen sleeve extends beyond close-up crops. Child body beyond sleeve is not modeled.','No selfscores or artistic acceptance. Parent owns fresh whole-film judgment.'],'process_complete':True,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(Q/'CURRENT_GEOMETRY_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');assert manifest['native_unchanged'];print('CURRENT_EEB_GEOMETRY_COMPLETE',len(rows),manifest['native_sha256_after'],flush=True)
