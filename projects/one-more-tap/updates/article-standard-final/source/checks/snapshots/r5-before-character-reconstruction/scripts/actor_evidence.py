import bpy,sys,json
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks'/'actors-r4-final';out.mkdir(exist_ok=True)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.use_denoising=True;S.cycles.max_bounces=4
S.render.use_persistent_data=True;S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=75;S.render.image_settings.file_format='PNG'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
frames=[] if args==['clay-jo'] else [int(x) for x in args] if args else [154,254,280,299,318,326,338,356]
for f in frames:
 S.frame_set(f);S.render.filepath=str(out/f'film-{f:03}.png');bpy.ops.render.render(write_still=True)
if not args or args==['clay-jo']:
 clay=bpy.data.materials.new('Geometry evidence neutral clay');clay.diffuse_color=(.55,.55,.55,1);clay.use_nodes=True;clay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.55,.55,.55,1);clay.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.7;S.view_layers[0].material_override=clay
 S.frame_set(344);S.timeline_markers.clear();S.render.resolution_percentage=75
 for actor,x in ([('JO',.45)] if args==['clay-jo'] else [('ADA',-1),('JO',.45)]):
  for o in bpy.data.objects:
   if o.type in ['MESH','CURVE','FONT']:o.hide_render=not (o.name.startswith(actor) or (actor=='JO' and o.name in ['Ash hammer handle','Silver hammer head']))
  for label,loc,target,scale in [('face',(x,-5,1.6),(x,.25,1.26),4.95),('three-quarter',(x+3,-4,1.65),(x,.25,1.26),4.95),('join-detail',(x+.9,-3,1.75),(x,-.07,1.53),1.25)]:
   c=S.camera;c.location=loc;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=scale;S.render.filepath=str(out/f'{actor.lower()}-clay-{label}.png');bpy.ops.render.render(write_still=True)
 for actor,side in ([('JO',-1)] if args==['clay-jo'] else [('ADA',1),('JO',-1)]):
  for o in bpy.data.objects:
   if o.type in ['MESH','CURVE','FONT']:o.hide_render=not (o.name.startswith(actor) or (actor=='JO' and o.name in ['Ash hammer handle','Silver hammer head']))
  hand=bpy.data.objects[actor+' glove'+str(side)].matrix_world.translation;target=hand+Vector((0,0,.15 if actor=='JO' else 0));c=S.camera;c.location=target+Vector((-.5,-2,.2));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.95 if actor=='JO' else .60
  S.render.filepath=str(out/f'{actor.lower()}-clay-hand-detail.png');bpy.ops.render.render(write_still=True)
print('ACTOR_EVIDENCE_OK',flush=True)
