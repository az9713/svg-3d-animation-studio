import bpy,json,math
import numpy as np
from pathlib import Path
q=Path(__file__).resolve().parent;s=bpy.context.scene
limbs=[o for o in bpy.data.objects if o.name.startswith(('Articulated femur','Articulated tibia'))]
local={}
for o in limbs:
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh();local[o.name]=np.array([v.co[:] for v in m.vertices]);ev.to_mesh_clear()
rest={};worst=0
for n in range(575):
    f=1+n/2;s.frame_set(math.floor(f),subframe=f%1)
    for o in limbs:
        a=np.array(o.matrix_world);vs=local[o.name]@a[:3,:3].T+a[:3,3];L=float(np.linalg.norm(vs[:12].mean(0)-vs[-12:].mean(0)))
        if n==0:rest[o.name]=L
        worst=max(worst,abs(L-rest[o.name]))
result={'known_bad_native':'frozen r4 c7a2bf8e','samples':575,'same_instrument':'evaluated segment ring-center lengths','max_length_variation':worst,'rejected_by_current_1e-5_tolerance':worst>1e-5}
(q/'known-bad-length-control.json').write_text(json.dumps(result,indent=2));print(result);assert worst>1e-5
