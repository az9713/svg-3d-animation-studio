import bpy,json,sys,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent));from body_contact_instrument import geometry,from_arrays,sheet_closed_pair,EPS
rows=[]
bpy.ops.mesh.primitive_cube_add(size=.2);cube=bpy.context.object;bpy.context.view_layer.update();solid=geometry(cube,Matrix.Identity(4),bpy.context.evaluated_depsgraph_get())
bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=16,major_radius=.05,minor_radius=.02);torus=bpy.context.object;bpy.context.view_layer.update();ring=geometry(torus,Matrix.Identity(4),bpy.context.evaluated_depsgraph_get())
for name,r,z,target,expected in [('large sheet slices cube with no contained sheet vertices',1,0,solid,True),('tangent support sheet',1,.1,solid,False),('separated sheet',1,.2,solid,False),('shallow sheet piercing at ten EPS',1,.09999,solid,True),('small sheet entirely in nonconvex channel',.01,0,ring,False),('large sheet slices nonconvex torus',.1,0,ring,True)]:
 sheet=from_arrays([Vector(p) for p in [(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)]],[(0,1,2),(0,2,3)]);result=sheet_closed_pair(sheet,target);hit=bool(result['inside_vertices'] or result['narrow_crossing']);rows.append({'case':name,'expected':expected,'actual':hit,'passed':hit==expected,**result})
D=Path(bpy.data.filepath).parent/'instrument-controls';D.mkdir(exist_ok=True);out={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'epsilon':EPS,'all_controls_passed':all(r['passed'] for r in rows),'rows':rows};(D/'open-sheet-controls.json').write_text(json.dumps(out,indent=2));print('SHEET_CONTROLS',out,flush=True);assert out['all_controls_passed']
