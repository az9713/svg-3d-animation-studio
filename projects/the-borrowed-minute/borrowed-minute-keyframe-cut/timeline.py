"""Run with Blender 5.3 --background --factory-startup --python timeline.py."""
from pathlib import Path
import bpy
D=Path(__file__).resolve().parent
s=bpy.context.scene
s.name='The Borrowed Minute'
s.render.resolution_x,s.render.resolution_y=1280,720
s.render.resolution_percentage=100
s.render.fps=24
s.frame_start,s.frame_end=1,360
s.view_settings.view_transform='Standard'
ed=s.sequence_editor_create()
# Each shot is a trim of the same locally rendered picture reel.
shots=[(1,72,'Noon call'),(73,110,'Shell opens'),(111,189,'Brake and Mama'),
       (190,198,'Look to the hatch'),(199,231,'Wait two ticks'),(232,251,'Chick reaches'),
       (252,360,'The answer')]
for ch,(start,end,title) in enumerate(shots,2):
    strip=ed.strips.new_movie(title,str(D/'picture.mp4'),channel=ch,frame_start=1)
    strip.frame_offset_start=start-1
    strip.frame_offset_end=360-end
    assert (strip.frame_final_start,strip.frame_final_end)==(start,end+1)
    s.timeline_markers.new(title,frame=start)
sound=ed.strips.new_sound('Original stereo master',str(D/'audio/mix.wav'),channel=1,frame_start=1)
for fr,im in zip((131,199,351),sorted((D/'art').glob('0[123]*.png'))):
    strip=ed.strips.new_image(im.stem,str(im),channel=10,frame_start=fr)
    strip.frame_final_duration=1
    strip.transform.scale_x=1280/1672
    strip.transform.scale_y=720/941
    s.timeline_markers.new('Approved pose '+im.stem,frame=fr)
# Save media paths relative to the edit so both source bundles can be moved together.
for strip in ed.strips:
    if strip.type=='MOVIE':strip.filepath='//picture.mp4'
    if strip.type=='IMAGE':strip.directory='//art/'
sound.sound.filepath='//audio/mix.wav'
s.frame_set(1)
s.sync_mode='AUDIO_SYNC'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        area.spaces.active.view_type='SEQUENCER_PREVIEW'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'The Borrowed Minute - keyframe cut.blend'),relative_remap=False,compress=True)
# Reopen to catch missing dependencies and mistimed strips after serialization.
bpy.ops.wm.open_mainfile(filepath=str(D/'The Borrowed Minute - keyframe cut.blend'))
for strip in bpy.context.scene.sequence_editor.strips:
    if strip.type=='MOVIE':path=bpy.path.abspath(strip.filepath)
    elif strip.type=='SOUND':path=bpy.path.abspath(strip.sound.filepath)
    else:path=Path(bpy.path.abspath(strip.directory))/strip.elements[0].filename
    assert Path(path).is_file(),path
print('Verified movie, sound and artwork paths for 11 sequence strips.')

