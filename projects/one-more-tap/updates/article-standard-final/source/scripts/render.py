import bpy,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene
S.render.threads_mode='FIXED';S.render.threads=4
S.render.engine='BLENDER_EEVEE';S.eevee.taa_render_samples=64;S.eevee.use_raytracing=True
# Use the shared GPU only for small batches; CPU fallback remains portable.
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 S.cycles.device='GPU'
except Exception:S.cycles.device='CPU'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
frames=range(1,385) if not args else range(int(args[0]),int(args[1])+1)
for f in frames:
 target=D/'frames'/f'frame_{f:04}.jpg'
 if target.exists():continue
 S.frame_set(f);S.render.filepath=str(target);bpy.ops.render.render(write_still=True)
