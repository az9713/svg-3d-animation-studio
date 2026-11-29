"""Refresh the packed soundtrack after mastering, without changing visual animation."""
import bpy
from pathlib import Path
D=Path(__file__).resolve().parents[1];s=bpy.context.scene
editor=s.sequence_editor_create()
for strip in list(editor.strips):editor.strips.remove(strip)
for sound in list(bpy.data.sounds):bpy.data.sounds.remove(sound)
st=editor.strips.new_sound('ElevenLabs original score and miniature Foley',str(D/'audio'/'mix.wav'),channel=1,frame_start=1);st.sound.pack();st.sound.filepath='//audio/mix.wav';s.render.use_sequencer=False
bpy.ops.wm.save_as_mainfile(filepath=str(D/'scene.blend'));print('PACKED_MASTER_AUDIO',flush=True)
