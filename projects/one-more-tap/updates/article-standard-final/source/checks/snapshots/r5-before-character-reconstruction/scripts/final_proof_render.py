import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks'/'exit-proof-r4';out.mkdir(exist_ok=True)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=4;S.cycles.max_bounces=3;S.cycles.use_denoising=True;S.render.use_persistent_data=True;S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=50;S.render.image_settings.file_format='PNG'
for f in range(300,348):
 S.frame_set(f);S.render.filepath=str(out/f'frame-{f:03}.png');bpy.ops.render.render(write_still=True)
r=dict(native_sha256=hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),fresh_frames=list(range(300,348)),reused_frame_range=None,frame_sha256={f:hashlib.sha256((out/f'frame-{f:03}.png').read_bytes()).hexdigest() for f in range(300,348)},render_backend='CPU Cycles,3 threads,4 samples,persistent scene cache',scope='All48 frames freshly rendered from the final repaired native; no frame reuse.')
(D/'checks'/'final-proof-render-receipt-r4.json').write_text(json.dumps(r,indent=2));print('FINAL_PROOF_RENDER_OK',flush=True)
