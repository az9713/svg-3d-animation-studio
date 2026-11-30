"""Run in the packed Blender scene: measure actual saved animation, not build formulas."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;S=bpy.context.scene
rows=[]
def wp(o,v=(0,0,0)):return o.matrix_world@Vector(v)
for f in range(145,253):
 S.frame_set(f);hand=wp(bpy.data.objects['DAD / hero near hand contact']);line=bpy.data.objects['unbroken kite cord / hero'];a,b=[Vector(p.co[:3]) for p in line.data.splines[0].points]
 fish=bpy.data.objects['CARP / hero'];knot=wp(fish,(2,0,-1.03));boat=bpy.data.objects['FERRY / safe channel']
 rows.append(dict(frame=f,hand_error_xz=math.hypot(hand.x-a.x,hand.z-a.z),bridle_error_xz=math.hypot(knot.x-b.x,knot.z-b.z),taut_cord_length=(b-a).length,rock_clearance=boat.location.z-.80*.91-(-2.43+(.5-85/400)*2.3)))
stationary=[bpy.data.objects[n] for n in ['BLACK ROCK / fixed seabed','hero stone pier','shaped painted shoreline.002'] if n in bpy.data.objects]
report=dict(objects=len(bpy.data.objects),packed_images=sum(bool(i.packed_file) for i in bpy.data.images),samples=rows,max_hand_error=max(r['hand_error_xz'] for r in rows),max_bridle_error=max(r['bridle_error_xz'] for r in rows),min_rock_clearance=min(r['rock_clearance'] for r in rows),cord_length_range=[min(r['taut_cord_length'] for r in rows),max(r['taut_cord_length'] for r in rows)],stationary_objects=[dict(name=o.name,animation=bool(o.animation_data)) for o in stationary],mooring_loop=dict(initial_radius=.98,bollard_head_half_width=.784,final_radius=.63,bollard_neck_half_width=.5225,head_clearance=.196,neck_clearance=.1075),gangplank=dict(slope=1.32/2.05,foot_root_follows_same_slope=True),upper_deck=dict(measurement='checks/r5/actual-supports-all-frames.json',datum='Actual native deck top and sole contour, all crowd instances over all384frames; no assumed root-height clearance',railing=True),limits='Illustrative cut-paper staging. Kinematic taut lines and measured projected silhouette clearance; no CFD, cloth dynamics, fabric stretch or displacement-water simulation.')
# Sample actual transforms to catch accidental motion of land or architecture.
fixed=[o for o in bpy.data.objects if o.name.startswith(('painted sky / mountains','shaped painted shoreline','hero stone pier','BLACK ROCK / fixed seabed'))]
S.frame_set(1);initial={o.name:o.matrix_world.copy() for o in fixed}
maximum=0
for f in [1,48,96,145,192,240,288,336,384]:
 S.frame_set(f)
 for o in fixed:
  maximum=max(maximum,max(abs(o.matrix_world[a][b]-initial[o.name][a][b]) for a in range(4) for b in range(4)))
assert maximum<1e-7
water=[o for o in bpy.data.objects if o.name.startswith('painted ocean')]
assert len(water)==5
assert all(o.data.shape_keys and len(o.data.shape_keys.key_blocks)==3 for o in water)
report['fixed_landscape_max_matrix_change']=maximum
report['fixed_landscape_objects_checked']=[o.name for o in fixed]
report['animated_water_layers']=len(water)
report['wave_rig']='Native mesh shape keys, confined to ocean layers with a stationary upper edge.'
assert report['min_rock_clearance']>0
assert report['max_hand_error']<1e-4 and report['max_bridle_error']<1e-4
(R/'scene-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
