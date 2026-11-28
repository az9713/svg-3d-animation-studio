"""The articulated bill approaches the chick's crown while the chick nestles."""
from craft import *
from mathutils import Euler
import numpy as np
def finish(scene,neck,babyhead,eyes):
 chick=bpy.data.objects['Golden down head']
 tips=[bpy.data.objects[n] for n in ['Upper cuckoo bill','Lower cuckoo bill']]
 lids=[]
 for eye in eyes:
  side=1 if eye.location.y>0 else -1
  base=obj('Inset eyelid socket',None,neck);base.location=eye.location;base.scale=(.119,.065,.121)
  pivot=obj('Carved upper eyelid',None,base);v=[];faces=[]
  for i in range(21):
   a=-pi*.498+pi*.996*i/20
   for j in range(9):
    b=1.51+j*.205;v.append((sin(a),side*cos(a)*cos(b),cos(a)*sin(b)))
    if i and j:
     k=i*9+j;faces.append((k-10,k-1,k,k-9))
  cap=mesh('Sliding eyelid plate',v,faces,woods[2],pivot);lids.append((side,pivot,cap))
  cap.hide_render=True;cap.keyframe_insert('hide_render',frame=1);cap.keyframe_insert('hide_render',frame=252);cap.hide_render=False;cap.keyframe_insert('hide_render',frame=253)
 def E(t,a,b):return sm((t-a)/(b-a))
 for f in range(241,361):
  scene.frame_set(f);t=(f-1)/24
  h=E(t,11.57,13.07)
  babyhead.location=(-.045-.072*h,0,.76-.061*h);keyed(babyhead,'location',f)
  for sign,p,cap in lids:
   p.rotation_euler.x=-sign*(.91*E(t,12.06,13.55)+.19*E(t,14.06,14.67));keyed(p,'rotation_euler',f)
  bpy.context.view_layer.update()
  # Sample the faces, including the bill's underside, against the scaled head ellipsoid.
  neckinv=neck.matrix_world.inverted();points=[]
  for o in tips:
   m=neckinv@o.matrix_world
   for face in o.data.polygons:
    a,b,c=[m@o.data.vertices[i].co for i in face.vertices]
    for i in range(12):
     for j in range(12-i):points.append(tuple(a+(b-a)*(i/11)+(c-a)*(j/11)))
  pts=np.array(points);base=chick.matrix_world.inverted()@neck.parent.matrix_world@Matrix.Translation(neck.location)
  rx,ry,rz=neck.rotation_euler
  def clearance(pitch):
   m=np.array(base@Euler((rx,pitch,rz)).to_matrix().to_4x4())
   return np.linalg.norm(pts@m[:3,:3].T+m[:3,3],axis=1).min()
  # First take the hand-authored approach. Limit its downward travel on near contact.
  desired=ry+.49*E(t,11.26,13.11)
  if clearance(desired)<1.035:
   lo,hi=ry-.17,desired
   for k in range(15):
    mid=(lo+hi)/2
    if clearance(mid)<1.035:hi=mid
    else:lo=mid
   desired=lo
  neck.rotation_euler.y=desired;keyed(neck,'rotation_euler',f)

