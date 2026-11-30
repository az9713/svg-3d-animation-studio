"""Read-only binding and SVG mesh probe, for source-edit/reopen controls."""
import bpy,hashlib,json,sys
from pathlib import Path
D=Path(bpy.data.filepath).parent
o=bpy.data.objects['Pip / apron'];s=bpy.context.scene
positions=[[round(x,7) for x in v.co] for v in o.data.vertices]
packed=[x for x in bpy.data.sounds if x.packed_file]
data=dict(native_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),geometry_source_sha256=s.get('counter_final_source_sha256'),svg_sha256=s.get('counter_svg_sha256'),apron_mesh_sha256=hashlib.sha256(json.dumps(positions).encode()).hexdigest(),apron_vertices=len(positions),packed_audio_sha256=[hashlib.sha256(x.packed_file.data).hexdigest() for x in packed],frames=s.frame_end,fps=s.render.fps,resolution=[s.render.resolution_x,s.render.resolution_y],use_sequencer=s.render.use_sequencer)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
target=Path(args[0]) if args else D/'checks'/'final-r3'/'native-binding.json'
target.parent.mkdir(parents=True,exist_ok=True);target.write_text(json.dumps(data,indent=2));print(json.dumps(data))
