"""Supplemental uncropped matching family evidence only; never saves native."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];OUT=D/'checks/r7-final';S=bpy.context.scene;nativehash=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
S.timeline_markers.clear();S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=960;S.render.resolution_y=720;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.display.shading.light='STUDIO';S.display.shading.color_type='SINGLE';S.display.shading.single_color=(.57,.57,.57);S.display.shading.show_shadows=True;S.display.shading.show_cavity=True;S.display.shading.cavity_type='BOTH';S.display.shading.background_type='WORLD';S.world.color=(.05,.05,.05)
original_visibility={o.name:o.hide_render for o in bpy.data.objects}
cam=bpy.data.objects.new('R7 uncropped family camera',bpy.data.cameras.new('R7 uncropped family camera'));bpy.context.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=4.6;S.camera=cam;S.frame_set(378);rows=[]
for actor,x,y in [('ADA',-1,0),('JO',.485,.8)]:
 for ob in bpy.data.objects:
  if ob.type in ('MESH','CURVE','FONT'):ob.hide_render=bool(ob.get('construction_helper',False)) or not (ob.name.startswith(actor+' ') or actor=='JO' and ob.name.startswith(('Ash hammer','Silver hammer','Hammer retention')))
 target=Vector((x,y,1.23))
 for view,offset in [('front',(0,-6,0)),('side',(-6,0,0)),('rear',(0,6,0))]:
  cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();path=OUT/(actor.lower()+'-family-full-'+view+'.png');S.render.filepath=str(path);bpy.ops.render.render(write_still=True);rows.append({'path':str(path.relative_to(D)),'frame':378,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
for ob in bpy.data.objects:
 if ob.name in original_visibility:ob.hide_render=original_visibility[ob.name]
for f in (24,108,154,223,254,316,344,370,378):
 S.frame_set(f);name='01 Proscenium' if f<37 else '02 The floor answers' if f<133 else '03 Honest underside' if f<181 else '04 Trading rhythm' if f<253 else '05 A first curtain call';S.camera=bpy.data.objects[name];path=OUT/('full-story-original-camera-%03d.png'%f);S.render.filepath=str(path);bpy.ops.render.render(write_still=True);rows.append({'path':str(path.relative_to(D)),'frame':f,'camera':name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(OUT/'family-full-receipt.json').write_text(json.dumps({'native_sha256':nativehash,'scope':'Supplemental uncropped front/true side/rear at identical scale4.6 for both locked actors, plus nine full-scene original-camera story frames (all saved visibility restored); actual Workbench render with textures off','renders':rows},indent=2))
