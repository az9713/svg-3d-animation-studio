"""Embed stereo master and add a VSE delivery scene without flattening the artwork."""
from pathlib import Path
import bpy,json,sys,math
D=Path(__file__).resolve().parent
s=bpy.context.scene
master=bpy.data.scenes.get('Master • picture and stereo') or bpy.data.scenes.new('Master • picture and stereo')
master.frame_start=1;master.frame_end=384;master.render.fps=24
master.render.resolution_x=1280;master.render.resolution_y=720;master.render.resolution_percentage=100
master.render.engine='BLENDER_WORKBENCH';master.render.threads_mode='FIXED';master.render.threads=2
master.render.image_settings.media_type='VIDEO';master.render.image_settings.file_format='FFMPEG';master.render.ffmpeg.format='MPEG4'
master.render.ffmpeg.codec='H264';master.render.ffmpeg.audio_codec='AAC';master.render.ffmpeg.audio_bitrate=192;master.render.ffmpeg.audio_mixrate=48000
master.render.filepath='//rebuild-master.mp4'
seq=master.sequence_editor_create()
for strip in list(seq.strips):seq.strips.remove(strip)
seq.strips.new_scene('Editable illuminated manuscript rig',s,1,1)
sound=seq.strips.new_sound('ElevenLabs score and timed foley',str(D/'audio/mix.wav'),2,1)
sound.sound.pack()
sound.sound.filepath='//audio/mix.wav'
# Reopenable source: all image-free vector surfaces and packed font remain editable.
assert not any(x.type=='IMAGE' for x in bpy.data.objects)
info=dict(scenes=[x.name for x in bpy.data.scenes],objects=len(bpy.data.objects),meshes=len(bpy.data.meshes),curves=len(bpy.data.curves),packed_fonts=[f.name for f in bpy.data.fonts if f.packed_file],packed_sounds=[x.name for x in bpy.data.sounds if x.packed_file],external_images=[x.filepath for x in bpy.data.images if x.source=='FILE' and not x.packed_file])
assert info['packed_sounds'];assert not info['external_images']
bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
bpy.context.window.scene=s;s.frame_set(181)
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Open Wide, Your Majesty.blend'))
(D/'qa/packed-scene.json').write_text(json.dumps(info,indent=2));print(json.dumps(info,indent=2))
