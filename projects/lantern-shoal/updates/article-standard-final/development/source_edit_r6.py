"""Representative real SVG edit -> original source rebuild -> saved-native reopen."""
from pathlib import Path
import shutil,subprocess,hashlib,json
R=Path(__file__).resolve().parent;D=R/'checks/r6';C=D/'source-edit-control';C.mkdir(exist_ok=True)
for name in ['make_assets.py','r3_assets.py','r4_assets.py','r5_assets.py','r6_assets.py','r3_vector_geometry.py','build_scene.py','rebuild_r6.py','probe_r6.py']:
 shutil.copy2(R/name,C/name)
for folder in ['svg','textures']:
 (C/folder).mkdir(exist_ok=True)
 for p in (R/folder).iterdir():
  if p.is_file():shutil.copy2(p,C/folder/p.name)
svg=C/'svg/dad-embrace-hand.svg';text=svg.read_text();edited=text.replace('M155 42 L191 42','M152 42 L195 42',1);assert text!=edited;svg.write_text(edited)
with (D/'source-edit-rebuild.log').open('w') as log:
 subprocess.run(['python',str(C/'rebuild_r6.py'),'--from-svg'],stdout=log,stderr=subprocess.STDOUT,check=True)
 subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe','--factory-startup','-b',str(C/'lantern-shoal.blend'),'--python-exit-code','1','-t','2','--python',str(C/'probe_r6.py'),'--',str(D/'source-edit-reopened.json')],stdout=log,stderr=subprocess.STDOUT,check=True)
base=json.loads((D/'native-binding.json').read_text());other=json.loads((D/'source-edit-reopened.json').read_text())
receipt=dict(original_native_sha256=base['native_sha256'],control_native_sha256=other['native_sha256'],original_svg_sha256=base['hand_svg_sha256'],control_svg_sha256=other['hand_svg_sha256'],original_hand_mesh_sha256=base['hand_mesh_sha256'],control_hand_mesh_sha256=other['hand_mesh_sha256'],geometry_changed=base['hand_mesh_sha256']!=other['hand_mesh_sha256'],original_native_unchanged=hashlib.sha256((R/'lantern-shoal.blend').read_bytes()).hexdigest()==base['native_sha256'],scope='One isolated representative SVG wrist contour edit consumed by the original full source build and measured again after reopen. No production art change.')
assert receipt['geometry_changed'] and receipt['original_native_unchanged'];(D/'source-edit-control.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
