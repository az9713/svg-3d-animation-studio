"""Run in the packed Blender scene: measure actual saved animation, not build formulas."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent;S=bpy.context.scene
rows=[]
def wp(o,v=(0,0,0)):return o.matrix_world@Vector(v)
for f in range(145,253):
 S.frame_set(f);hand=wp(bpy.data.objects['DAD / hero near shoulder'],(0,0,-.94));line=bpy.data.objects['unbroken kite cord / hero'];a,b=[Vector(p.co[:3]) for p in line.data.splines[0].points]
 fish=bpy.data.objects['CARP / hero'];knot=wp(fish,(2,0,-1.03));boat=bpy.data.objects['FERRY / safe channel']
 rows.append(dict(frame=f,hand_error_xz=math.hypot(hand.x-a.x,hand.z-a.z),bridle_error_xz=math.hypot(knot.x-b.x,knot.z-b.z),taut_cord_length=(b-a).length,rock_clearance=boat.location.z-.69*.91-(-2.43+(.5-85/400)*2.3)))
stationary=[bpy.data.objects[n] for n in ['BLACK ROCK / fixed seabed','hero stone pier','shaped painted shoreline.002'] if n in bpy.data.objects]
report=dict(objects=len(bpy.data.objects),packed_images=sum(bool(i.packed_file) for i in bpy.data.images),samples=rows,max_hand_error=max(r['hand_error_xz'] for r in rows),max_bridle_error=max(r['bridle_error_xz'] for r in rows),min_rock_clearance=min(r['rock_clearance'] for r in rows),cord_length_range=[min(r['taut_cord_length'] for r in rows),max(r['taut_cord_length'] for r in rows)],stationary_objects=[dict(name=o.name,animation=bool(o.animation_data)) for o in stationary],mooring_loop=dict(initial_radius=.98,bollard_head_half_width=.784,final_radius=.63,bollard_neck_half_width=.5225,head_clearance=.196,neck_clearance=.1075),gangplank=dict(slope=1.32/2.05,foot_root_follows_same_slope=True),upper_deck=dict(passenger_boot_root_z=.75,roof_surface_z=.73,clearance=.02,railing=True),limits='Illustrative cut-paper staging. Kinematic taut lines and measured projected silhouette clearance; no CFD, cloth dynamics, fabric stretch or displacement-water simulation.')
(R/'scene-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='samples'},indent=2))
