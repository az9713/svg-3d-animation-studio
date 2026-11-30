"""True actor front/side/rear wrist/prop context, exact saved geometry only."""
import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else [];out=Path(args[args.index('--out')+1]).resolve() if '--out'in args else D/'checks/grasp-views-r4';out.mkdir(parents=True,exist_ok=True)
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
for m in S.timeline_markers:m.camera=None
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=800;S.render.resolution_y=600;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.display.shading.light='STUDIO';S.display.shading.color_type='MATERIAL';S.display.shading.show_shadows=True;S.display.shading.show_cavity=True
cd=bpy.data.cameras.new('True grasp context');cam=bpy.data.objects.new(cd.name,cd);bpy.context.collection.objects.link(cam);S.camera=cam;cd.lens=50;rows=[]
for actor,f in [('Guide',1),('Guide',384),('Cleaner',1)]:
 S.frame_set(f);bpy.context.view_layer.update();root=O[actor+' locomotion'];keep=set([root]+list(root.children_recursive))
 if actor=='Cleaner':keep.update(o for o in O if o.name.startswith(('Mirror ','True specular','Positive mirror','Bronze mirror','Trunnion bearing')))
 for ob in O:
  if ob.type in {'MESH','CURVE','FONT'}:ob.hide_render=ob not in keep
 wrist=O[actor+' wrist '+('left' if actor=='Cleaner' else 'right')];target=wrist.matrix_world.translation;front=(root.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();side=(root.matrix_world.to_3x3()@Vector((1,0,0))).normalized()
 for label,direction in [('front',front),('side',side),('rear',-front)]:
  cam.location=target+direction*(2.1*root.scale.x)+Vector((0,0,.25));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam;file=out/(actor+f'-{f}-{label}.png');S.render.filepath=str(file);bpy.ops.render.render(write_still=True);assert S.camera==cam;rows.append({'actor':actor,'frame':f,'view':label,'png':str(file),'camera_world':[list(r) for r in cam.matrix_world]})
(out/'manifest.json').write_text(json.dumps({'native_sha256':sha,'renders':rows,'scope':'Exact native visible hand, limb, torso and prop geometry. Marker cameras cleared. No modified geometry, live Boolean, contact hiding or compositing.'},indent=2));print('GRASP_VIEWS_DONE',len(rows),flush=True)
