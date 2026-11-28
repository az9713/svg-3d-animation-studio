"""Intersect actual beetle triangles with the jar, mushrooms and walking leaf."""
from pathlib import Path
from collections import Counter
import json
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

D = Path(__file__).resolve().parent
scene = bpy.context.scene
root = bpy.data.objects['Beetle • body rig']
parts = [o for o in root.children_recursive if o.type == 'MESH' and not o.hide_render]
obstacles = [o for o in scene.objects if o.name.startswith(('Forest floor','Hollow jar', 'Radially folded cap', 'Tapered stipe', 'V-notched beech leaf', 'Leaf stem'))]
def geometry(o):
    vertices = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get('co', vertices)
    o.data.calc_loop_triangles()
    tri = np.empty(len(o.data.loop_triangles) * 3, np.int32)
    o.data.loop_triangles.foreach_get('vertices',tri)
    return vertices.reshape(-1,3), tri.reshape(-1,3).tolist()
meshes = {o:geometry(o) for o in parts+obstacles}
def world(o):
    m = np.array(o.matrix_world)
    return meshes[o][0] @ m[:3,:3].T + m[:3,3]
cache = {}
hits = {}
motion = []
for time in np.arange(1,360.01,.5):
    f = int(time)
    scene.frame_set(f,subframe=float(time-f))
    if time == f:
        motion.append((f,*root.matrix_world.translation))
    for ob in obstacles:
        transform = tuple(map(tuple,ob.matrix_world))
        if ob not in cache or transform != cache[ob][0]:
            v = world(ob)
            cache[ob] = (transform,v.min(axis=0),v.max(axis=0),BVHTree.FromPolygons(v.tolist(),meshes[ob][1],all_triangles=True))
    for part in parts:
        v = world(part)
        lo,hi = v.min(axis=0),v.max(axis=0)
        tree = None
        for ob,(_,a,b,surface) in cache.items():
            if (hi<a).any() or (lo>b).any(): continue
            if tree is None: tree = BVHTree.FromPolygons(v.tolist(),meshes[part][1],all_triangles=True)
            if tree.overlap(surface):
                k = ob.name+' / '+part.name
                if k not in hits: hits[k]=[]
                hits[k].append(time)
def intervals(values):
    groups=[]
    for t in values:
        if groups and t==groups[-1][-1]+.5: groups[-1][-1]=t
        else: groups.append([t,t])
    return groups
diff=np.diff(np.asarray(motion)[:,1:],axis=0)
records = dict(sample_interval_frames=.5, evaluations=719, beetle_meshes=len(parts),
               obstacle_meshes=[o.name for o in obstacles], triangle_intersection_ranges={k:intervals(v) for k,v in hits.items()},
               largest_vertical_steps=[(int(i+2),round(float(diff[i,2]),4)) for i in np.argsort(abs(diff[:,2]))[-6:][::-1]])
(D/'mesh-check.json').write_text(json.dumps(records,indent=2))
print(json.dumps(records),flush=True)
