"""Independently render the scene's connected-sleeve shots without overwriting earlier frames."""
from pathlib import Path
import bpy,json
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
scene=bpy.context.scene
assert bpy.data.objects.get('CHILD continuous offscreen winter sleeve')
destination=root/'screening/chance-of-fingers/sleeve-renders';destination.mkdir(parents=True,exist_ok=True)
script=root/'chance-of-fingers/scripts/render.py'
config=script.read_text().split("args=sys.argv")[0]
exec(compile(config,str(script),'exec'),{'__file__':str(script)})
scene.cycles.samples=8
# Render every pose between the approach and withdrawal with the revised packed scene.
for frame in range(88,326):
    filename=destination/f'{frame:04d}.png'
    if filename.exists():continue
    scene.frame_set(frame);scene.render.filepath=str(filename)
    bpy.ops.render.render(write_still=True)

