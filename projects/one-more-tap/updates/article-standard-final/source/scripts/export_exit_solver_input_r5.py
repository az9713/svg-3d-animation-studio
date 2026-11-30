import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene
for ob in bpy.data.objects:
 for m in ob.modifiers:
  if m.name=='Fitted opposing grip aperture':m.show_viewport=False
rows=[]
for half in range(592,701):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();root=bpy.data.objects['JO MASTER'];rig=bpy.data.objects['JO anatomical deformation'];feet=[]
 for side in [-1,1]:
  shoe=bpy.data.objects['JO tap shoe'+str(side)];p=shoe.matrix_world.translation;toe=shoe.matrix_world.to_3x3()@Vector((0,-1,0));yaw=math.atan2(toe.x,-toe.y);bottom=p.z-.10;support=None
  if abs(bottom)<.0001:support='deck'
  else:
   for top in [-2.265,-1.815,-1.365,-.915,-.465]:
    if abs(bottom-top)<.0001:support='rung@'+str(top)
  feet.append({'raw_side':side,'anatomical_side':'RIGHT' if side<0 else 'LEFT','position':list(p),'yaw':yaw,'hip_local':list(rig.pose.bones['thigh'+str(side)].head),'support':support})
 rows.append({'frame':f,'root':list(root.location),'root_yaw':root.rotation_euler.z,'feet':feet})
folder=D/'motion';folder.mkdir(exist_ok=True);(folder/'exit-input-r5.json').write_text(json.dumps({'source_native_sha256':hashlib.sha256((D/'One More Tap.blend').read_bytes()).hexdigest(),'leg_lengths_m':[.54,.54],'samples':rows,'handedness':'raw -1 RIGHT; raw +1 LEFT; front -Y; up +Z'},indent=2));print('EXIT_SOLVER_INPUT_OK',len(rows),flush=True)
