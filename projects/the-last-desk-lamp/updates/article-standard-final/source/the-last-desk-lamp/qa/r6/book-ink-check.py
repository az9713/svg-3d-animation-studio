import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;s.frame_set(222);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def mesh(o):
    ev=o.evaluated_get(dg);m=ev.to_mesh();verts=[ev.matrix_world@v.co for v in m.vertices];polys=[tuple(p.vertices) for p in m.polygons];ev.to_mesh_clear();return BVHTree.FromPolygons(verts,polys)
feet=[o for o in bpy.data.objects if o.name.startswith(('Planted tarsus','Paired terminal tarsal grip','Flexed anatomical ankle'))]
inks=[o for o in bpy.data.objects if o.name.startswith(('Letterpress lines','Fine page frame','Fore-edge retaining lip'))]
rows=[]
for o in feet:
    a=mesh(o)
    for ink in inks:
        overlaps=a.overlap(mesh(ink))
        if overlaps:rows.append({'foot':o.name,'support_detail':ink.name,'triangle_overlaps':len(overlaps)})
p=Path(__file__).resolve().parent/'book-ink-check.json';p.write_text(json.dumps({'static_fixed_support_frame':222,'actual_foot_printed_detail_intersections':rows},indent=2));print(rows)
