import bpy
from pathlib import Path
D=Path(__file__).resolve().parents[1];s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.samples=8;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
print('DENOISE',[(p.identifier,str(p.default)) for p in s.cycles.bl_rna.properties if 'denois' in p.identifier and hasattr(p,'default')],flush=True)
if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=True
for o in bpy.data.objects:
    if o.type=='LIGHT' and o.name!='Narrow glass reflection':o.data.specular_factor=0
s.frame_set(290);s.render.filepath=str(D/'qa'/'oidn-gpu-check.png');bpy.ops.render.render(write_still=True)
