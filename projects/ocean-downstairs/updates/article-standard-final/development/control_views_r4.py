import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;out=D/'checks/control-r3-before-r4/contact-views';out.mkdir(exist_ok=True);S=bpy.context.scene;O=bpy.data.objects
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=640;S.render.resolution_y=480;S.render.resolution_percentage=100
S.display.shading.light='STUDIO';S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.65,.65,.65);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True
for m in S.timeline_markers:m.camera=None
keep=set([O[n+' locomotion'] for n in ['Child 3','Girl red coat']]+[O['Wheelchair grounded chassis']])
for o in list(keep):keep.update(o.children_recursive)
for o in O:
 if o.type in {'MESH','CURVE','SURFACE','FONT'} and o not in keep:o.hide_render=True
c=bpy.data.cameras.new('r3 control diagnostic');cam=bpy.data.objects.new(c.name,c);bpy.context.collection.objects.link(cam);S.camera=cam;c.lens=70
S.frame_set(272);bpy.context.view_layer.update();target=O['Girl red coat hand.001'].matrix_world.translation
rows=[]
for label,offset in [('front',(0,-2,.2)),('side',(2,0,.2)),('rear',(0,2,.2))]:
 cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True);rows.append({'frame':272,'path':S.render.filepath,'camera_location':list(cam.location),'target':list(target),'actual_camera':S.camera.name})
(out/'manifest.json').write_text(json.dumps({'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'known_failure':'Child3 sleeve / Girl hand and fingers surface crossing at272-273; geometry-only control, not final','marker_camera_bindings_cleared':True,'isolated':['Child 3','Girl red coat','wheelchair'],'views':rows},indent=2))
