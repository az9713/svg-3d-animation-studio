"""Copy exact original sources, edit SVG apron, rebuild and reopen the result."""
from pathlib import Path
import hashlib,json,shutil,subprocess
D=Path(__file__).resolve().parents[1];ROOT=D.parent
base=D/'checks'/'final-r3';stage=base/'source-edit-control';film=stage/D.name
(film/'source-r3').mkdir(parents=True,exist_ok=True);(stage/'tools').mkdir(exist_ok=True);(film/'audio').mkdir(exist_ok=True)
for name in ['build.py','ice.py']:shutil.copy2(ROOT/'tools'/name,stage/'tools'/name)
for name in ['final_geometry.py','rebuild.py','native_probe.py']:shutil.copy2(D/'source-r3'/name,film/'source-r3'/name)
shutil.copy2(D/'audio'/'mix.wav',film/'audio'/'mix.wav')
svg=(D/'design.svg').read_text();changed=svg.replace('M 50 15 C 62 12','M 53 15 C 64 12',1);assert changed!=svg
(film/'design.svg').write_text(changed)
blender=r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
with (base/'source-edit-rebuild.log').open('w') as log:
 subprocess.run(['python',str(film/'source-r3'/'rebuild.py')],stdout=log,stderr=subprocess.STDOUT,check=True)
 subprocess.run([blender,'--factory-startup','-b',str(film/'scene.blend'),'--python-exit-code','1','-t','2','--python',str(film/'source-r3'/'native_probe.py'),'--',str(base/'source-edit-reopened.json')],stdout=log,stderr=subprocess.STDOUT,check=True)
original=json.loads((base/'native-binding.json').read_text());edited=json.loads((base/'source-edit-reopened.json').read_text())
res=dict(original_native_sha256=original['native_sha256'],control_native_sha256=edited['native_sha256'],original_svg_sha256=original['svg_sha256'],control_svg_sha256=edited['svg_sha256'],original_apron_mesh_sha256=original['apron_mesh_sha256'],control_apron_mesh_sha256=edited['apron_mesh_sha256'],geometry_changed=edited['apron_mesh_sha256']!=original['apron_mesh_sha256'],original_native_unchanged=hashlib.sha256((D/'scene.blend').read_bytes()).hexdigest()==original['native_sha256'],scope='Representative SVG geometry edit, original full rebuild and saved-native reopen. Separate control copy; no film-art revision.')
assert res['geometry_changed'] and res['original_native_unchanged'];(base/'source-edit-control.json').write_text(json.dumps(res,indent=2));print(json.dumps(res))
