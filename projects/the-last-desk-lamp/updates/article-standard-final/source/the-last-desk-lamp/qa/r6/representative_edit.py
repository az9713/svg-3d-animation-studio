"""Isolated representative authored-color edit through the full source workflow."""
from pathlib import Path
import subprocess,shutil,json,hashlib

Q=Path(__file__).resolve().parent;D=Q.parents[1];R=D.parent
T=Q/'source-edit-rebuild';F=T/D.name
F.mkdir(parents=True,exist_ok=True);(T/'tools').mkdir(exist_ok=True);(F/'audio').mkdir(exist_ok=True)
sources=['r3_model.py','r6_model.py','r6_design.py','r5_flat_ink.py']
for n in sources:shutil.copy2(D/n,F/n)
for n in ['build.py','lamp.py']:shutil.copy2(R/'tools'/n,T/'tools'/n)
shutil.copy2(D/'audio/mix.wav',F/'audio/mix.wav')
design=F/'r6_design.py';design.write_text(design.read_text().replace("('silk','#4e8170'","('silk','#538a78'",1))
exe='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
subprocess.run(['python',str(design)],check=True,cwd=T)
with (T/'build.log').open('w') as log:
    subprocess.run([exe,'--factory-startup','-b','--python-exit-code','1','-t','2','--python','tools/build.py','--',D.name],check=True,cwd=T,stdout=log,stderr=subprocess.STDOUT)
verify=T/'verify.py'
verify.write_text('''import bpy,json,hashlib
from pathlib import Path
D=Path(bpy.data.filepath).parent
parts=json.loads((D/'curves.json').read_text());assert parts[0]['color']=='#538a78'
mem=[o for o in bpy.data.objects if o.name.startswith('Continuous cambered SVG')]
assert len(mem)==2 and all(o.data.materials[0].name.startswith('#538a78') for o in mem)
assert bpy.context.scene.frame_end==288 and bpy.context.scene.render.fps==24
assert any(strip.type=='SOUND' and strip.sound.packed_file for strip in bpy.context.scene.sequence_editor.strips)
assert not any(o.name.startswith('Letterpress lines') for o in bpy.data.objects)
print('FULL EDIT REBUILD REOPEN: both real membranes changed material; original duration, packed audio, flat ink retained')
''')
with (T/'reopen.log').open('w') as log:
    subprocess.run([exe,'--factory-startup','-b',str(F/'scene.blend'),'--python-exit-code','1','-t','2','--python',str(verify)],check=True,cwd=T,stdout=log,stderr=subprocess.STDOUT)
files=sources+['design.svg','curves.json','design.png','scene.blend']
rows=[{'path':str((F/n).relative_to(Q)),'sha256':hashlib.sha256((F/n).read_bytes()).hexdigest()} for n in files]
(T/'result.json').write_text(json.dumps({'test':'Representative authored SVG source recolor; full original build, native reopen; production untouched','edited_color':'#538a78','files':rows},indent=2))
print('Isolated representative SVG edit/full rebuild/reopen complete')
