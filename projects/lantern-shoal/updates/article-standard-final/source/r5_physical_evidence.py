"""Current saved-native cleat, threshold and rail-return projected contacts."""
import bpy,json,math
from pathlib import Path
R=Path(__file__).resolve().parent;S=bpy.context.scene;S.frame_set(345)
def pts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def distance(point,poly):
 x,z=point;inside=False;best=1e9
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a.z>z)!=(b.z>z) and x<(b.x-a.x)*(z-a.z)/(b.z-a.z)+a.x:inside=not inside
  dx=b.x-a.x;dz=b.z-a.z;t=max(0,min(1,((x-a.x)*dx+(z-a.z)*dz)/(dx*dx+dz*dz or 1)))
  best=min(best,math.hypot(x-a.x-t*dx,z-a.z-t*dz))
 return 0 if inside else best
g=json.loads((R/'vector-geometry.json').read_text())['boat'];idx=[]
for i,s in enumerate(g['shapes']):
 xs=[p[0] for p in s['points']];ys=[p[1] for p in s['points']]
 if s['kind']=='surface' and min(xs)>=75 and max(xs)<=110 and min(ys)>190 and max(ys)<225:idx.append(i)
cleats=[o for o in bpy.data.objects if o.name.startswith('FERRY / moored hull and wheelhouse / vector') and o.get('svg_shape_index') in idx]
line=bpy.data.objects['taut mooring line to ship'];p=line.data.splines[0].points[-1].co;err=min(distance((p.x,p.z),pts(o)) for o in cleats)
threshold=next(o for o in bpy.data.objects if o.name.startswith('FERRY / moored opened boarding bay') and o.get('svg_id')=='boarding-landing')
plank=pts(bpy.data.objects['gangplank supported at both ends']);upper=[v for v in plank if v.x>123.4]
boarding=[distance((p.x,p.z),pts(threshold)) for p in upper]
returns=[o for o in bpy.data.objects if o.name.startswith('gangplank intentional bent rail return')]
assert len(returns)==2 and err<1e-4 and max(boarding)<.005
report={'native':str(R/'lantern-shoal.blend'),'frame':345,'mooring_cleat_surface_error_xz':err,'ramp_head_vertices':[[p.x,p.z] for p in upper],'current_threshold_name':threshold.name,'threshold_native_contour':[[p.x,p.z] for p in pts(threshold)],'ramp_head_to_current_threshold_errors_xz':boarding,'bent_rail_returns':[o.name for o in returns],'limits':'Actual saved contours measured in the X/Z illustration plane. Native shallow aperture and threshold, not a volumetric ferry engineering claim.'}
(R/'checks/r5/current-boarding-cleat-evidence.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));print('CURRENT_BOARDING_CLEAT_PASS')
