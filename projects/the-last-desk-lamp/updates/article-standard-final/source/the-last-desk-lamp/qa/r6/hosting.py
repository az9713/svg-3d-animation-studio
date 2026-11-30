import bpy,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(bpy.data.filepath).parent;s=bpy.context.scene;s.frame_set(222);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
suspended='--suspended-control' in sys.argv
if suspended:
    for o in s.objects:
        if o.name.startswith('Contour-hosted root silk vein'):o.location.z+=.02
    bpy.context.view_layer.update()
parts=json.loads((D/'curves.json').read_text());outlines=[]
for index in [0,7]:
    result=[]
    for seg in parts[index]['segments']:
        a,b,c,d=[Vector(v) for v in seg]
        for i in range(36):
            t=i/36;result.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
    outlines.append(result)
def inside(point,poly):
    x,y=point;hit=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a.y>y)!=(b.y>y) and x<(b.x-a.x)*(y-a.y)/(b.y-a.y)+a.x:hit=not hit
    return hit
rows=[];outside=0;worst=0
for side,name in [(-1,'Left wing hinge'),(1,'Right wing hinge')]:
    hinge=bpy.data.objects[name];inv=hinge.matrix_world.inverted();mem=next(o for o in hinge.children if o.name.startswith('Continuous cambered SVG'));ev=mem.evaluated_get(dg);me=ev.to_mesh();vs=[inv@ev.matrix_world@v.co for v in me.vertices];tree=BVHTree.FromPolygons(vs,[tuple(p.vertices) for p in me.polygons]);ev.to_mesh_clear()
    veins=[o for o in hinge.children if o.name.startswith(('Contour-hosted root silk vein','Directional root silk vein'))]
    assert len(veins)==6
    for o in veins:
        ev=o.evaluated_get(dg);me=ev.to_mesh();vs=[inv@ev.matrix_world@v.co for v in me.vertices];polys=[tuple(p.vertices) for p in me.polygons];ev.to_mesh_clear();bad=0;gap=0
        pairs=tree.overlap(BVHTree.FromPolygons(vs,polys));unseated=[];signed_ranges=[]
        # R6 native veins are twelve-vertex swept sections. Probe the actual
        # membrane's upper evaluated surface under every section vertex, so a
        # vein suspended a small distance above it cannot pass a distance ceiling.
        if o.type=='MESH':
            for ring in range(len(vs)//12):
                signed=[]
                for v in vs[ring*12:(ring+1)*12]:
                    hit=tree.ray_cast(Vector((v.x,v.y,1)),Vector((0,0,-1)),2)
                    if hit[0] is not None:signed.append(v.z-hit[0].z)
                if not signed or min(signed)>0.00002 or max(signed)<-0.00002:unseated.append(ring)
                if signed:signed_ranges.append([min(signed),max(signed)])
        for v in vs:
            src=Vector((abs(v.x)/.0081+4,47-v.y/.0081))
            if not any(inside(src,p) for p in outlines):bad+=1
            gap=max(gap,tree.find_nearest(v)[3])
        outside+=bad;worst=max(worst,gap);rows.append({'name':o.name,'evaluated_vertices':len(vs),'vertices_outside_membrane_outline':bad,'max_distance_to_actual_membrane_surface':gap,'actual_membrane_triangle_crossings':len(pairs),'unseated_native_sections':unseated,'section_signed_top_surface_ranges':signed_ranges})
report={'native_sha256':hashlib.sha256((D/'scene.blend').read_bytes()).hexdigest(),'actual_evaluated_veins':rows,'total_vertices_outside_outline':outside,'max_vein_surface_distance':worst,'edge_fringe_scope':'Intentional short edge fringes are separate named geometry; no long vein exempted.','time_scope':'Static attachment in each rigid wing-local frame; parent hinge motion preserves it.'}
control='--control' in sys.argv
report['known_bad_control']=control or suspended
if suspended:report['control_mutation']='All twelve actual native vein meshes raised .02 in their rigid wing-local frame, in memory only; unchanged source contour'
out=Path(__file__).resolve().parent/('known-bad-suspended-vein-control.json' if suspended else 'known-bad-vein-control.json' if control else 'vein-hosting.json')
out.write_text(json.dumps(report,indent=2));print(report)
if suspended:assert any(r['unseated_native_sections'] for r in rows),'Suspended same-contour vein must be rejected'
elif control:assert outside>0,'Old unhosted rib sample must be rejected'
else:
    assert outside==0 and worst<.006
    assert all(r['actual_membrane_triangle_crossings']>0 and not r['unseated_native_sections'] for r in rows),'Veins must actually blend with membrane throughout, not merely lie near it'
