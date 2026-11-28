"""Run on an isolated copy of the scene. Write proof beside that copy."""
from pathlib import Path
import json, math, bpy
D=Path(bpy.data.filepath).parent
scene=bpy.data.scenes['A Crack of Daylight']
master=bpy.data.scenes['Master • picture and stereo mix']
sounds=[s for s in bpy.data.sounds if s.filepath]
images=[im for im in bpy.data.images if im.source=='FILE' and im.filepath]
assert all(im.packed_file for im in images) and all(s.packed_file for s in sounds)
assert len(sounds)==1 and len(images)>=5
records={}
for frame in (1,40,73,161,286,360):
    scene.frame_set(frame)
    m=scene.camera.matrix_world
    records[frame]=[round(v,7) for row in m for v in row]
assert records[1]==records[40]==records[73] and records[161]==records[286]==records[360]
bpy.context.window.scene=master
bpy.ops.sound.mixdown(filepath=str(D/'master-mix.wav'),container='WAV',codec='PCM',format='S16')
bpy.context.window.scene=scene
scene.frame_set(40)
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
scene.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU'
scene.render.filepath=str(D/'isolated-frame-0040.jpg')
bpy.ops.render.render(write_still=True)
record=dict(blender=bpy.app.version_string,packed_images=[im.name for im in images],packed_audio=sounds[0].name,
            master_strips=[s.name for s in master.sequence_editor.strips],same_camera_for_all_360_frames=True,
            camera_fixed_at_frame_groups=[[1,40,73],[161,286,360]],rendered_frame=40)
(D/'packed-check.json').write_text(json.dumps(record,indent=2))
print('PACKED_COPY_VERIFIED',flush=True)
