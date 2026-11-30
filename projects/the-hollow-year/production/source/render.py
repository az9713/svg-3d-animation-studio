import bpy,sys
from pathlib import Path
p=Path(bpy.data.filepath).parent
s=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
for mode in ('OPTIX','CUDA'):
    try:
        prefs.compute_device_type=mode
        prefs.refresh_devices()
        if any(d.type==mode for d in prefs.devices):
            for d in prefs.devices:d.use=d.type==mode
            s.cycles.device='GPU'
            print('DEVICE',mode,flush=True)
            break
    except Exception:pass
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args and args[0]=='proof':
    s.render.resolution_percentage=72;s.cycles.samples=6
    for f in (62,149,239,339):
        s.frame_set(f);s.render.filepath=str(p/'proofs'/f'proof-{f}.jpg');bpy.ops.render.render(write_still=True)
else:
    s.render.use_persistent_data=True
    for f in range(1,s.frame_end+1):
        out=p/'final-frames'/f'frame-{f:04}.jpg'
        out.parent.mkdir(parents=True,exist_ok=True)
        if out.exists() and out.stat().st_size>3000:continue
        s.frame_set(f);s.render.filepath=str(out);bpy.ops.render.render(write_still=True)
