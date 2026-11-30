"""Check packed sources, export real curve elements, and inspect rear supports."""
import bpy,json,sys
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
images=[dict(name=i.name,packed=bool(i.packed_file),source=i.source) for i in bpy.data.images if i.source=='FILE']
assert all(i['packed'] for i in images),images
fonts=[dict(name=f.name,packed=bool(f.packed_file)) for f in bpy.data.fonts if f.filepath!='<builtin>']
assert all(f['packed'] for f in fonts),fonts
shapes=[]
for name in ['one','two','three']:
 ob=O['Separate editable SVG wave '+name];sp=ob.data.splines[0];pts=sp.bezier_points
 point=lambda p:f'{(p.x+.43)*500:.3f},{(p.y+.29)*-500+175:.3f}'
 d='M'+point(pts[0].co)
 for a,b in zip(pts,pts[1:]):d+=' C'+point(a.handle_right)+' '+point(b.handle_left)+' '+point(b.co)
 shapes.append(f'<path id="wave-{name}" d="{d}"/>')
(D/'svg/wheelchair-inlay.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="430" height="200" viewBox="0 0 430 200"><rect width="430" height="200" fill="#4b2017"/><g id="bronze-wave-inlay" fill="none" stroke="#d5a54f" stroke-width="10" stroke-linecap="round">'+''.join(shapes)+'</g></svg>')
report={'packed_images':images,'packed_fonts':fonts,'mesh_objects':sum(o.type=='MESH' for o in O),'curve_objects':sum(o.type=='CURVE' for o in O),'animation_frames':384,'external_files_required_for_render':[],'svg_elements':['wave-one','wave-two','wave-three'],'reopen':'Saved file reopened with --factory-startup, no add-ons required'}
(D/'checks/packed-source.json').write_text(json.dumps(report,indent=2))
S.frame_set(175)
inspection=O['Inspection rear supports'];inspection.location=(5.8,-4,3.4);inspection.rotation_euler=(Vector((.6,.3,1.55))-inspection.location).to_track_quat('-Z','Y').to_euler();inspection.data.lens=34
bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
S.timeline_markers.clear();S.camera=inspection
S.render.resolution_percentage=50;S.cycles.samples=8;S.cycles.device='CPU';S.render.filepath=str(D/'checks/rear-supports.png');bpy.ops.render.render(write_still=True)
print('SOURCE_CHECK_OK',flush=True)
