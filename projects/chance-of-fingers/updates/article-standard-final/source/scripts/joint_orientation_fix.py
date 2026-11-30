"""Connected Forecaster legs: actor-frame knee poles and fixed planted ankles.
Used by the original build entrypoint and the focused saved-native migration.
"""
import bpy,math
from mathutils import Vector,Matrix,Quaternion


def anatomical_arm(side,target,frame):
 O=bpy.data.objects;pelvis=O['Pelvis pivot'];shoulder=O['Shoulder '+str(side)];elbow=O['Elbow '+str(side)]
 A=shoulder.location.copy();B=elbow.location.copy();C=Vector((0,-.03,-.23));L1=B.length;L2=C.length
 local=pelvis.matrix_world.inverted()@target;delta=local-A;distance=delta.length;d=min(L1+L2-.00001,max(.00001,distance));direction=delta.normalized()
 pole=Vector((side*.4,-1,-.25));bend=(pole-direction*pole.dot(direction)).normalized();x=(L1*L1-L2*L2+d*d)/(2*d);E=A+direction*x+bend*math.sqrt(max(0,L1*L1-x*x))
 U=(E-A).normalized();V=(local-E).normalized();axis=U.cross(V).normalized();restU=B.normalized();restAxis=restU.cross(Vector((0,-1,0))).normalized()
 rest=Matrix((restU,restAxis,restU.cross(restAxis))).transposed();posed=Matrix((U,axis,U.cross(axis))).transposed()
 shoulder.rotation_mode='QUATERNION';shoulder.rotation_quaternion=(posed@rest.transposed()).to_quaternion()
 # A constant rest correction plus ONE anatomical hinge angle. Humeral roll lives
 # at the shoulder; no arbitrary elbow swing is used to reach the saved target.
 flex=U.angle(V);neutral=C.rotation_difference(restU*C.length)
 elbow.rotation_mode='QUATERNION';elbow.rotation_quaternion=Quaternion(restAxis,flex)@neutral
 for ob in [shoulder,elbow]:ob.keyframe_insert(data_path='rotation_quaternion',frame=frame)
 elbow['anatomical_rest_hinge_axis']=list(restAxis);elbow['neutral_forearm_alignment_quaternion']=list(neutral);elbow['forearm_roll']='Neutral, separate from the elbow hinge; mitten has no palmar anatomy.'
 shoulder['anatomical_solution']='Three-axis humerus frame maps rest segment and hinge axis to solved elbow plane.'
 return max(0,distance-L1-L2)

