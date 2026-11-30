from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector
D=Path(bpy.data.filepath).parent;N=Path(bpy.data.filepath);before=hashlib.sha256(N.read_bytes()).hexdigest();S=bpy.data.scenes['Open Wide • editable manuscript stage'];bpy.context.window.scene=S;O=bpy.data.objects;Q=D/'diagnostics';Q.mkdir(exist_ok=True);rows=[]
S.render.engine='BLENDER_WORKBENCH';S.render.threads_mode='FIXED';S.render.threads=2;S.render.image_settings.file_format='PNG'
originalmat={o.name:list(o.data.materials) for o in O if o.type in ['MESH','CURVE','FONT']};origvis={o.name:o.hide_render for o in O};ink=bpy.data.materials.new('UNSAVED diagnostic ink');ink.diffuse_color=(.035,.035,.04,1);clay=bpy.data.materials.new('UNSAVED diagnostic card');clay.diffuse_color=(.66,.69,.72,1)
cam=bpy.data.objects.new('UNSAVED diagnostic camera',bpy.data.cameras.new('UNSAVED diagnostic camera'));S.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.clip_end=10000
for f in [133,151,169,212,220,278]:
 S.frame_set(f);S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100;S.camera=O['Orthographic folio camera'];S.render.filepath=str(Q/f'story-{f}.png');bpy.ops.render.render(write_still=True);rows.append({'kind':'story','frame':f,'path':str(Path(S.render.filepath).relative_to(D))})
# Actual vector surfaces and outline curves, isolated without page masks. No mesh relocation.
shots=[('knight',181,(520,-447,850),440,['knight.','sleeve.'],True),('knight-final',365,(495,-441,850),400,['knight.','sleeve.'],False),('red',181,(884,-425,300),540,['red.'],True),('blue',365,(884,-425,600),540,['blue.','shield'],True),('grips-and-brace',181,(625,-427,850),265,['knight.arm.','knight.hand.','knight.boot.near','lance','red.head','red.jaw'],False),('gate-and-ground',64,(196,-415,10),390,['page','ground.flowers'],False),('sword-and-scabbard',64,(413,-483,880),260,['sword','scabbard'],False),('breath',278,(599,-294,1300),240,['smoke'],False)]
for label,f,c,scale,prefixes,second in shots:
 for ob in O:
  if ob.type in ['MESH','CURVE','FONT']:
   parent=ob.parent.name if ob.parent else ob.name;ob.hide_render=not any(parent.startswith(p) for p in prefixes);ob.data.materials.clear();ob.data.materials.append(ink if ob.type in ['CURVE','FONT'] else clay)
 S.frame_set(f);S.camera=cam;S.render.resolution_x=900;S.render.resolution_y=900;S.render.resolution_percentage=100;S.display.shading.light='STUDIO';S.display.shading.color_type='MATERIAL';S.display.shading.show_shadows=False;S.display.shading.show_cavity=False;S.display.shading.background_type='VIEWPORT';S.display.shading.background_color=(.11,.11,.12)
 center=Vector(c)
 for angle in ([0,2] if second else [0]):
  cam.location=center+Vector((4000*math.sin(math.radians(angle)),0,4000*math.cos(math.radians(angle))));cam.rotation_euler=(0,math.radians(angle),0);cam.data.ortho_scale=scale;S.render.filepath=str(Q/f'{label}-{f}-angle{angle}-neutral.png');bpy.ops.render.render(write_still=True);rows.append({'kind':'family neutral','family':label,'frame':f,'angle_deg':angle,'path':str(Path(S.render.filepath).relative_to(D))})
for r in rows:r['sha256']=hashlib.sha256((D/r['path']).read_bytes()).hexdigest()
report={'native_sha256':before,'native_unchanged':hashlib.sha256(N.read_bytes()).hexdigest()==before,'renders':rows,'scope':'Geometry-only neutral card/ink diagnostics and actual manuscript story renders. Second angle is a2degree view of the actual layered planar stage, not a volumetric skeleton certificate. All changes unsaved. No artistic selfscores.','part_families':sorted(set((o.parent.name if o.parent else o.name) for o in O if o.type in ['MESH','CURVE','FONT'] and not o.name.startswith('UNSAVED')))}
(D/'CURRENT_REVIEW.json').write_text(json.dumps(report,indent=2));print('FINAL_DIAGNOSTICS',len(rows),report['native_unchanged'])
