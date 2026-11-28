"""Open an extracted packed project in Blender and verify its master and payoff frame."""
import bpy,json
from pathlib import Path
D=Path(bpy.data.filepath).parent
scene=bpy.data.scenes['The Borrowed Minute'];master=bpy.data.scenes['Master - picture and stereo']
images=[im for im in bpy.data.images if im.source=='FILE' and im.filepath];sounds=[s for s in bpy.data.sounds if s.filepath]
assert len(images)>=3 and all(im.packed_file for im in images)
assert len(sounds)==1 and sounds[0].packed_file
assert len(master.sequence_editor.strips)==2
bpy.context.window.scene=master
bpy.ops.sound.mixdown(filepath=str(D/'isolated-master.wav'),container='WAV',codec='PCM',format='S16')
bpy.context.window.scene=scene
scene.frame_set(326)
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 scene.cycles.device='GPU' if any(dev.use for dev in prefs.devices) else 'CPU'
except RuntimeError:scene.cycles.device='CPU'
if scene.cycles.device=='CPU':scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.filepath=str(D/'isolated-326.jpg');bpy.ops.render.render(write_still=True)
(D/'isolated-check.json').write_text(json.dumps(dict(blender=bpy.app.version_string,packed_images=[im.name for im in images],packed_sounds=[s.name for s in sounds],master_components=[strip.name for strip in master.sequence_editor.strips],rendered_frame=326),indent=2))
