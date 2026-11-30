"""Read-only render adapter for the established frozen-native film workflow."""
import bpy, hashlib, json, sys
from pathlib import Path
argv=sys.argv[sys.argv.index('--')+1:]
config=json.loads(Path(argv[0]).read_text())
R=Path(__file__).resolve().parents[1]
native=R/config['native'];out=R/config['output'];out.mkdir(parents=True,exist_ok=True)
assert Path(bpy.data.filepath).resolve()==native.resolve()
assert hashlib.sha256(native.read_bytes()).hexdigest()==config['native_sha256']
sc=bpy.context.scene
assert (sc.frame_start,sc.frame_end,sc.render.fps,sc.render.fps_base)==(1,config['frames'],24,1.0)
assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1280,720,100)
if config.get('render_execution')=='native-cycles-optix':
    assert sc.render.engine=='CYCLES'
    prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.refresh_devices()
    for device in prefs.devices:device.use=device.type=='OPTIX'
    assert any(d.use and d.type=='OPTIX' for d in prefs.devices)
    sc.cycles.device='GPU'
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.image_settings.file_format='JPEG';sc.render.filepath=str(out/'frames/frame-')
(out/'frames').mkdir(exist_ok=True)
first,last=int(argv[1]),int(argv[2]);assert 1<=first<=last<=config['frames']
settings={'native_sha256':config['native_sha256'],'engine':sc.render.engine,'cycles_samples':sc.cycles.samples,
          'eevee_samples':getattr(getattr(sc,'eevee',None),'taa_render_samples',None),
          'device':sc.cycles.device if sc.render.engine=='CYCLES' else 'native EEVEE',
          'threads':2,'size':[1280,720],'frames':[first,last],
          'scope':'Read-only execution of frozen candidate; no saving, model, pose, camera or timing edit.'}
(out/f'execution-{first:03d}-{last:03d}.json').write_text(json.dumps(settings,indent=2)+'\n')
print('FROZEN_RENDER_EXECUTION',json.dumps(settings),flush=True)
for frame in range(first,last+1):
    sc.frame_set(frame);sc.render.filepath=str(out/f'frames/frame-{frame:04d}.jpg')
    bpy.ops.render.render(write_still=True)
assert hashlib.sha256(native.read_bytes()).hexdigest()==config['native_sha256']
