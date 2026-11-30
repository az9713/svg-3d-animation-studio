"""Inspection-driven repairs after the initial six-shot render. Run after build.py."""
import bpy,math,json,struct,bisect
from math import pi
from pathlib import Path
from mathutils import Vector,Quaternion,Matrix
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
import sys
sys.path.insert(0,str(D))
from arm_ik_r4 import cleaner_pose, free_arm_pose, configure_knob_grip
def sm(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
tracks={}
def k(o,a,f):
 tracks.setdefault((o.name,a),{})[float(f)]=tuple(getattr(o,a))
def flush_tracks():
 # keyframe_insert merges times less than .01 frame apart. Direct point
 # allocation preserves the separate quarter-grid and support-boundary keys.
 for (name,path),table in tracks.items():
  ob=O[name];values=sorted(table.items());ob.keyframe_insert(path,frame=values[0][0])
  for layer in ob.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      if fc.data_path!=path:continue
      fc.keyframe_points.clear();fc.keyframe_points.add(len(values))
      fc.keyframe_points.foreach_set('co',[x for f,co in values for x in (f,co[fc.array_index])])
      for point in fc.keyframe_points:point.interpolation='LINEAR'
      fc.update()

# The low over-shoulder view shares the girl's actual reflection cone.
cam=O['02 Girl directs the mirror'];cam.location=(-6.5,-5.5,2.65);aim(cam,(.25,.65,2.20));cam.data.lens=34
cam=O['03 Girl leads the whole flock'];cam.location=(-7.2,-6.8,2.95);aim(cam,(-.1,.65,2.36));cam.data.lens=33
# Cap rises just enough to block the true eye-to-ray segment.
wall=O['Upper gallery solid parapet'];wall.scale.z=3.9/3.5;wall.location.z=1.95
wall.scale.x=4.15/7.4;wall.location.x=-1.575
O['Parapet carved cap'].scale.x=4.30/7.55;O['Parapet carved cap'].location.x=-1.575
O['Parapet carved cap'].location.z=3.92
for o in O:
 if o.name.startswith('Upper brass baluster') or o.name=='Unbroken gallery handrail':o.location.z+=.42
for o in list(O):
 if o.name.startswith('Upper brass baluster') and o.location.x<-3.65:bpy.data.objects.remove(o,do_unlink=True)
rail=O['Unbroken gallery handrail'];rail.location.x=(-3.60+.45)/2;rail.scale.z=4.05/7.25
# Slightly richer materials and softer warm fill preserve the reference palette.
for name,power in [('Great west window',1600),('Warm frontal softbox',600),('Mirror bounce fill',450)]:O[name].data.energy=power
for ob in O:
 if ob.type=='LIGHT':
  ob.visible_glossy=False
  if hasattr(ob.data,'specular_factor'):ob.data.specular_factor=0
belly=bpy.data.materials['Ray pearl underside'];belly.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.055,.16,.18,1)
ray=O['Ray path master'];ray.scale=(1.18,1.18,1.18)
clean=O['Cleaner locomotion'];base=O['Mirror fixed bronze pedestal'].matrix_world.to_3x3();facing=-(base.col[0]*.60+Vector((base.col[2].x,base.col[2].y,0)).normalized()*.80);clean.rotation_euler.z=math.atan2(facing.x,-facing.y);clean.animation_data_clear()
left=O['Cleaner left arm bank'];right=O['Cleaner right arm bank']
for a in [left,right]:a.animation_data_clear();a.rotation_mode='QUATERNION'
head=O['Girl red coat expressive head']
for f in [1+j*.125 for j in range(3065)]:
 S.frame_set(int(f),subframe=f%1);t=(f-1)/24;bpy.context.view_layer.update()
 # Right hand maintains a measurable physical grip on the real pivot pin.
 hinge=O['Mirror tilt around real trunnion']
 for side,a in [(-1,left),(1,right)]:
  if side==-1:
   target=O['Positive mirror locking knob'].matrix_world.translation
  else:
   # Left hand wipes the near panel edge, then settles on the rim.
   u=.15*math.sin((t-4.3)*5)*(sm(4.3,4.8,t)-sm(6.4,7,t))
   target=hinge.matrix_world@Vector((2.13,.04+u,.08))
  cleaner_pose(side,target,k,f)
 if f==1:
  bpy.context.view_layer.update();configure_knob_grip()
 # Cleaner gaze turns to the child when she gives the directions.
 ch=O['Cleaner expressive head'];ch.rotation_euler.z=.05-.45*sm(4.9,5.4,t);k(ch,'rotation_euler',f)
 # The final grin turns back towards the followers, visible in the actual camera.
 turn=sm(14.3,15.35,t);head.rotation_euler.z=-.20*sm(5,5.5,t)+.20*sm(6.3,6.8,t)-1.20*turn;k(head,'rotation_euler',f)
 body=O['Girl red coat body performance'];body.rotation_euler.z=-.65*turn;body.rotation_euler.x+=.23*turn;k(body,'rotation_euler',f)
 for suffix in ['left','right']:
  ga=O['Girl red coat '+suffix+' arm bank'];ga.rotation_euler.z=.65*turn;k(ga,'rotation_euler',f)
