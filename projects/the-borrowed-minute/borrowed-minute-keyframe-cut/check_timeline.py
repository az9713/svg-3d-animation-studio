"""Render a held pose and a moving frame from the saved Blender edit."""
from pathlib import Path
import bpy
D=Path(__file__).resolve().parent
s=bpy.context.scene
for frame in (89,131,199,351):
    s.frame_set(frame)
    s.render.image_settings.file_format='PNG'
    s.render.filepath=str(D/f'timeline-proof-{frame}.png')
    bpy.ops.render.render(write_still=True)

