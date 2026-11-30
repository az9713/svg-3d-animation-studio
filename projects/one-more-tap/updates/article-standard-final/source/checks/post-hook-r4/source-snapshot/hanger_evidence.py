import bpy
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks'/'actors-r4-final'
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=8;S.cycles.max_bounces=4;S.cycles.use_denoising=True;S.render.use_persistent_data=True;S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=75;S.render.image_settings.file_format='PNG'
clay=bpy.data.materials.new('Tool hanger construction clay');clay.use_nodes=True;clay.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.55,.55,.55,1);clay.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.7
S.frame_set(280);S.timeline_markers.clear();root=bpy.data.objects['JO MASTER'];target=root.matrix_world@Vector((-.36,-.12,.98))
for o in bpy.data.objects:
 if o.type in ['MESH','CURVE','FONT']:o.hide_render=not (o.name.startswith('JO ') or o.name in ['Ash hammer handle','Silver hammer head'])
for label,offset,override in [('front',Vector((-1.8,-2,.35)),clay),('side',Vector((-2,.6,.10)),clay),('color',Vector((-1.8,-2,.35)),None)]:
 S.view_layers[0].material_override=override;c=S.camera;c.location=target+root.matrix_world.to_3x3()@offset;c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();c.data.ortho_scale=1.6;S.render.filepath=str(out/f'jo-tool-hanger-{label}.png');bpy.ops.render.render(write_still=True)
print('HANGER_EVIDENCE_OK',flush=True)
