"""Open the extracted receipt scene with no external WAV, and persist a native edit."""
import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1];s=bpy.context.scene
sounds=list(bpy.data.sounds)
report={'opened_archive_scene':True,'sound_external_files_exist':[Path(bpy.path.abspath(a.filepath)).is_file() for a in sounds],'packed_sound_count':sum(bool(a.packed_file) for a in sounds),'external_image_dependencies':[a.filepath for a in bpy.data.images if a.source=='FILE' and not a.packed_file],'svg_letter_curves':sum(a.type=='CURVE' and '.svg letter-' in a.name for a in bpy.data.objects)}
assert report['packed_sound_count']==1 and report['sound_external_files_exist']==[False] and not report['external_image_dependencies']
m=bpy.data.materials['Petrol knit cap'];node=m.node_tree.nodes['Principled BSDF'];node.inputs['Base Color'].default_value=(.20,.11,.34,1)
test=D/'qa'/'portable-edit-check.blend';bpy.ops.wm.save_as_mainfile(filepath=str(test));bpy.ops.wm.open_mainfile(filepath=str(test))
color=list(bpy.data.materials['Petrol knit cap'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)
report['native_material_edit_persisted']=max(abs(a-b) for a,b in zip(color,[.20,.11,.34,1]))<1e-6
report['passed']=report['native_material_edit_persisted'] and report['svg_letter_curves']==14
(D/'qa'/'portability-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['passed']
