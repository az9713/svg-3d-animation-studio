import bpy,sys,json
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks'/'actors-r3-final';out.mkdir(exist_ok=True)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.use_denoising=True
S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=75;S.render.image_settings.file_format='PNG'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
frames=[int(x) for x in args] if args else [154,280,289,299,317,342]
for f in frames:
 S.frame_set(f);S.render.filepath=str(out/f'film-{f:03}.png');bpy.ops.render.render(write_still=True)
if not args:
 clay=bpy.data.materials.new('Geometry evidence neutral clay');clay.diffuse_color=(.55,.55,.55,1);clay.use_nodes=True;clay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.55,.55,.55,1);clay.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.7;S.view_layers[0].material_override=clay
 S.frame_set(307);S.timeline_markers.clear();S.render.resolution_percentage=75
 for actor,x in [('ADA',-1),('JO',.45)]:
  for o in bpy.data.objects:
   if o.type in ['MESH','CURVE','FONT']:o.hide_render=not (o.name.startswith(actor) or (actor=='JO' and o.name in ['Ash hammer handle','Silver hammer head']))
  for label,loc,target,scale in [('face',(x,-5,1.6),(x,0,1.2),4.65),('three-quarter',(x+3,-4,1.65),(x,0,1.2),4.65),('join-detail',(x+.9,-3,1.75),(x,-.07,1.53),1.25)]:
   c=S.camera;c.location=loc;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale;S.render.filepath=str(out/f'{actor.lower()}-clay-{label}.png');bpy.ops.render.render(write_still=True)
print('ACTOR_EVIDENCE_OK',flush=True)
