"""Read-only exact native/source/hand binding and representative mesh probe."""
import bpy,json,hashlib,sys
from pathlib import Path
R=Path(__file__).resolve().parent;S=bpy.context.scene
o=next(o for o in bpy.data.objects if o.name.startswith('DAD / reunion near sculpted hand') and o.get('svg_kind')=='surface')
points=[[round(x,7) for x in v.co] for v in o.data.vertices]
res=dict(native_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),source_sha256=S.get('r6_build_source_sha256'),hand_svg_sha256=S.get('r6_embrace_svg_sha256'),hand_mesh_sha256=hashlib.sha256(json.dumps(points).encode()).hexdigest(),hand_vertices=len(points),frames=S.frame_end,fps=S.render.fps,resolution=[S.render.resolution_x,S.render.resolution_y],objects=len(bpy.data.objects),packed_images=sum(bool(i.packed_file) for i in bpy.data.images))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];out=Path(args[0]) if args else R/'checks/r6/native-binding.json';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(res,indent=2));print(json.dumps(res))
