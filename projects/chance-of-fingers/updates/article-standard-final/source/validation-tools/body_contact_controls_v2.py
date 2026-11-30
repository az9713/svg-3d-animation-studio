"""Unsaved closed-mesh nonconvex classifier controls; no tolerances changed."""
import bpy,json,sys,hashlib
from pathlib import Path
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from body_contact_instrument import geometry,pair,EPS
O=bpy.data.objects;dg=bpy.context.evaluated_depsgraph_get();rows=[]
def g(ob):bpy.context.view_layer.update();return geometry(ob,Matrix.Identity(4),dg)
def result(name,a,b,expect,classification='independent solids'):
 r=pair(g(a),g(b));hit=bool(r['inside_vertices'] or r['narrow_crossing']);rows.append({'case':name,'expected_intersection':expect,'actual_intersection':hit,'passed':hit==expect,'classification':classification,**r})
bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=16,major_radius=.05,minor_radius=.02);ring=bpy.context.object
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.014,depth=.10);shaft=bpy.context.object
result('shaft completely inside authored open channel',ring,shaft,False)
result('identical nonconvex closed solids overlap in volume',ring,ring,True)
shaft.location.x=.04;result('shifted shaft crosses channel wall',ring,shaft,True)
shaft.location.x=.3;result('known separated',ring,shaft,False)
bpy.ops.mesh.primitive_cube_add(size=.2);touch_a=bpy.context.object
bpy.ops.mesh.primitive_cube_add(size=.2,location=(0,0,.2));touch_b=bpy.context.object
result('exact support face contact, no positive interior interval',touch_a,touch_b,False)
touch_b.location.z=.19999;result('real shallow penetration at ten times unchanged EPS',touch_a,touch_b,True)
result('identical convex closed solids overlap in volume',touch_a,touch_a,True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.08);solid=bpy.context.object;shaft.location.x=0
result('original closed solid glove proxy contains shaft',solid,shaft,True)
bpy.ops.mesh.primitive_cube_add(size=2);large=bpy.context.object
bpy.ops.mesh.primitive_cube_add(size=.2);small=bpy.context.object
result('full containment with no crossing edges',large,small,True)
large.scale=(1,.06,.06);small.scale=(.6,10,.6)
result('edge crossing bars with no inside vertices',large,small,True)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.1);cap=bpy.context.object;cap.location=(0,0,.08)
bpy.ops.mesh.primitive_cylinder_add(radius=.09,depth=.3);sleeve=bpy.context.object
result('adjacent authored cap construction union',cap,sleeve,True,'Expected local garment union; instrument must detect raw overlap, never exempt by geometry.')
D=Path(bpy.data.filepath).parent/'instrument-controls';D.mkdir(exist_ok=True);out={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'epsilon':EPS,'unsaved_synthetic_objects_only':True,'all_controls_passed':all(r['passed'] for r in rows),'rows':rows};(D/'nonconvex-controls.json').write_text(json.dumps(out,indent=2));print('NONCONVEX_CONTROLS',out['all_controls_passed'],flush=True);assert out['all_controls_passed']
