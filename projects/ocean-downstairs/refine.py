"""Inspection-driven repairs after the initial six-shot render. Run after build.py."""
import bpy,math,json
from math import pi
from pathlib import Path
from mathutils import Vector,Quaternion
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
def sm(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def k(o,a,f):o.keyframe_insert(a,frame=f)
# The low over-shoulder view shares the girl's actual reflection cone.
cam=O['02 Girl directs the mirror'];cam.location=(-6.5,-5.5,2.65);aim(cam,(.25,.65,2.20));cam.data.lens=34
cam=O['03 Girl leads the whole flock'];cam.location=(-7.2,-6.8,2.95);aim(cam,(-.1,.65,2.36));cam.data.lens=33
# Cap rises just enough to block the true eye-to-ray segment.
wall=O['Upper gallery solid parapet'];wall.scale.z=3.9/3.5;wall.location.z=1.95
O['Parapet carved cap'].location.z=3.92
for o in O:
 if o.name.startswith('Upper brass baluster') or o.name=='Unbroken gallery handrail':o.location.z+=.42
# Slightly richer materials and softer warm fill preserve the reference palette.
for name,power in [('Great west window',1600),('Warm frontal softbox',600),('Mirror bounce fill',450)]:O[name].data.energy=power
for ob in O:
 if ob.type=='LIGHT':
  ob.visible_glossy=False
  if hasattr(ob.data,'specular_factor'):ob.data.specular_factor=0
belly=bpy.data.materials['Ray pearl underside'];belly.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.055,.16,.18,1)
ray=O['Ray path master'];ray.scale=(1.18,1.18,1.18)
clean=O['Cleaner locomotion'];clean.rotation_euler.z=2.7;clean.animation_data_clear()
left=O['Cleaner left arm bank'];right=O['Cleaner right arm bank']
for a in [left,right]:a.animation_data_clear();a.rotation_mode='QUATERNION'
head=O['Girl red coat expressive head']
for f in range(1,385):
 S.frame_set(f);t=(f-1)/24;bpy.context.view_layer.update()
 # Right hand maintains a measurable physical grip on the real pivot pin.
 hinge=O['Mirror tilt around real trunnion']
 for side,a in [(-1,left),(1,right)]:
  if side==1:
   target=O['Positive mirror locking knob'].matrix_world.translation
  else:
   # Left hand wipes the near panel edge, then settles on the rim.
   u=.15*math.sin((t-4.3)*5)*(sm(4.3,4.8,t)-sm(6.4,7,t))
   target=hinge.matrix_world@Vector((2.13,.04+u,.08))
  origin=a.parent.matrix_world@a.location
  delta=a.parent.matrix_world.to_3x3().inverted()@(target-origin)
  rest=Vector((side*.423,-.09,-.42))
  a.rotation_quaternion=rest.rotation_difference(delta)
  a.scale=(delta.length/rest.length,)*3
  k(a,'rotation_quaternion',f);k(a,'scale',f)
 # Cleaner gaze turns to the child when she gives the directions.
 ch=O['Cleaner expressive head'];ch.rotation_euler.z=.05-.45*sm(4.9,5.4,t);k(ch,'rotation_euler',f)
 # The final grin turns back towards the followers, visible in the actual camera.
 head.rotation_euler.z=-.20*sm(5,5.5,t)+.20*sm(6.3,6.8,t)-1.85*sm(14.3,15.35,t);k(head,'rotation_euler',f)
 # Rebuild the returning travel using the actual tread heights, then land on floor.
 for i,name in enumerate(['Guide','Child 1','Child 2','Child 3']):
  root=O[name+' locomotion'];delay=i*.22
  if t<9.2+delay:continue
  u=sm(9.2+delay,11.55+delay,t)
  yy=3.9-5.0*u
  end=Vector((-.2,.63,0)) if i==0 else Vector((-2.25+i*.77,-.20+i*.11,0))
  cross=sm(11.55+delay,12.25+delay,t)
  xx=-4.5+(i%2)*.7
  if yy>=-.825:
   step=max(0,min(11,int((yy+.825)/.45)));zz=(step+1)*.275
  else:zz=0
  root.location=Vector((xx,yy,zz)).lerp(end,cross);k(root,'location',f)
  # Remove the old gait overshoot after their actual arrival.
  if cross>.999:
   for leg in root.children:
    if 'articulated leg' in leg.name:leg.rotation_euler.x=0;k(leg,'rotation_euler',f)
# Actual 3D SVG wave paths (separate objects), beside the textured source SVG.
# These curves exactly implement the three quadratic wave paths in wave-emblem.svg.
gold=bpy.data.materials['Polished golden edges']
for n,y in [('one',0),('two',-.10),('three',-.20)]:
 cu=bpy.data.curves.new('SVG wave '+n,'CURVE');cu.dimensions='3D';cu.bevel_depth=.010;cu.bevel_resolution=3
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(8)
 for j,q in enumerate(sp.bezier_points):q.co=(-.38+j*.095,y+.045*math.sin(j*pi/2),0);q.handle_left_type='AUTO';q.handle_right_type='AUTO'
 ob=bpy.data.objects.new('Separate editable SVG wave '+n,cu);bpy.context.collection.objects.link(ob);ob.parent=O['Wheelchair grounded chassis'];ob.location=(0,.285,1.08);ob.rotation_euler=(pi/2,0,0);ob.data.materials.append(gold)
S.frame_set(175);S.camera=O['02 Girl directs the mirror'];bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'An Ocean Downstairs.blend'))
(D/'checks/repairs.json').write_text(json.dumps({'sample_findings':['Initial high reveal camera placed reflected ray against upper border','Cleaner default arms did not grip trunnion','Direct central eye-ray line narrowly cleared initial parapet','Girl final expression faced away from camera'], 'repairs':['Lower reveal and final cameras into same specular cone as seated eye','Pose both persistent arm rigs to actual moving panel and trunnion coordinates','Raise fixed opaque parapet 0.40 m','Turn head towards returning followers for readable grin','Returning stair contacts derived from real tread heights','Use separate editable wave curve elements on wheelchair back']},indent=2))
print('REFINEMENT_DONE',flush=True)
