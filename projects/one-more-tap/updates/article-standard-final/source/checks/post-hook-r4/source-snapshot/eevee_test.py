import bpy
from pathlib import Path
S=bpy.context.scene;S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=48;S.eevee.use_raytracing=True
for f in [24,108,154]:
 S.frame_set(f);S.render.filepath=str(Path(bpy.data.filepath).parent/'checks'/f'ray-{f}.jpg');bpy.ops.render.render(write_still=True)
