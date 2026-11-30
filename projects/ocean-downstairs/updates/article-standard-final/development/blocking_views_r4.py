import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;O=bpy.data.objects;S=bpy.context.scene;out=D/'checks/control-028b-native-ik/blocking-views';out.mkdir(exist_ok=True)
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=800;S.render.resolution_y=600;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.display.shading.color_type='MATERIAL';S.display.shading.light='STUDIO';S.display.shading.show_cavity=True
for m in S.timeline_markers:m.camera=None
cd=bpy.data.cameras.new('True failed-blocking diagnostic');cam=bpy.data.objects.new(cd.name,cd);bpy.context.collection.objects.link(cam);cd.lens=52;S.camera=cam
rows=[]
for n,f in [('Child 3',384),('Guide',345)]:
 root=O[n+' locomotion'];keep=set(root.children_recursive);keep.add(root)
 for o in O:
  if o.type in {'MESH','CURVE','FONT','SURFACE'}:o.hide_render=not(o in keep or 'Mirror'in o.name or'mirror'in o.name or'Stair'in o.name or'stair'in o.name or o.name=='Continuous museum floor')
 S.frame_set(f);bpy.context.view_layer.update();target=root.matrix_world.translation+Vector((0,0,1.1));yaw=root.rotation_euler.z;front=Vector((math.sin(yaw),-math.cos(yaw),0));right=Vector((math.cos(yaw),math.sin(yaw),0))
 for side,offset in [('front',front*3.4),('side',right*3.4),('rear',front*-3.4)]:
  cam.location=target+offset;cam.location.z=1.8;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam;S.render.filepath=str(out/(n.replace(' ','')+'-'+side+'.png'));bpy.ops.render.render(write_still=True);assert S.camera==cam;rows.append({'actor':n,'frame':f,'view':side,'camera_location':list(cam.location),'file':S.render.filepath})
(out/'manifest.json').write_text(json.dumps({'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'native_saved':False,'status':'Rejected028b actual front/side/rear blocking with static colliders retained. No pose overrides. Workbench has no optical reflection. Some architecture can occlude the body; raw views retained.','renders':rows},indent=2))
