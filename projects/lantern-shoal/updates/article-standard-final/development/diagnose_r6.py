"""Cheap actual Workbench views of the frozen native; no native edits or scores."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;D=R/'checks/r6';D.mkdir(parents=True,exist_ok=True);S=bpy.context.scene
S.render.threads_mode='FIXED';S.render.threads=2;S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.display.shading.light='STUDIO';S.display.shading.studiolight_rotate_z=.5
S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.63,.66,.64);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='WORLD';S.world.color=(.12,.16,.17)
rows=[]
def render(name,family,view,frame):
 S.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
 rows.append(dict(family=family,view=view,frame=frame,path='checks/r6/'+name+'.png'))
for f in [1,110,198,290,309,326,345,378]:S.frame_set(f);render(f'context-{f:04}','story','original-camera-clay',f)
S.frame_set(345);S.camera.animation_data_clear();S.camera.data.animation_data_clear()
def descendant(o,prefix):
 while o:
  if o.name.startswith(prefix):return True
  o=o.parent
 return False
def isolate(prefixes):
 chosen=[o for o in bpy.data.objects if any(descendant(o,p) for p in prefixes)]
 for o in bpy.data.objects:
  if o.type not in ['CAMERA','LIGHT']:o.hide_render=o not in chosen
 return chosen
for family,prefix,(x,z),scale in [('dad','DAD / reunion',(118.3,-.60),5.4),('boy','BOY / reunion',(118.7,-1.05),3.4),('ferry','FERRY / moored',(124,.12),6.2),('harbor','shaped painted shoreline.004',(114.7,-.50),10)]:
 prefixes=[prefix]+(['drawing held in hug'] if family=='boy' else []);chosen=isolate(prefixes)
 S.camera.location=(x,-40,z);S.camera.rotation_euler=(math.pi/2,0,0);S.camera.data.ortho_scale=scale
 render(family+'-neutral-front',family,'front',345)
 S.camera.location=(x+3,-8,z+.3);S.camera.rotation_euler=(Vector((x,0,z))-S.camera.location).to_track_quat('-Z','Y').to_euler()
 render(family+'-neutral-second-angle',family,'oblique',345)
for name,prefixes,center,scale in [('embrace-overlap',['DAD / reunion','BOY / reunion'],(118.4,-.6),2.6),('ramp-support',['gangplank','reunion pier','FERRY / moored'],(122.1,-.95),4.5),('harbor-construction-detail',['shaped painted shoreline.004'],(112.5,-.95),4.5),('ferry-boarding-detail',['FERRY / moored','gangplank'],(123.5,-.55),2.5),('quay-construction-detail',['reunion pier'],(119.2,-2.7),5.0),('quay-assembly',['reunion pier'],(119.5,-3.05),7.5),('actual-upper-deck-contact',['FERRY / moored'],(124,.45),3.8)]:
 isolate(prefixes);S.camera.location=(center[0],-40,center[1]);S.camera.rotation_euler=(math.pi/2,0,0);S.camera.data.ortho_scale=scale;render(name+'-neutral','detail',name,345)
(D/'diagnostic-manifest.json').write_text(json.dumps(dict(native_sha256=hashlib.sha256((R/'lantern-shoal.blend').read_bytes()).hexdigest(),mode='Actual native Workbench; textures disabled; no self-issued artistic verdict.',renders=rows),indent=2))
print('R6_WORKBENCH_COMPLETE',len(rows))
