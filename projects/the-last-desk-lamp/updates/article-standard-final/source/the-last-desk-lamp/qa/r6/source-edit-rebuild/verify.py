import bpy,json,hashlib
from pathlib import Path
D=Path(bpy.data.filepath).parent
parts=json.loads((D/'curves.json').read_text());assert parts[0]['color']=='#538a78'
mem=[o for o in bpy.data.objects if o.name.startswith('Continuous cambered SVG')]
assert len(mem)==2 and all(o.data.materials[0].name.startswith('#538a78') for o in mem)
assert bpy.context.scene.frame_end==288 and bpy.context.scene.render.fps==24
assert any(strip.type=='SOUND' and strip.sound.packed_file for strip in bpy.context.scene.sequence_editor.strips)
assert not any(o.name.startswith('Letterpress lines') for o in bpy.data.objects)
print('FULL EDIT REBUILD REOPEN: both real membranes changed material; original duration, packed audio, flat ink retained')
