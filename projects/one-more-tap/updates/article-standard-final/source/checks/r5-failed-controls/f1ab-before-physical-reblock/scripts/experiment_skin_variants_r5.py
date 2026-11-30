import bpy,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parents[1];root_native=D/'One More Tap.blend';folder=D/'checks/r5-experiments';folder.mkdir(exist_ok=True)
for variant in ['linear-skin','bendy6-skin','bendy6-corrective']:
 bpy.ops.wm.open_mainfile(filepath=str(root_native))
 for ob in bpy.data.objects:
  if ob.type=='ARMATURE' and ob.name.endswith('anatomical deformation') and 'bendy6' in variant:
   for bone in ob.data.bones:
    if bone.name!='body':bone.bbone_segments=6
  if ob.type=='MESH' and ob.name.endswith(('shoulder elbow anatomy','pelvis articulated legs')):
   for mod in ob.modifiers:
    if mod.type=='ARMATURE':mod.use_deform_preserve_volume=variant!='linear-skin'
   if variant=='bendy6-corrective':
    mod=ob.modifiers.new('Experimental bendy joint accommodation','CORRECTIVE_SMOOTH');mod.factor=1;mod.iterations=10;mod.smooth_type='LENGTH_WEIGHTED';mod.use_pin_boundary=True;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_move_up(modifier=mod.name)
 native=folder/(variant+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(native));(folder/(variant+'-receipt.json')).write_text(json.dumps({'native_sha256':hashlib.sha256(native.read_bytes()).hexdigest(),'source_native_sha256':hashlib.sha256(root_native.read_bytes()).hexdigest(),'variant':variant,'status':'EXPERIMENT - not adopted/accepted'},indent=2))
 source=(D/'scripts/locate_self_contact_r5.py').read_text().replace("D/'checks/r5-located-body-self-contact.json'",f"D/'checks/r5-experiments/{variant}-self-contact.json'");print('SKIN_VARIANT',variant,flush=True);exec(compile(source,str(D/'scripts/locate_self_contact_r5.py'),'exec'))
