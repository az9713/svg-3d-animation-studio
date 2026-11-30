"""Time continuous native rendering on three actual future delivery frames."""
import bpy,time,json
from pathlib import Path
D=Path(__file__).resolve().parent;S=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
S.cycles.device='GPU';S.cycles.samples=12;S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
S.frame_start=180;S.frame_end=182;S.render.filepath=str(D/'frames/frame_');S.render.use_overwrite=False
start=time.time();bpy.ops.render.render(animation=True)
(D/'checks/animation-render-benchmark.json').write_text(json.dumps({'frames':[180,181,182],'elapsed_seconds':time.time()-start,'resolution':[1280,720],'samples':12,'threads':4,'device':'OptiX GPU'},indent=2))
print('CONTINUOUS_RENDER_SECONDS',time.time()-start,flush=True)
