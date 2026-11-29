"""Render named frames or the entire scene using local Blender and modest threads."""
import bpy,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene
S.render.threads_mode='FIXED';S.render.threads=2
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX';prefs.get_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    S.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
except Exception:S.cycles.device='CPU'
S.cycles.denoiser='OPENIMAGEDENOISE'
if hasattr(S.cycles,'denoising_use_gpu'):S.cycles.denoising_use_gpu=S.cycles.device=='GPU'
S.cycles.max_bounces=8;S.cycles.transmission_bounces=6;S.cycles.diffuse_bounces=2;S.cycles.glossy_bounces=3
S.render.use_persistent_data=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['samples']
if args[0]=='samples':
    S.cycles.samples=28
    for f in [27,94,169,222,290,374]:
        S.frame_set(f);S.render.filepath=str(D/'qa'/f'sample-{f:03}.png');bpy.ops.render.render(write_still=True)
elif args[0]=='final-check':
    S.cycles.samples=12
    for f in [27,290,374]:
        S.frame_set(f);S.render.filepath=str(D/'qa'/f'final-check-{f:03}.png');bpy.ops.render.render(write_still=True)
    S.frame_set(94);S.camera.location=(-7,-12,6);S.camera.rotation_euler=(__import__('mathutils').Vector((0,0,2.75))-S.camera.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=str(D/'qa'/'second-angle.png');bpy.ops.render.render(write_still=True)
elif args[0]=='sleeve-check':
    S.cycles.samples=8
    for f in [130,165,181,201,231,280,290,313]:
        S.frame_set(f);S.render.filepath=str(D/'qa'/f'sleeve-check-{f:03}.png');bpy.ops.render.render(write_still=True)
elif args[0]=='proof':
    S.cycles.samples=8;S.render.resolution_percentage=75
    for f in range(193,241):
        p=D/'qa'/'proof-frames-final'/f'{f:04}.png';p.parent.mkdir(exist_ok=True)
        S.frame_set(f);S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
elif args[0] in ['full','edges']:
    S.cycles.samples=8
    import json
    (D/'qa'/'render-settings.json').write_text(json.dumps({'engine':S.render.engine,'device':S.cycles.device,'samples':S.cycles.samples,'denoiser':S.cycles.denoiser,'gpu_denoise':S.cycles.denoising_use_gpu,'threads':S.render.threads,'max_bounces':S.cycles.max_bounces,'transmission_bounces':S.cycles.transmission_bounces,'resolution':[S.render.resolution_x,S.render.resolution_y]},indent=2))
    render_frames=list(range(1,88))+list(range(326,385)) if args[0]=='edges' else range(1,385)
    for f in render_frames:
        p=D/'frames'/f'{f:04}.png'
        if p.is_file():continue
        S.frame_set(f);S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
elif args[0]=='second-angle':
    S.frame_set(94);S.camera.location=(-7,-12,6);S.camera.rotation_euler=(__import__('mathutils').Vector((0,0,2.75))-S.camera.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=str(D/'qa'/'second-angle.png');bpy.ops.render.render(write_still=True)
print('RENDER_COMPLETE',args[0],flush=True)
