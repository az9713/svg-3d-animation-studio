"""Portable receipts rebuild: extract the native packed image bytes first."""
import bpy
from pathlib import Path
R=Path(__file__).resolve().parent
for image in bpy.data.images:
 if image.packed_file:
  p=R/'textures'/Path(image.filepath).name;p.parent.mkdir(exist_ok=True);p.write_bytes(image.packed_file.data);print(p.name)
