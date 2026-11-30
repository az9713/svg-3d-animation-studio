import bpy,sys,math
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];kind,phase=args[:2];N=Path(bpy.data.filepath);D=N.parent if phase=='after' else N.parents[3];Q=D/'checks/joint-orientation'/phase/'renders';Q.mkdir(parents=True,exist_ok=True)
S=bpy.context.scene;O=bpy.data.objects
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=900;S.render.resolution_y=900;S.render.resolution_percentage=100
S.display.shading.light='STUDIO';S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.66,.69,.72);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='VIEWPORT';S.display.shading.background_color=(.04,.04,.04);S.display.shading.show_object_outline=True;S.display.render_aa='16';S.render.image_settings.file_format='PNG';S.view_settings.view_transform='Standard'
cam=bpy.data.objects.new('Joint evidence camera',bpy.data.cameras.new('Joint evidence camera'));S.collection.objects.link(cam);cam.data.type='ORTHO';S.camera=cam
if kind=='fingers':
 human=O['WEATHERMAN master root'];visible={o.name for o in human.children_recursive if o.type in ['MESH','CURVE'] and not any(k in o.name for k in ['placard','Placard','UMBRELLA','Umbrella','Canopy','umbrella'])};shots=[(88,'front'),(88,'side'),(88,'rear'),(130,'front'),(290,'front'),(148.5,'front'),(148.5,'side'),(148.5,'rear'),(27,'front'),(27,'side')]
elif kind=='knight':
 visible={o.name for o in O if o.parent and (o.parent.name.startswith('knight.') or o.parent.name.startswith('sleeve.'))};shots=[(1,'front'),(139,'front'),(181,'front'),(181,'side'),(181,'rear')]
else:
 roots=[O['DAD / reunion'],O['BOY / reunion']];visible={o.name for r in roots for o in r.children_recursive if o.type in ['MESH','CURVE']};shots=[(f,'front') for f in [309,311,316,318,321]]+[(321,'side'),(321,'rear')]
for ob in O:
 if ob.type in ['MESH','CURVE','FONT','SURFACE','META']:ob.hide_render=ob.name not in visible
for frame,view in shots:
 S.frame_set(int(frame),subframe=frame%1);bpy.context.view_layer.update()
 if kind=='fingers':
  mat=human.matrix_world;center=mat@Vector((0,0,.71));offset={'front':(0,-4,0),'side':(4,0,0),'rear':(0,4,0)}[view];cam.location=center+mat.to_3x3()@Vector(offset);cam.data.ortho_scale=1.8
 elif kind=='knight':
  center=Vector((520,-445,850));offset={'front':(0,0,4000),'side':(4000,0,0),'rear':(0,0,-4000)}[view];cam.location=center+Vector(offset);cam.data.ortho_scale=420
 else:
  center=(O['DAD / reunion'].matrix_world@Vector((0,0,1.2))+O['BOY / reunion'].matrix_world@Vector((0,0,1.2)))/2;offset={'front':(0,-12,0),'side':(12,0,0),'rear':(0,12,0)}[view];cam.location=center+Vector(offset);cam.data.ortho_scale=3.3
 cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.clip_end=10000;S.render.filepath=str(Q/f'{kind}-{str(frame).zfill(3)}-{view}-clay.png');bpy.ops.render.render(write_still=True);print('RENDERED',S.render.filepath,flush=True)
