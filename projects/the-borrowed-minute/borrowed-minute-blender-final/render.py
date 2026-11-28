from pathlib import Path
import bpy,sys,os
D=Path(__file__).resolve().parent;s=bpy.context.scene
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
s.cycles.device='GPU' if any(dev.use for dev in prefs.devices) else 'CPU';s.cycles.denoiser='OPTIX' if s.cycles.device=='GPU' else 'OPENIMAGEDENOISE'
s.render.use_persistent_data=True
print('Render device:',[(d.name,d.use) for d in prefs.devices],flush=True)
mode=os.getenv('FILM_PASS','final')
if mode=='draft':
    frames=[1,23,48,67,79,91,107,130,164,198,218,234,252,279,334]
    s.render.resolution_percentage=62;s.cycles.samples=5
elif mode=='groom':
    frames=[252];s.render.resolution_x=960;s.render.resolution_y=540
else:
    frames=range(int(os.getenv('FIRST_FRAME','1')),int(os.getenv('LAST_FRAME','360'))+1)
for f in frames:
    s.frame_set(f)
    s.render.filepath=str(D/'frames'/f'film-{f:03}.jpg') if mode=='final' else str(D/'checks'/f'{mode}-{f:03}.jpg')
    bpy.ops.render.render(write_still=True)

