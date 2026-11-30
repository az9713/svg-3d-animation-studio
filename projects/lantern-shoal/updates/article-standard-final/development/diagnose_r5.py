"""Cheap CPU context and native geometry evidence; never an animation render."""
import bpy,os,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;D=R/'checks'/'r5';D.mkdir(exist_ok=True)
S=bpy.context.scene;S.render.threads_mode='FIXED';S.render.threads=3
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.use_denoising=False
S.frame_set(345)
def render(name):
 S.render.filepath=str(D/(name+'.png'));bpy.ops.render.render(write_still=True)
if os.environ.get('R5_DIAG','context')=='context':
 for f in [1,110,198,290,309,326,345,378]:S.frame_set(f);render(f'context-{f:04}')
else:
 # Workbench deliberately removes all pigment images; explicit native vector
 # relief faces, edge contours, native joints and support curves remain.
 S.render.engine='BLENDER_WORKBENCH';S.display.shading.light='STUDIO';S.display.shading.studiolight_rotate_z=.5
 S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.63,.66,.64)
 S.display.shading.show_shadows=True;S.display.shading.show_cavity=True
 S.display.shading.cavity_type='BOTH';S.display.shading.curvature_ridge_factor=1.8;S.display.shading.curvature_valley_factor=1.4
 S.display.shading.background_type='WORLD';S.world.color=(.12,.16,.17)
 S.camera.animation_data_clear();S.camera.data.animation_data_clear();S.camera.data.ortho_scale=4
 original={o.name:o.hide_render for o in bpy.data.objects}
 def descendant(o,prefix):
  while o:
   if o.name.startswith(prefix):return True
   o=o.parent
  return False
 families=[('dad','DAD / reunion',(118.3,-.60),5.4),('boy','BOY / reunion',(118.7,-1.05),3.4),('ferry','FERRY / moored',(124,.12),6.2),('harbor','shaped painted shoreline.004',(114.7,-.50),10)]
 rows=[]
 for family,prefix,(x,z),scale in families:
  chosen=[o for o in bpy.data.objects if descendant(o,prefix)]
  if family=='boy':chosen += [o for o in bpy.data.objects if descendant(o,'drawing held in hug')]
  for o in bpy.data.objects:
   if o.type not in ['CAMERA','LIGHT']:o.hide_render=o not in chosen
  S.camera.location=(x,-40,z);S.camera.rotation_euler=(math.pi/2,0,0);S.camera.data.ortho_scale=scale
  S.render.engine='CYCLES';render(f'{family}-color-front');S.render.engine='BLENDER_WORKBENCH'
  render(f'{family}-neutral-front')
  # Oblique evidence documents the intentionally shallow cut-paper stock/layers.
  S.camera.location=(x+3,-8,z+.3);direction=Vector((x,0,z))-S.camera.location;S.camera.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
  render(f'{family}-neutral-second-angle')
  S.camera.location=(x,-40,z);S.camera.rotation_euler=(math.pi/2,0,0)
  for o in chosen:
   if o.type=='MESH':o.hide_render=o.get('svg_kind')!='ink-contour'
  S.display.shading.single_color=(.08,.12,.14);render(f'{family}-ink-contours');S.display.shading.single_color=(.63,.66,.64)
  rows.append({'family':family,'object_count':len(chosen),'meshes':sum(o.type=='MESH' for o in chosen),'prefix':prefix})
 # Reunion chain overlap and actual gangplank stringer/post/support crop.
 for name,prefixes,center,scale in [('embrace-overlap',['DAD / reunion','BOY / reunion'],(118.4,-.6),2.6),('ramp-support',['gangplank','reunion pier','FERRY / moored'],(122.1,-.95),4.5),('harbor-construction-detail',['shaped painted shoreline.004'],(112.5,-.95),4.5),('ferry-boarding-detail',['FERRY / moored','gangplank'],(123.5,-.55),2.5),('quay-construction-detail',['reunion pier'],(119.2,-2.7),5.0),('quay-assembly',['reunion pier'],(119.5,-3.05),7.5),('actual-upper-deck-contact',['FERRY / moored'],(124,.45),3.8)]:
  for o in bpy.data.objects:
   if o.type not in ['CAMERA','LIGHT']:o.hide_render=not any(descendant(o,p) for p in prefixes)
  S.camera.location=(center[0],-40,center[1]);S.camera.rotation_euler=(math.pi/2,0,0);S.camera.data.ortho_scale=scale;render(name+'-neutral')
 (D/'geometry-inventory.json').write_text(json.dumps(rows,indent=2))
print('R5_DIAGNOSTICS_COMPLETE',flush=True)
