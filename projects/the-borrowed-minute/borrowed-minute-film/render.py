"""Render the packed scene's missing frames, including on another machine."""
import bpy
import sys
from pathlib import Path

base = Path(__file__).resolve().parent
out = base / "frames"
scene = bpy.context.scene
if '--' in sys.argv:
    first,last,destination=sys.argv[sys.argv.index('--')+1:]
    scene.frame_start=int(first)
    scene.frame_end=int(last)
    out=Path(destination).resolve()
out.mkdir(exist_ok=True)
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "OPTIX"
    scene.cycles.device = "GPU" if any(d.use for d in prefs.devices) else "CPU"
except Exception:
    scene.cycles.device = "CPU"
if scene.cycles.device=="CPU":scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.use_persistent_data = True
scene.render.filepath = str(out / "frame_")
scene.render.use_overwrite = False
scene.render.use_placeholder = False
for f in range(scene.frame_start,scene.frame_end+1):
    path=out/f'frame_{f:04d}.jpg'
    if path.is_file():
        complete=False
        if path.stat().st_size>=2:
            with path.open('rb') as stream:
                stream.seek(-2,2)
                complete=stream.read(2)==bytes((255,217))
        if not complete:path.replace(path.with_suffix('.partial'))
    if not path.is_file():
        scene.frame_start=f
        break
print("RENDER_DEVICE", scene.cycles.device, flush=True)
bpy.ops.render.render(animation=True)