def install():
 O=bpy.data.objects;S=bpy.context.scene;man=O['WEATHERMAN master root'];pelvis=O['Pelvis pivot'];S.frame_set(1)
 upper=Vector((0,-.03,-.18));lower=Vector((0,-.015,-.25));L1=upper.length;L2=lower.length;rig=[]
 for side,suffix in [(-1,''),(1,'.001')]:
  name='Anatomical hip '+str(side);hip=O.get(name)
  if hip is None:
   hip=bpy.data.objects.new(name,None);S.collection.objects.link(hip);hip.parent=pelvis;hip.location=(side*.115,0,.57)
   for label in ['Trouser thigh','Trouser thigh joint A','Trouser thigh joint B']:
    ob=O[label+suffix];ob.parent=hip;ob.location-=Vector((side*.115,0,.57))
   knee=O['Knee '+str(side)];knee.animation_data_clear();knee.parent=hip;knee.location=upper;knee.rotation_euler=(0,0,0)
   ankle=bpy.data.objects.new('Planted ankle '+str(side),None);S.collection.objects.link(ankle);ankle.parent=man;ankle.location=(side*.115,-.045,.14)
   boot=O['Heavy black boot'+suffix];boot.parent=ankle;boot.location=(0,-.065,-.05);boot.rotation_euler=(0,0,0)
  # The old rendered thigh exceeded its control length by 6 cm. Trim the hidden
  # upper capsule to the coherent hip/knee segment instead of forcing a crouch.
  thigh=O['Trouser thigh'+suffix];thigh.location=upper/2;thigh.rotation_euler=upper.to_track_quat('Z','Y').to_euler()
  current=max(v.co.z for v in thigh.data.vertices)-min(v.co.z for v in thigh.data.vertices)
  for vertex in thigh.data.vertices:vertex.co.z*=upper.length/current
  O['Trouser thigh joint B'+suffix].location=upper
  knee=O['Knee '+str(side)];knee.location=upper;hip.rotation_mode='QUATERNION';knee.rotation_mode='QUATERNION';rig.append((side,hip,knee,O['Planted ankle '+str(side)]))
 errors=[]
 for sample in range(767):
  f=1+sample*.5
  S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
  sit=pelvis.location.y/.20;pelvis.location.z=-.13*sit;pelvis.keyframe_insert(data_path='location',frame=f);bpy.context.view_layer.update()
  # Raw+1 is anatomical LEFT (actor faces -Y). With the seated umbrella grip,
  # elevate its shoulder along the existing coat shoulder/collar junction.
  # Segment lengths, mitten size, and the actual saved prop target stay fixed.
  shoulder=O['Shoulder 1'];shoulder.location.z=.88+.12*sit;shoulder.keyframe_insert(data_path='location',frame=f)
  shoulder['acting_pose']='Seated anatomical LEFT shoulder elevation for umbrella clearance; scapular bone geometry is not modeled.'
  bpy.context.view_layer.update()
  for side,hip,knee,ankle in rig:
   A=hip.location.copy();target=pelvis.matrix_world.inverted()@ankle.matrix_world.translation;delta=target-A;d=delta.length;direction=delta.normalized()
   assert abs(L1-L2)<d<L1+L2,('unreachable ankle',f,side,d)
   # Anterior knee pole follows the actor's rest frame through the pelvis transform.
   pole=pelvis.matrix_world.inverted().to_3x3()@man.matrix_world.to_3x3()@Vector((0,-1,0));bend=(pole-direction*pole.dot(direction)).normalized()
   x=(L1*L1-L2*L2+d*d)/(2*d);height=math.sqrt(max(0,L1*L1-x*x));E=A+direction*x+bend*height
   hip.rotation_quaternion=upper.rotation_difference(E-A)
   knee.rotation_quaternion=lower.rotation_difference(hip.rotation_quaternion.inverted()@(target-E))
   hip.keyframe_insert(data_path='rotation_quaternion',frame=f);knee.keyframe_insert(data_path='rotation_quaternion',frame=f)
  # Re-solve to the unchanged saved prop anchors after the corrected seat height.
  right=O['UMBRELLA common hinge'].matrix_world@Vector((0,0,-.11))
  left=O['dont-placard.svg EDITABLE SVG MASTER'].matrix_world@Vector((-.19,.18,-.27))
  u=max(0,min(1,(f-30)/20));u=u*u*(3-2*u)
  left=left.lerp(O['SUN pendulum pivot'].matrix_world@Vector((0,-.05,-.81)),1-u)
  anatomical_arm(1,right,f);anatomical_arm(-1,left,f)
 for side,hip,knee,ankle in rig:
  for ob in [hip,knee]:
   for layer in ob.animation_data.action.layers:
    for strip in layer.strips:
     for bag in strip.channelbags:
      for fc in bag.fcurves:
       for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 for side,hip,knee,ankle in rig:
  hip['anatomical_frame']='Pelvis-following hip, anterior knee pole from actor -Y, fixed segment lengths'
  knee['flexion']='Heel posterior relative thigh; shin ends at planted ankle. No negative flex branch.'
 S.frame_set(1);bpy.context.view_layer.update()

if __name__=='__main__':
 from pathlib import Path
 install();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Path(__file__).resolve().parents[1]/'scene.blend'))
