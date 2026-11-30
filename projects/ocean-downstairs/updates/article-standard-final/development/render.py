import bpy,sys,time,json
from pathlib import Path
D=Path(__file__).resolve().parent;S=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['samples']
try:
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 S.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
except Exception:S.cycles.device='CPU'
S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
mode=args[0]
if mode=='samples':frames=[40,136,175,260,325,368];dest=D/'keyframes';S.cycles.samples=48
elif mode=='hero':frames=[175,368];dest=D/'hero-final';S.cycles.samples=16
elif mode=='proof':frames=list(range(121,169));dest=D/'proof-frames';S.cycles.samples=12
elif mode=='delivery-keyframes':frames=[88,175,368];dest=D/'frames';S.cycles.samples=12
elif mode=='bank-peaks':frames=[315,345,368];dest=D/'frames';S.cycles.samples=12
else:frames=list(range(1,385));dest=D/'frames';S.cycles.samples=12
dest.mkdir(exist_ok=True)
base_samples=S.cycles.samples
print('RENDER_CONFIGURATION',dict(device=S.cycles.device,samples=S.cycles.samples,threads=S.render.threads),flush=True)
for f in frames:
 p=dest/f'frame_{f:04d}.png'
 if p.exists():
  with p.open('rb') as stream:
   if p.stat().st_size>=12:
    stream.seek(-12,2)
    if stream.read()==b'\x00\x00\x00\x00IEND\xaeB\x60\x82':continue
  p.rename(p.with_suffix('.partial'))
 S.cycles.samples=48 if f>=289 and S.cycles.device=='GPU' else base_samples
 S.cycles.denoiser='OPTIX' if f>=289 and S.cycles.device=='GPU' else 'OPENIMAGEDENOISE'
 S.frame_set(f);S.render.filepath=str(p);st=time.time();bpy.ops.render.render(write_still=True)
 print('FINISHED_FRAME',f,round(time.time()-st,2),flush=True)
