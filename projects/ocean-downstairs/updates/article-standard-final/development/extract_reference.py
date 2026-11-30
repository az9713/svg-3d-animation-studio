"""Recover the approved source painting from the packed receipt scene."""
import bpy
from pathlib import Path
D=Path(__file__).resolve().parent
im=bpy.data.images['reference.png'];assert im.packed_file
(D/'reference.png').write_bytes(im.packed_file.data)
print('REFERENCE_RECOVERED',flush=True)
