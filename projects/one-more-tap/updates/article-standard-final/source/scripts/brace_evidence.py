import bpy,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks'/'actors-r4-final'
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.max_bounces=4;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=75;S.render.image_settings.file_format='PNG'
clay=bpy.data.materials.new('Measured ladder brace clay');clay.use_nodes=True;clay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.55,.55,.55,1);clay.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.7;S.view_layers[0].material_override=clay
S.frame_set(280);S.timeline_markers.clear();hand=bpy.data.objects['JO glove-1'];point=hand.matrix_world.translation.copy()
def under(o,h):
 while o:
  if o==h:return True
  o=o.parent
 return False
for o in bpy.data.objects:
 if o.type in ['MESH','CURVE','FONT']:o.hide_render=not (under(o,hand) or o.name.startswith('Hatch ladder') or o.name=='JO forearm-1')
for label,offset in ([] if '--rear-only' in sys.argv else [('front',Vector((-.15,-1.5,.12))),('side',Vector((1.5,-.12,.12)))]):
 c=S.camera;target=point+Vector((0,.055,0));c.location=target+offset;c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=.52;S.render.filepath=str(out/f'jo-clay-ladder-brace-{label}.png');bpy.ops.render.render(write_still=True)
S.frame_set(340)
for o in bpy.data.objects:
 if o.type in ['MESH','CURVE','FONT']:o.hide_render=not (o.name.startswith(('JO ','Hatch ladder','Fixed stage plank')) or o.name in ['Hatch lid','Ash hammer handle','Silver hammer head'])
c=S.camera;target=Vector((.65,.65,1.15));c.location=(2.7,4.5,1.6);c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=4.6;S.render.filepath=str(out/'jo-clay-turn-rear-support.png');bpy.ops.render.render(write_still=True)
print('BRACE_EVIDENCE_OK',flush=True)
