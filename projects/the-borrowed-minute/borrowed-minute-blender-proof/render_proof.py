import bpy,os
from pathlib import Path
D=Path(__file__).resolve().parent;s=bpy.context.scene
cam=s.camera;s.render.use_persistent_data=True
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 for device in prefs.devices:device.use=device.type=='OPTIX'
 if any(dev.use for dev in prefs.devices):s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
 print('Renderer:',s.cycles.device,[(d.name,d.type,d.use) for d in prefs.devices],flush=True)
except RuntimeError:
 s.cycles.device='CPU'

if os.getenv('PROOF_PASS')=='preview':
 s.render.resolution_percentage=60;s.cycles.samples=4
 frames=[1,18,29,48]
else:frames=range(1,49)
for f in frames:
 s.frame_set(f);s.render.filepath=str(D/('preview-%02d.png'%f)) if os.getenv('PROOF_PASS')=='preview' else str(D/'frames'/('proof-%02d.png'%f))
 bpy.ops.render.render(write_still=True)
if os.getenv('PROOF_PASS')!='preview':
 s.camera=bpy.data.objects['Exterior dial inspection'];s.render.resolution_x=670;s.render.resolution_y=625;s.render.resolution_percentage=100
 s.render.filepath=str(D/'Clock-facing-the-room.png');bpy.ops.render.render(write_still=True)


