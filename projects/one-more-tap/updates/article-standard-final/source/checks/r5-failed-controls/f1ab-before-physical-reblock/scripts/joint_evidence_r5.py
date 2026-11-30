import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks/joint-extremes-r5';out.mkdir(exist_ok=True)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=4;S.cycles.max_bounces=3;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=75;S.render.image_settings.file_format='PNG';S.render.use_persistent_data=True
clay=bpy.data.materials.new('Actual joint proof clay');clay.use_nodes=True;p=clay.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.55,.55,.55,1);p.inputs['Roughness'].default_value=.7;S.view_layers[0].material_override=clay;S.timeline_markers.clear();rows=[]
preview='preview' in sys.argv
states=[('ADA',108),('ADA',254),('JO',338)] if preview else [('ADA',108),('ADA',254),('JO',154),('JO',280),('JO',320),('JO',338)]
for actor,frame in states:
 S.frame_set(frame);bpy.context.view_layer.update();root=bpy.data.objects[actor+' MASTER'];target=root.matrix_world.translation+Vector((0,0,1.23));R=root.rotation_euler.to_matrix()
 for o in bpy.data.objects:
  if o.type in ['MESH','CURVE','FONT']:o.hide_render=not(o.name.startswith(actor+' ') or actor=='JO' and o.name in ['Silver hammer head','Ash hammer handle','Ash hammer seated tenon','Hammer retention wedge'] or o.name.startswith(('Fixed stage plank','Hatch ladder','Stool ')) or o.name=='Hatch lid')
 for label,offset in ([('side',(-4,0,.08))] if preview else [('front',(0,-4,.08)),('side',(-4,0,.08)),('rear',(0,4,.08))]):
  cam=S.camera;cam.location=target+R@Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=5.0;path=out/f'{actor.lower()}-joint-{frame}-{label}.png';S.render.filepath=str(path);bpy.ops.render.render(write_still=True);rows.append({'actor':actor,'frame':frame,'view':label,'path':str(path.relative_to(D)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
r={'native_sha256':hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'images':rows,'scope':'Actual native extreme-pose front/side/rear clay diagnostics, with support context. No anatomical certificate or Form score.'};(out/('preview-receipt.json' if preview else 'receipt.json')).write_text(json.dumps(r,indent=2));print('R5_JOINT_EXTREMES_OK',len(rows),flush=True)
