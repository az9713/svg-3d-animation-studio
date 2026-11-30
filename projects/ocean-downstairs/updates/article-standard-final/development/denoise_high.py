import bpy,time,json
from pathlib import Path
D=Path(__file__).resolve().parent;S=bpy.context.scene;p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
S.cycles.device='GPU';S.cycles.denoiser='OPTIX';S.cycles.samples=48;S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True;S.frame_set(300);S.render.filepath=str(D/'benchmark/optix48.png')
t=time.time();bpy.ops.render.render(write_still=True)
p=D/'checks/denoiser-benchmark.json';r=json.loads(p.read_text());r['runs'].append(dict(label='optix-48',denoiser='OPTIX',samples=48,seconds=time.time()-t));p.write_text(json.dumps(r,indent=2));print('OPTIX_48_SECONDS',time.time()-t,flush=True)
