"""Sequential same-frame denoiser comparison with the normal film process stopped."""
import bpy,time,json
from pathlib import Path
D=Path(__file__).resolve().parent;B=D/'benchmark';B.mkdir(exist_ok=True);S=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
S.cycles.device='GPU';S.cycles.samples=12;S.render.threads_mode='FIXED';S.render.threads=4;S.render.use_persistent_data=True
S.frame_set(300);rows=[];original_gpu=getattr(S.cycles,'denoising_use_gpu',None)
for label,denoiser in [('oidn-first','OPENIMAGEDENOISE'),('optix','OPTIX'),('oidn-repeat','OPENIMAGEDENOISE')]:
 S.cycles.denoiser=denoiser;S.render.filepath=str(B/(label+'.png'));t=time.time();bpy.ops.render.render(write_still=True)
 row=dict(label=label,denoiser=denoiser,seconds=time.time()-t);rows.append(row);print('DENOISER_BENCHMARK',row,flush=True)
(D/'checks/denoiser-benchmark.json').write_text(json.dumps(dict(frame=300,device='OptiX GPU',samples=12,threads=4,denoising_use_gpu=original_gpu,runs=rows,scope='Normal Ocean render stopped. Other films continued on the shared GPU; timings are sequential controls, not a claim of exclusive machine access.'),indent=2))
