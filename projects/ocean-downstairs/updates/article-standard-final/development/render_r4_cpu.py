"""Post-review CPU full-render entry point. Never auto-invoked by this revision."""
import bpy,json,hashlib,time,sys
from pathlib import Path
D=Path(__file__).resolve().parent;S=bpy.context.scene
assert '--full' in sys.argv,'Explicit --full required after independent review'
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();out=D/'frames-r4';out.mkdir(exist_ok=True)
ledger=out/'render-ledger.json';state=json.loads(ledger.read_text()) if ledger.exists() else {'native_sha256':sha,'frames':[],'engine':'CYCLES','device':'CPU','threads':2,'samples':12,'resolution':[1280,720]}
assert state['native_sha256']==sha,'Existing frames belong to a different native'
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=12;S.cycles.use_denoising=True;S.cycles.denoiser='OPENIMAGEDENOISE';S.render.threads_mode='FIXED';S.render.threads=2
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.use_persistent_data=True
done={r['frame'] for r in state['frames']}
for f in range(1,385):
 p=out/f'frame_{f:04d}.png'
 if f in done and p.exists():continue
 S.frame_set(f);S.render.filepath=str(p);t=time.time();bpy.ops.render.render(write_still=True)
 state['frames'].append({'frame':f,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'actual_camera':S.camera.name,'seconds':time.time()-t});ledger.write_text(json.dumps(state,indent=2));print('R4_FULL_FRAME',f,flush=True)
print('R4_FULL_RENDER_FINISHED',flush=True)
