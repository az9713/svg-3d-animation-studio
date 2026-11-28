"""Sample the baked rig against the inner/outer wall cross-section in jar coordinates."""
from pathlib import Path
import bpy,numpy as np,math,json,os
D=Path(__file__).resolve().parent
s=bpy.context.scene;root=bpy.data.objects['Beetle • body rig'];pivot=bpy.data.objects['Jar • grounded far-rim pivot']
cub=[o for o in root.children_recursive if o.type=='MESH' and not o.hide_render]
v={}
for o in cub:
 a=np.zeros(3*len(o.data.vertices),np.float32);o.data.vertices.foreach_get('co',a);v[o]=a.reshape(-1,3)
outer=np.array([(0,2.48),(.026,2.51),(.064,2.525),(.104,2.516),(.132,2.479),(.16,2.451),(.19,2.48),(.218,2.48),(.242,2.451),(.27,2.435),(3.1,2.435)])
inner=np.array([(0,2.42),(.056,2.405),(.13,2.402),(.28,2.4),(3.1,2.4)])
step=float(os.getenv('DAY_AUDIT_STEP','.5'));hits=[];ground=[];near={40:[100,''],286:[100,'']};worst={}
for f in np.arange(1,360.0001,step):
 s.frame_set(int(f),subframe=float(f%1));W=np.array(pivot.matrix_world.inverted());R=W[:3,:3]
 for o in cub:
  wt=np.array(o.matrix_world);world=v[o]@wt[:3,:3].T+wt[:3,3];mc=world.min(axis=0);mx=world.max(axis=0)
  if mc[2]<-.002:ground.append((round(float(f),3),o.name,round(float(-mc[2]),5)))
  if mx[0]<-.60 or mc[0]>.38:continue
  pt=world@R.T+W[:3,3];z=pt[:,2];rho=np.hypot(pt[:,0]-2.5,pt[:,1]);rin=np.interp(z,inner[:,0],inner[:,1]);rout=np.interp(z,outer[:,0],outer[:,1]);inside=rho-rin;outside=rout-rho;pen=np.minimum(np.minimum(inside,outside),z)
  if int(f)==f and int(f) in near and o.name.startswith(('Mandible','Head capsule','Black compound')):
   gap=float((-inside if int(f)==40 else -outside).min())
   if gap<near[int(f)][0]:near[int(f)]=[gap,o.name]
  if pen.max()>.001:
   val=round(float(pen.max()),5);hits.append((round(float(f),3),o.name,val))
   if val>worst.get(o.name,[0])[0]:worst[o.name]=[val,round(float(f),3)]
rec={'units':'scene units, 1 unit = 10 mm','sample_interval_frames':step,'evaluations':len(np.arange(1,360.0001,step)),'wall_hits':len(hits),'worst_by_part':worst,'ground_hits':len(ground),'worst_ground':sorted(ground,key=lambda r:-r[2])[:5],'contact_clearance':near,'wall_first_last':([hits[0],hits[-1]] if hits else [])}
(D/'geometry-check.json').write_text(json.dumps(rec,indent=2));print(json.dumps(rec),flush=True)

