import bpy,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;settings=[]
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.name.endswith(('shoulder elbow anatomy','pelvis articulated legs')):
  mod=ob.modifiers.new('Experimental joint soft tissue accommodation','CORRECTIVE_SMOOTH');mod.factor=1;mod.iterations=10;mod.smooth_type='LENGTH_WEIGHTED';mod.use_pin_boundary=True
  bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_move_up(modifier=mod.name);settings.append({'object':ob.name,'type':mod.type,'factor':mod.factor,'iterations':mod.iterations,'rest_source':mod.rest_source})
folder=D/'checks/r5-experiments';folder.mkdir(exist_ok=True);native=folder/'corrective-skin.blend';bpy.ops.wm.save_as_mainfile(filepath=str(native));(folder/'corrective-skin-receipt.json').write_text(json.dumps({'native_sha256':hashlib.sha256(native.read_bytes()).hexdigest(),'source_native_sha256':hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),'settings':settings,'status':'EXPERIMENT - not adopted or accepted'},indent=2))
source=(D/'scripts/locate_self_contact_r5.py').read_text().replace("D/'checks/r5-located-body-self-contact.json'","D/'checks/r5-experiments/corrective-self-contact.json'")
exec(compile(source,str(D/'scripts/locate_self_contact_r5.py'),'exec'))
