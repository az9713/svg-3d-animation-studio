"""Retain original gates, then measure actual final SVG contact silhouettes.

This deliberately shallow illustration has projected contact, not 3D anatomy.
Never save this diagnostic session, which disables unmeasured sleeve modifiers.
"""
import bpy,json,math,hashlib,os
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import intersect_line_line_2d
R=Path(__file__).resolve().parent;D=R/'checks/r6';D.mkdir(parents=True,exist_ok=True);S=bpy.context.scene
for ob in bpy.data.objects:
 if 'continuous sleeve / vector' in ob.name:
  for modifier in ob.modifiers:modifier.show_viewport=False
# Execute historical numerical instruments without overwriting R5 evidence.
for name in ([] if os.environ.get('R6_CONTACT_ONLY')=='1' else ['inspect_scene.py','audit_r5_supports.py','r5_physical_evidence.py']):
 text=(R/name).read_text().replace("'checks/r5'","'checks/r6'").replace("'checks/r5/","'checks/r6/")
 exec(compile(text,str(R/name),'exec'))
def contour(o):
 points=[o.matrix_world@v.co for v in o.data.vertices]
 return [Vector((p.x,p.z)) for p in points]
def inside(p,poly):
 x,z=p;hit=False
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if (a.y>z)!=(b.y>z) and x<(b.x-a.x)*(z-a.y)/(b.y-a.y)+a.x:hit=not hit
 return hit
def overlap(a,b):
 return any(inside(v,b) for v in a) or any(inside(v,a) for v in b) or any(intersect_line_line_2d(p,q,r,t) is not None for p,q in zip(a,a[1:]+a[:1]) for r,t in zip(b,b[1:]+b[:1]))
hand=next(o for o in bpy.data.objects if o.name.startswith('DAD / reunion near sculpted hand') and o.get('svg_id')=='embrace-turned-palm-and-grouped-fingers' and o.get('svg_kind')=='surface')
coat=next(o for o in bpy.data.objects if o.name.startswith('BOY / reunion coat') and o.get('svg_kind')=='surface')
samples=[]
for k in range(2*326,2*384+1):
 f=k/2;S.frame_set(int(f),subframe=f%1);h=contour(hand);c=contour(coat)
 samples.append(dict(frame=f,actual_hand_coat_projected_overlap=overlap(h,c)))
S.frame_set(345);valid=overlap(contour(hand),contour(coat));bad=overlap([v+Vector((1.2,0)) for v in contour(hand)],contour(coat))
# Edge-crossing and containment controls for the projected instrument.
outer=[Vector(p) for p in [(0,0),(2,0),(2,2),(0,2)]]
contained=[Vector(p) for p in [(.2,.2),(.4,.2),(.4,.4),(.2,.4)]]
cross_a=[Vector(p) for p in [(-2,-.1),(2,-.1),(2,.1),(-2,.1)]];cross_b=[Vector(p) for p in [(-.1,-2),(.1,-2),(.1,2),(-.1,2)]]
controls=dict(valid_contact=valid,translated_hand_rejected=not bad,containment_detected=overlap(outer,contained),edge_crossing_without_contained_vertices_detected=overlap(cross_a,cross_b),separation_rejected=not overlap(outer,[v+Vector((5,0)) for v in contained]))
# Exact stair cheek/landing intersection is measured from the native SVG relief.
harbor='shaped painted shoreline.004'
cheek=next(o for o in bpy.data.objects if o.parent==bpy.data.objects[harbor] and o.get('svg_id')=='stair-seated-cheek-stringer' and o.get('svg_kind')=='surface')
landing=next(o for o in bpy.data.objects if o.parent==bpy.data.objects[harbor] and o.get('svg_id')=='stair-bottom-landing-bearing' and o.get('svg_kind')=='surface')
seat=overlap(contour(cheek),contour(landing))
seat_bad=overlap([v+Vector((0,-1)) for v in contour(cheek)],contour(landing))
controls['stair_landing_contact']=seat;controls['detached_stair_rejected']=not seat_bad
report=dict(native_sha256=hashlib.sha256((R/'lantern-shoal.blend').read_bytes()).hexdigest(),sampling='117 settled embrace integer/half frames326..384',samples=samples,controls=controls,failures=[x for x in samples if not x['actual_hand_coat_projected_overlap']],scope='Actual native outer hand/coat and stair cheek/landing silhouettes in X/Z, suitable only for the authored shallow cut-paper medium. No 3D hand grasp, soft-tissue anatomy, continuous-time or whole-scene collision certification.')
report['bounded_checks_passed']=not report['failures'] and all(controls.values())
(D/'r6-contact-controls.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'}))
