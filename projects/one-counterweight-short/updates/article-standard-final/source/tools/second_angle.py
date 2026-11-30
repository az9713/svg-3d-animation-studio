"""Render a second angle from the reopened scene without saving over the camera."""
from pathlib import Path
import bpy
from mathutils import Vector
d=Path(bpy.data.filepath).parent
s=bpy.context.scene
lamp=d.name=='the-last-desk-lamp'
s.frame_set(235 if lamp else 204)
cam=s.camera
cam.location=(7,-10,6.2) if lamp else (-4,-12,4.8)
target=Vector((0,.32,1.75) if lamp else (0,0,1.75))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(d/'second-angle.jpg');bpy.ops.render.render(write_still=True)
