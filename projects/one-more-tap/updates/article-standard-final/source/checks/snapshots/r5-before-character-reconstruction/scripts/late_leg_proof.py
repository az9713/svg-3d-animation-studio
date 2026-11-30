import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;out=D/'checks'/'exit-proof-r4';r=json.loads((D/'checks'/'exit-render-state-equivalence-r4.json').read_text());assert r['passed']
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=4;S.cycles.max_bounces=3;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_percentage=50;S.render.image_settings.file_format='PNG'
for f in r['frames_requiring_fresh_render']:
 S.frame_set(f);S.render.filepath=str(out/f'frame-{f:03}.png');bpy.ops.render.render(write_still=True)
receipt=dict(native_sha256=hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),fresh_frames=r['frames_requiring_fresh_render'],reused_frame_range=r['reused_frame_range'],frame_sha256={f:hashlib.sha256((out/f'frame-{f:03}.png').read_bytes()).hexdigest() for f in range(300,348)})
(D/'checks'/'late-proof-render-receipt-r4.json').write_text(json.dumps(receipt,indent=2));print('LATE_LEG_PROOF_OK',flush=True)
