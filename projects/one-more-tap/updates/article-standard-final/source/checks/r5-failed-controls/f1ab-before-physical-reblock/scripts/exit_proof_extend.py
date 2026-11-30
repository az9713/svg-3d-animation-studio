import bpy
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks'/'exit-proof-r4'
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=4;S.cycles.max_bounces=3;S.cycles.use_denoising=True
S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=50;S.render.image_settings.file_format='PNG'
for f in list(range(300,308))+list(range(345,348)):
 S.frame_set(f);S.render.filepath=str(out/f'frame-{f:03}.png');bpy.ops.render.render(write_still=True)
print('EXIT_PROOF_EXTEND_OK',flush=True)
