"""Fixed-length two-link arms, independent wrists; used by existing model passes."""
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
O=bpy.data.objects
_surfaces={};_previous_rotations={}

def surface(ob,point,radial):
 if ob.name not in _surfaces:
  e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
  _surfaces[ob.name]=BVHTree.FromPolygons([v.co.copy() for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear()
 inv=ob.matrix_world.inverted();p,n,_,_= _surfaces[ob.name].ray_cast(inv@(point+radial), (inv.to_3x3()@(-radial)).normalized())
 assert p is not None,ob.name
 return ob.matrix_world@p,(inv.to_3x3().transposed()@n).normalized()

def frame(first,second):
 x=first.normalized();y=(second-x*second.dot(x)).normalized();z=x.cross(y).normalized()
 return Matrix((x,y,z)).transposed()

def palm_orientation(radial,axis):
 y=radial.normalized();z=(axis-y*axis.dot(y)).normalized()
 if z.length<.01:z=Vector((0,0,1))
 x=y.cross(z).normalized();z=x.cross(y).normalized()
 return Matrix((x,y,z)).transposed().to_quaternion()

def solve(name,side,center,orientation,key,f):
 suffix='left' if side<0 else 'right';arm=O[name+' '+suffix+' arm bank'];elbow=O[name+' elbow '+suffix];wrist=O[name+' wrist '+suffix]
 palm=next(o for o in wrist.children if o.name.startswith(name+' hand'))
 parent=arm.parent.matrix_world;size=parent.to_scale().x
 upper=elbow.location.copy();lower=wrist.location.copy();l1=upper.length;l2=lower.length
 radial=orientation@Vector((0,1,0));normal=parent.to_quaternion().inverted()@radial
 for iteration in range(9):
  target=parent.inverted()@(center-orientation@(palm.location*size));origin=arm.location.copy();d=target-origin;distance=d.length
  assert abs(l1-l2)+.0001<distance<l1+l2-.0001,(name,side,f,distance,l1+l2)
  direction=d.normalized();pole=Vector((side*1.0,0,-.15)) if name=='Cleaner' and side>0 else Vector((side*.30,0,-1));bend=(pole-direction*pole.dot(direction)).normalized()
  x=(l1*l1-l2*l2+distance*distance)/(2*distance);h=math.sqrt(max(0,l1*l1-x*x))
  # Select the reachable elbow-circle point whose distal forearm is tangent
  # to the contact plane. This leaves the wrist near neutral while the palm
  # rests on the real prop surface; no link is stretched to satisfy a marker.
  np=normal-direction*normal.dot(direction)
  if np.length>.00001 and h>.00001 and not (name=='Cleaner' and side>0):
   ratio=max(-1,min(1,(d-direction*x).dot(normal)/(h*np.length)));nn=np.normalized();tt=direction.cross(nn).normalized()
   if tt.dot(bend)<0:tt=-tt
   bend=nn*ratio+tt*math.sqrt(max(0,1-ratio*ratio))
  e=direction*x+bend*h
  forearm_world=parent.to_quaternion()@(d-e)
  if iteration<8 and name!='Guide':orientation=palm_orientation(radial,-forearm_world)
 q1=(frame(e,d-e)@frame(upper,lower).inverted()).to_quaternion();q2=lower.rotation_difference(q1.inverted()@(d-e))
 arm.rotation_mode='QUATERNION';elbow.rotation_mode='QUATERNION';wrist.rotation_mode='QUATERNION'
 arm.rotation_quaternion=q1;elbow.rotation_quaternion=q2;wrist.rotation_quaternion=(parent.to_quaternion()@q1@q2).inverted()@orientation
 for ob in [arm,elbow,wrist]:
  previous=_previous_rotations.get(ob.name)
  if previous is not None and previous.dot(ob.rotation_quaternion)<0:ob.rotation_quaternion.negate()
  _previous_rotations[ob.name]=ob.rotation_quaternion.copy()
  ob.scale=(1,1,1);key(ob,'rotation_quaternion',f);key(ob,'scale',f)

def guide_pose(key,f,virtual):
 root=O['Guide locomotion'];size=root.scale.x
 front=(root.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();radial=(root.matrix_world.to_3x3()@Vector((1,0,0))).normalized();point=virtual@Vector((0,0,.12));center=point
 # Vertical staff, with the palm channel aligned downward and fingers upward.
 # This reachable high carry keeps the forearm near vertical and the wrist neutral.
 solve('Guide',1,center,palm_orientation(radial,Vector((0,0,-1))),key,f)

def cleaner_pose(side,target,key,f):
 arm=O['Cleaner '+('left' if side<0 else 'right')+' arm bank'];size=O['Cleaner locomotion'].scale.x
 shoulder=arm.parent.matrix_world@arm.location
 if side<0:
  radial=Vector((0,0,1));center=target.copy()
 else:
  # Wiping palm rests on the actual front bronze upright face, rather than
  # reaching through the glass interior. The upright is .16m thick.
  hi=O['Mirror tilt around real trunnion'];radial=(hi.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
  t=(f-1)/24
  sm=lambda a,b:max(0,min(1,(t-a)/(b-a)))**2*(3-2*max(0,min(1,(t-a)/(b-a))))
  stroke=.08*math.sin((t-4.3)*5)*(sm(4.3,4.8)-sm(6.4,7.0))
  target=hi.matrix_world@Vector((2.27,-.12+stroke,.017));upright=next(o for o in hi.children if o.name.startswith('Mirror bronze upright') and o.location.x>0);target,radial=surface(upright,target,radial);center=target+radial*(.047*size)
 solve('Cleaner',side,center,palm_orientation(radial,Vector((0,0,1))),key,f)

def free_arm_pose(name,side,finalx,finaly,walking,t,key,f):
 suffix='left' if side<0 else 'right';arm=O[name+' '+suffix+' arm bank'];elbow=O[name+' elbow '+suffix];wrist=O[name+' wrist '+suffix]
 upper=elbow.location.copy();lower=wrist.location.copy();dy=.025*math.sin(t*9+side*math.pi)
 u=Vector((side*.040,dy,-math.sqrt(upper.length_squared-.040**2-dy**2)))
 d=Vector((-side*.060,-.190,math.sqrt(lower.length_squared-.060**2-.190**2)))
 qa=(frame(u,d)@frame(upper,lower).inverted()).to_quaternion();qe=lower.rotation_difference(qa.inverted()@d);qh=palm_orientation(Vector((side,0,0)),-d);qw=(qa@qe).inverted()@qh
 end=Euler((finalx,finaly,0)).to_quaternion();identity=Quaternion()
 for ob,q in [(arm,qa.slerp(end,1-walking)),(elbow,qe.slerp(identity,1-walking)),(wrist,qw.slerp(identity,1-walking))]:
  ob.rotation_mode='QUATERNION';previous=_previous_rotations.get(ob.name)
  if previous is not None and previous.dot(q)<0:q=-q
  ob.rotation_quaternion=q;_previous_rotations[ob.name]=q.copy();key(ob,'rotation_quaternion',f)

def configure_knob_grip():
 """Construct one fixed rest-template side notch for the real stem/bearing.

 Called once at construction frame1, never evaluated as a live Boolean or
 per-frame collision eraser. The held knob is static; this skin shape stays
 fixed through the film. The complete assembly is independently tested later.
 """
 wrist=O['Cleaner wrist left'];hand=next(o for o in wrist.children if o.name.startswith('Cleaner hand'))
 h=O['Mirror fixed bronze pedestal'].matrix_world.to_3x3().col[0].normalized();axis=(hand.matrix_world.to_3x3().inverted()@(-h)).normalized();theta0=math.atan2(axis.z,axis.x)
 closed=hand.data.shape_keys.key_blocks[0];opened=hand.data.shape_keys.key_blocks['Open grip']
 for v,c,o in zip(hand.data.vertices,closed.data,opened.data):
  p=v.co.copy();r=p.length;theta=math.atan2(p.z,p.x);phi=math.acos(max(-1,min(1,p.y/r)));delta=math.atan2(math.sin(theta-theta0),math.cos(theta-theta0));cs=math.cos(delta)
  limit=math.radians(112)
  if abs(delta)<math.pi/2:limit=math.radians(31+81*math.sin(abs(delta))**5)
  newphi=phi*limit/math.radians(112);co=Vector((r*math.sin(newphi)*math.cos(theta),r*math.cos(newphi),r*math.sin(newphi)*math.sin(theta)));v.co=co;c.co=co
  op=phi*min(math.radians(50),limit)/math.radians(112);o.co=(r*math.sin(op)*math.cos(theta),r*math.cos(op),r*math.sin(op)*math.sin(theta))
 hand.data.update();hand['construction_rest_stem_axis_local']=list(axis);hand['construction_notch_cosine_bound']=.56;hand['construction_notch_is_fixed_in_all_delivery_frames']=True
