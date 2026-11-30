"""Read-only, actual-surface confirmation of retained stop overlap."""
import bpy,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;deck=bpy.data.objects['Rigid cedar balance plank']
def evaluated(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
    vs=[ev.matrix_world@v.co for v in me.vertices];fs=[list(p.vertices) for p in me.polygons];ev.to_mesh_clear()
    return vs,fs
rows=[]
for f in [1,204,288]:
    s.frame_set(f);v,p=evaluated(deck);tree=BVHTree.FromPolygons(v,p)
    for o in [x for x in bpy.data.objects if x.name.startswith('Rubber end cushion')]:
        vv,pp=evaluated(o);inside=[]
        for pt in vv:
            loc,normal,index,dist=tree.find_nearest(pt)
            # The evaluated rounded deck is convex, so inward nearest-face sign
            # establishes containment in addition to boundary triangle crossing.
            signed=(pt-loc).dot(normal)
            if signed<-.000001:inside.append(-signed)
        rows.append(dict(frame=f,cushion=o.name,deck_cushion_triangle_crossings=len(tree.overlap(BVHTree.FromPolygons(vv,pp))),cushion_vertices_inside_deck=len(inside),max_vertex_penetration=max(inside,default=0)))
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(dict(native=Path(bpy.data.filepath).name,rows=rows),indent=2));print(json.dumps(rows))