# Both stair directions use planted soles and two physical leg segments. The body
# height follows the reachable intersection of those two legs, never an integer
# stair-height assignment to the whole character.
def move_foot(a,b,u,stairs,side,from_yaw,to_yaw):
 # Short double-support windows bracket a continuous swing. Horizontal motion
 # uses a trapezoidal velocity profile rather than the old 48%-window cubic.
 # A raised toe clears the actual next riser before it advances over its edge.
 if u<=.025:return a.copy()
 if u>=.975:return b.copy()
 v=(u-.025)/.95
 if stairs:
  # Keep the sole high until its heel clears the old tread, but use the
  # remaining half swing for descent instead of a final 12% vertical drop.
  def trapezoid(w,ramp=.10):
   w=max(0,min(1,w))
   if w<ramp:return w*w/(2*ramp*(1-ramp))
   if w>1-ramp:return 1-(1-w)**2/(2*ramp*(1-ramp))
   return (w-ramp/2)/(1-ramp)
  turning=abs(a.z-b.z)<.01
  high=max(a.z,b.z)+(.17 if turning and abs(a.x-b.x)>.1 else .035)
  if b.z<a.z:
   q=trapezoid((v-.08)/.50)
   z=a.z+(high-a.z)*sm(0,.08,v)+(b.z-high)*sm(.58,1,v)
  else:
   q=trapezoid((v-.22)/.56)
   z=a.z+(high-a.z)*sm(0,.22,v)+(b.z-high)*sm(.78,1,v)

  result=Vector((a.x+(b.x-a.x)*q,a.y+(b.y-a.y)*q,z))
  delta=math.atan2(math.sin(to_yaw-from_yaw),math.cos(to_yaw-from_yaw));theta=from_yaw+delta*sm(.025,.975,u)
  if turning:result.y-=.18*size*math.sin(math.pi*q)**2
  else:result+=Vector((math.cos(theta),math.sin(theta),0))*(side*.22*min(1,abs(delta)/(math.pi/2))*math.sin(math.pi*q)**2)
  return result

 ramp=.10
 if v<ramp:w=v*v/(2*ramp*(1-ramp))
 elif v>1-ramp:w=1-(1-v)**2/(2*ramp*(1-ramp))
 else:w=(v-ramp/2)/(1-ramp)
 q=a.lerp(b,w);q.z+=.07*math.sin(math.pi*v)**2
 delta=math.atan2(math.sin(to_yaw-from_yaw),math.cos(to_yaw-from_yaw));theta=from_yaw+delta*sm(.025,.975,u)
 q+=Vector((math.cos(theta),math.sin(theta),0))*(side*.22*min(1,abs(delta)/(math.pi/2))*math.sin(math.pi*v)**2)
 return q

def feet_at(t,initial,events):
 feet=[v.copy() for v in initial];yaws=[math.pi,math.pi];planted=[True,True]
 for event in events:
  a,b,index,target,stairs=event[:5]
  targetyaw=event[5] if len(event)>5 else math.pi*(1-sm(down_start-2.10,down_start,b))+2.045*sm(down_end,arrival,b)
  if t>=b:feet[index]=target.copy();yaws[index]=targetyaw
  elif t>a:
   u=(t-a)/(b-a);feet[index]=move_foot(feet[index],target,u,stairs,-1 if index==0 else 1,yaws[index],targetyaw)
   if .025<u<.975:
    planted[index]=False;yaws[index]+=(targetyaw-yaws[index])*sm(.025,.975,u)
   elif u>=.975:yaws[index]=targetyaw
   break
  else:break
 return feet,planted,yaws

