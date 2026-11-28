"""Measure closure angle for the wooden wing against the downy breast in its landing pose."""
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import radians
s=bpy.context.scene;s.frame_set(48);O=bpy.data.objects;w=O['wing']
def tree(o):
 v=[o.matrix_world@v.co for v in o.data.vertices]
 o.data.calc_loop_triangles();return BVHTree.FromPolygons(v,[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
objects=[o for o in O['Chick travel and lift'].children_recursive if o.type=='MESH' and not o.name.startswith('Down filaments')]
trees=[tree(o) for o in objects]
pts=[o.matrix_world@p.co for o in objects for p in list(o.data.vertices)[::2]]
for angle in [3.4,3.55,3.65,3.72,3.8,3.88,3.94]:
 w.rotation_euler.z=radians(angle);bpy.context.view_layer.update();tr=tree(w)
 print(angle,round(min(tr.find_nearest(p)[3] for p in pts),2),[o.name for o,t in zip(objects,trees) if t.overlap(tr)])



