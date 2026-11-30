import bpy,json
from pathlib import Path
S=bpy.context.scene
out={}
for n in ('JO','ADA'):
 rig=bpy.data.objects[n+' anatomical deformation']
 out[n]={'bones':{b.name:{'length':b.length,'head':list(b.head_local),'tail':list(b.tail_local)} for b in rig.data.bones},'meshes':[o.name for o in bpy.data.objects if o.name.startswith(n+' ') and o.type=='MESH']}
print('R7_INPUT',json.dumps(out),flush=True)