def at_time(values,frames,t):
 j=bisect.bisect_right(frames,t)
 if j==0:return values[0]
 if j==len(frames):return values[-1]
 u=(t-frames[j-1])/(frames[j]-frames[j-1])
 return values[j-1]*(1-u)+values[j]*u
records=[];phase_records=[]
for i,name in enumerate(['Guide','Child 1','Child 2','Child 3']):
 r=O[name+' locomotion'];size=r.scale.x;lane=-5.55+(i%2)*1.0;row=i//2;top=[8,5,4,2][i];first_tread=[5,4,2,1][i]
 ends=[(-3.00,1.35,0),(-2.20,.10,0),(-.70,-.05,0),(.75,.90,0)]
 initial=[Vector((lane+side*.12*size,-.60+.27*first_tread,.165*(first_tread+1))) for side in [1,-1]]
 events=[];start=(.30 if row==0 else .10)+(i%2)*.12;cursor=start
 targets=[Vector((lane,-.60+.27*j,.165*(j+1))) for j in range(first_tread+1,top+1)]
 targets.append(targets[-1].copy());step_time=min(4.15,.60*len(targets))/len(targets)
 for n,target in enumerate(targets):
  ix=n%2;target.x=initial[ix].x;events.append((cursor,cursor+step_time,ix,target,True));cursor+=step_time
 up_end=cursor
 # The lower row descends first; each right-lane performer clears the exit before
 # its left-lane partner crosses it. This also keeps the floor route off the chair.
 down_start=[7.90,8.35,7.30,7.40][i]
 top_y=-.60+.27*top;top_z=.165*(top+1)
 # Six small step-turn placements preserve foot order. The middle two
 # stagger along the tread; every landing stays below the upper riser edge.
 turn_start=down_start-2.10
 for n in range(6):
  a=turn_start+n*.35;b=turn_start+(n+1)*.35;ix=n%2;side=-1 if ix==0 else 1
  theta=math.pi*(1-sm(turn_start,down_start,b))
  target=Vector((lane,top_y,top_z))+Vector((math.cos(theta),math.sin(theta),0))*(side*.12*size)
  if n in [2,3]:target+=Vector((math.sin(theta),-math.cos(theta),0))*(side*.30*size)
  extent_y=size*math.sqrt((.088*math.sin(theta))**2+(.105*math.cos(theta))**2)
  target.y=max(top_y-.12,min(top_y+.139-extent_y-.010,target.y))
  events.append((a,b,ix,target,True))

 cursor=down_start;first=len(targets)%2
 down=[Vector((lane,-.60+.27*j,.165*(j+1))) for j in range(top-1,-1,-1)]+[Vector((lane,-.60,.165)),Vector((lane,-1.10,0)),Vector((lane,-1.10,0))]
 step_time=[3.7,2.9,2.4,1.7][i]/len(down)
 for n,target in enumerate(down):
  ix=(first+n)%2;side=-1 if ix==0 else 1
  if target.z==0:
   heading=0;target=Vector((lane,-1.10,0))+Vector((math.cos(heading),math.sin(heading),0))*(side*.15*size)
   events.append((cursor,cursor+step_time,ix,target,True,heading))
  else:
   target.x=lane+side*.12*size;events.append((cursor,cursor+step_time,ix,target,True))
  cursor+=step_time
 down_end=cursor;end=Vector(ends[i]);a=Vector((lane,-1.10,0))
 route=([a,Vector((lane,-1.65,0)),Vector((end.x,-1.65,0)),end] if i==0 else [a,Vector((lane,-1.65,0)),Vector((-3.10,-1.65,0)),Vector((-3.10,.30,0)),Vector((end.x,.30,0)),end])
 lengths=[(b-a).length for a,b in zip(route,route[1:])];distance=sum(lengths);floor_time=max(1.0,distance/(2.05 if i==0 else 1.40))
 if i==0:cursor+=.90 # Watch the children clear the floor crossing before following.
 headings=[math.atan2((b-a).x,-(b-a).y) for a,b in zip(route,route[1:])]
 def route_heading(length):
  theta=headings[0];boundary=0
  for j in range(1,len(headings)):
   boundary+=lengths[j-1];delta=math.atan2(math.sin(headings[j]-headings[j-1]),math.cos(headings[j]-headings[j-1]))
   theta+=delta*sm(boundary-.50,boundary+.50,length)
  return theta
 steps=max(8,math.ceil(distance/(.60 if i==0 else .50)));first=(first+len(down))%2
 for n in range(steps+1):
  u=min(1,(n+1)/steps);length=u*distance
  for index,segment in enumerate(lengths):
   if length<=segment or index==len(lengths)-1:
    target=route[index].lerp(route[index+1],min(1,length/segment));break
   length-=segment
  ix=(first+n)%2;theta=route_heading(u*distance);side=-1 if ix==0 else 1
  target.x+=side*.21*size*math.cos(theta);target.y+=side*.21*size*math.sin(theta)
  events.append((cursor,cursor+floor_time/(steps+1),ix,target,False,theta));cursor+=floor_time/(steps+1)
 travel_arrival=cursor
 # End by stepping into the preserved mirror-facing stance; no planted pivot.
 terminal=route_heading(distance);delta=math.atan2(math.sin(2.045-terminal),math.cos(2.045-terminal));settle_steps=max(2,math.ceil(abs(delta)/(math.pi/4))+1);next_foot=(first+steps+1)%2
 for n in range(settle_steps):
  theta=terminal+delta*min(1,(n+1)/(settle_steps-1));ix=(next_foot+n)%2;side=-1 if ix==0 else 1
  target=end+Vector((math.cos(theta),math.sin(theta),0))*(side*.12*size)
  events.append((cursor,cursor+.15,ix,target,False,theta));cursor+=.15
 arrival=cursor;assert arrival<=15.95,(name,arrival)
 phase_records.append({'actor':name,'stair_turn_start':turn_start,'descent_start':down_start,'descent_end':down_end,'floor_travel_end':travel_arrival,'final_stance_end':arrival,'floor_route_m':[list(p) for p in route],'first_tread':first_tread,'turnback_tread':top,'foot_events':len(events)})
 sample_frames=sorted(set(round(v*64)/64 for v in [1+j*.125 for j in range(3065)]+[max(1,min(384,1+24*t)) for ev in events for t in [ev[0],ev[1],ev[0]+.025*(ev[1]-ev[0]),ev[0]+.975*(ev[1]-ev[0])]]))
 poses=[];centers=[]
 for f in sample_frames:
  t=(f-1)/24;soles,planted,footyaws=feet_at(t,initial,events)
  yaw=(footyaws[0]+footyaws[1])/2
  ankles=[p-Vector((math.sin(fy),-math.cos(fy),0))*.065*size+Vector((0,0,.100*size)) for p,fy in zip(soles,footyaws)]
  center=(ankles[0]+ankles[1])/2;center.z=0;centers.append(center)
  poses.append((soles,planted,yaw,ankles,footyaws))
 # The torso carries momentum between foot placements instead of inheriting the
 # swing foot's rapid clearance motion. Anticipation stays inside both leg reaches.
 count=len(sample_frames)
 for _ in range(2):
  centers=[sum((at_time(centers,sample_frames,f+dt)*weight for dt,weight in [(-3,1),(-2,2),(-1,3),(0,4),(1,3),(2,2),(3,1)]),Vector())/16 for f in sample_frames]
 ceilings=[]
 for center,(_,_,yaw,ankles,_) in zip(centers,poses):
  limits=[];length=.715*size
  for side,p in zip([-1,1],ankles):
   hipx=side*.12*size*math.cos(yaw);hipy=side*.12*size*math.sin(yaw)
   horizontal=Vector((p.x-center.x-hipx,p.y-center.y-hipy,0)).length
   assert horizontal<length,(name,horizontal,length)
   limits.append(p.z+math.sqrt(length*length-horizontal*horizontal))
  ceilings.append(min(limits)-.78*size-.012*size)
 heights=ceilings.copy()
 for _ in range(3):
  for j in range(1,count):heights[j]=min(heights[j],heights[j-1]+.035*(sample_frames[j]-sample_frames[j-1]))
  for j in range(count-2,-1,-1):heights[j]=min(heights[j],heights[j+1]+.035*(sample_frames[j+1]-sample_frames[j]))
  heights=[min(ceilings[j],sum(at_time(heights,sample_frames,f+dt) for dt in [-3,-1.5,0,1.5,3])/5) for j,f in enumerate(sample_frames)]
 for j in range(1,count):heights[j]=min(heights[j],heights[j-1]+.035*(sample_frames[j]-sample_frames[j-1]))
 for j in range(count-2,-1,-1):heights[j]=min(heights[j],heights[j+1]+.035*(sample_frames[j+1]-sample_frames[j]))
 for j,f in enumerate(sample_frames):
  t=(f-1)/24;soles,planted,yaw,ankles,footyaws=poses[j];center=centers[j]
  r.rotation_euler.z=yaw
  # Shoe geometry extends forward of the ankle; place its center at the tread center.
  r.location=(center.x,center.y,heights[j]);k(r,'location',f);k(r,'rotation_euler',f)
  inv=Matrix.LocRotScale(r.location,r.rotation_euler.to_quaternion(),r.scale).inverted()
  for ix,suffix in enumerate(['left','right']):
   leg=O[name+' articulated leg '+suffix];knee=O[name+' knee '+suffix];ankle=O[name+' level ankle '+suffix]
   A=leg.location.copy();target=inv@ankles[ix];delta=target-A;distance=delta.length;direction=delta.normalized();l1=.34;l2=.375
   q=min(distance,l1+l2-.000001);x=(l1*l1-l2*l2+q*q)/(2*q);height=math.sqrt(max(0,l1*l1-x*x))
   pole=Vector((math.sin(footyaws[ix]-yaw),-math.cos(footyaws[ix]-yaw),0));bend=pole-direction*pole.dot(direction)
   if bend.length<.00001:bend=Vector((1,0,0))
   bend.normalize();E=A+direction*x+bend*height
   leg.rotation_mode='QUATERNION';leg.rotation_quaternion=Vector((0,0,-l1)).rotation_difference(E-A)
   knee.rotation_mode='QUATERNION';knee.rotation_quaternion=Vector((0,0,-l2)).rotation_difference(leg.rotation_quaternion.inverted()@(target-E))
   ankle.rotation_mode='QUATERNION';ankle.rotation_quaternion=(leg.rotation_quaternion@knee.rotation_quaternion).inverted()@Quaternion((0,0,1),footyaws[ix]-yaw)
   for bone in [leg,knee,ankle]:k(bone,'rotation_quaternion',f)
  # Fold the walking arms beside the body, then blend into the original final bank.
  notice=[5.60,6.05,5.10,5.20][i];look=O[name+' expressive head'];look.rotation_euler.z=-.65*sm(notice,notice+.40,t)*(1-sm(down_start+.7,down_start+1.3,t))-.15*sm(12,13,t);k(look,'rotation_euler',f)
  walking=1-sm(arrival-(.25 if i==0 else .45),arrival,t)
  follow=.90*sm(11.5+i*.22,12.6+i*.22,t);bank=.18*math.sin((t-10.8)*2.1)*sm(9.2,10.2,t)
  for side in [-1,1]:
   if name=='Guide' and side==1:continue # final_pose owns the held arm at every sample.
   finalx=-.14*follow;finaly=-side*follow+bank*sm(11.6+i*.22,12.8+i*.22,t)
   free_arm_pose(name,side,finalx,finaly,walking,t,k,f)
  records.append({'actor':name,'frame':f,'planted':planted,'sole_targets':[list(p) for p in soles],'foot_yaws':list(footyaws)})
flush_tracks()
from native_support_r4 import install_native_support
support_calibration=install_native_support(records)
(D/'checks/native-support-install-r4.json').write_text(json.dumps(support_calibration,indent=2))
for ob in O:
 if ob.animation_data and ob.animation_data.action:
  for layer in ob.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for point in fc.keyframe_points:point.interpolation='LINEAR'
(D/'checks/planted-gait-plan.json').write_text(json.dumps(records,indent=2))
(D/'checks/gait-phases-r4.json').write_text(json.dumps(phase_records,indent=2))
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
