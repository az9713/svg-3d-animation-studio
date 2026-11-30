"""Extra measurements from the reopened native; these do not certify visual quality."""
from pathlib import Path
import bpy,json,math
from mathutils import Vector
R=Path(__file__).resolve().parent;S=bpy.context.scene
S.frame_set(345)
def worldverts(o):return [o.matrix_world@v.co for v in o.data.vertices]
def bounds(ob):
 v=worldverts(ob);return [min(p.x for p in v),max(p.x for p in v),min(p.z for p in v),max(p.z for p in v)]
def inside_distance(point,poly):
 x,z=point;inside=False;best=1e9
 for a,b in zip(poly,poly[1:]+poly[:1]):
  ax,az=a.x,a.z;bx,bz=b.x,b.z
  if (az>z)!=(bz>z) and x<(bx-ax)*(z-az)/(bz-az)+ax:inside=not inside
  dx=bx-ax;dz=bz-az;t=max(0,min(1,((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz or 1)))
  best=min(best,math.hypot(x-ax-t*dx,z-az-t*dz))
 return 0 if inside else best
boat=bpy.data.objects['FERRY / moored'];line=bpy.data.objects['taut mooring line to ship'];end=line.data.splines[0].points[-1].co
geometry=json.loads((R/'vector-geometry.json').read_text())['boat']
cleatidx=[];sillidx=[]
for i,s in enumerate(geometry['shapes']):
 if s['kind']!='surface':continue
 xs=[p[0] for p in s['points']];ys=[p[1] for p in s['points']]
 if min(xs)>=75 and max(xs)<=110 and min(ys)>190 and max(ys)<225:cleatidx.append(i)
 if min(xs)>=390 and max(xs)<=432 and max(ys)>220:sillidx.append(i)
objects=[o for o in bpy.data.objects if o.name.startswith('FERRY / moored hull and wheelhouse / vector')]
cleats=[o for o in objects if o.get('svg_shape_index') in cleatidx]
doors=[o for o in objects if o.get('svg_shape_index') in sillidx]
rope_error=min(inside_distance((end.x,end.z),worldverts(o)) for o in cleats)
plank=bpy.data.objects['gangplank supported at both ends'];vertices=worldverts(plank);upper=max(vertices,key=lambda p:p.z)
door_error=min(inside_distance((upper.x,upper.z),worldverts(o)) for o in doors)
samples=[]
for f in [1,145,283,290,309,317,326,345,378,384]:
 S.frame_set(f)
 row={'frame':f,'joints':{}}
 for who in ['DAD / reunion','BOY / reunion']:
  for side in ['far','near']:
   upper=bpy.data.objects[who+' '+side+' upper sleeve / vector 000 surface'];lower=bpy.data.objects[who+' '+side+' forearm cuff hand / vector 000 surface']
   a=worldverts(upper);b=worldverts(lower)
   row['joints'][who+' '+side]={'min_contour_vertex_distance_xz':min(math.hypot(x.x-y.x,x.z-y.z) for x in a for y in b),'native_parent':lower.parent.parent.name,'upper_parent':upper.parent.parent.name}
 samples.append(row)
report={'measured_from_saved_native':str(R/'lantern-shoal.blend'),'moored_cleat_native_bounds':[bounds(o) for o in cleats],'rope_endpoint':[end.x,end.z],'rope_endpoint_distance_from_cleat_surface_xz':rope_error,'boarding_upper_vertex':[max(vertices,key=lambda p:p.z).x,max(vertices,key=lambda p:p.z).z],'door_native_bounds':[bounds(o) for o in doors],'boarding_distance_from_door_sill_surface_xz':door_error,'joint_samples':samples,'limits':'Projected X/Z contacts in deliberately shallow native relief. Vertex-pair separation is a regression observation, not an anatomy or visual-acceptance verdict.'}
assert rope_error<.075 and door_error<.075
(R/'checks'/'r3'/'physical-contact-evidence.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='joint_samples'},indent=2))
