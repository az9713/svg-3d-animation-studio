import bpy
from pathlib import Path
D=Path(__file__).resolve().parents[1];s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.render.threads_mode='FIXED';s.render.threads=2
s.frame_set(169);s.render.filepath=str(D/'qa'/'corrected-hand.png');bpy.ops.render.render(write_still=True)
s.render.engine='CYCLES'
print('EEVEE_PROPS',[(p.identifier,str(p.default)) for p in s.eevee.bl_rna.properties if hasattr(p,'default')],flush=True)
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.eevee.use_raytracing=True
for m in bpy.data.materials:
    try:m.use_raytrace_refraction=True
    except:pass
s.frame_set(290);s.render.filepath=str(D/'qa'/'eevee-test.png');bpy.ops.render.render(write_still=True)
