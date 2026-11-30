"""Two evidence-framing additions; never change or save the frozen candidate."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;D=R/'checks/r6';S=bpy.context.scene;S.frame_set(345)
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=1280;S.render.resolution_y=720;S.render.image_settings.file_format='PNG'
S.display.shading.light='STUDIO';S.display.shading.studiolight_rotate_z=.5;S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.63,.66,.64);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='WORLD';S.world.color=(.12,.16,.17)
S.camera.animation_data_clear();S.camera.data.animation_data_clear()
def descendant(o,prefix):
 while o:
  if o.name.startswith(prefix):return True
  o=o.parent
 return False
m=json.loads((D/'diagnostic-manifest.json').read_text())
for name,prefixes,target,pos,scale in [('stair-bearing-full-neutral',['shaped painted shoreline.004'],(113,-1.4),(113,-40,-1.4),4.8),('far-rail-bearing-oblique-neutral',['FERRY / moored','gangplank'],(123.3,-.1),(124.3,-8,.2),3.0)]:
 for o in bpy.data.objects:
  if o.type not in ['CAMERA','LIGHT']:o.hide_render=not any(descendant(o,p) for p in prefixes)
 center=Vector((target[0],0,target[1]));S.camera.location=pos;S.camera.rotation_euler=(center-S.camera.location).to_track_quat('-Z','Y').to_euler();S.camera.data.ortho_scale=scale
 S.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
 m['renders'].append(dict(family='detail',view=name,frame=345,path='checks/r6/'+name+'.png'))
(D/'diagnostic-manifest.json').write_text(json.dumps(m,indent=2))
