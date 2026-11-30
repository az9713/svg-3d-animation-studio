"""Native two-link, no-stretch leg solve with independent world ankle supports.

Called from the existing refine pass. No frame handler, driver namespace,
external service, dynamic Boolean, or renderer dependency is installed.
"""
import bpy,math,json
from pathlib import Path
from mathutils import Vector,Quaternion
O=bpy.data.objects;S=bpy.context.scene

def object_new(name,data=None,parent=None):
 ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.parent=parent;return ob

def curves(ob,path,values):
 ob.keyframe_insert(path,frame=values[0][0])
 for layer in ob.animation_data.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     if fc.data_path!=path:continue
     fc.keyframe_points.clear();fc.keyframe_points.add(len(values));fc.keyframe_points.foreach_set('co',[v for f,co in values for v in (f,co[fc.array_index])])
     for key in fc.keyframe_points:key.interpolation='LINEAR'
     fc.update()

def install_native_support(records):
 actors=['Guide','Child 1','Child 2','Child 3'];tables={n:[r for r in records if r['actor']==n]for n in actors};calibration=[];goals={};constraints=[]
 assert all('foot_yaws'in r for r in records)
 for n in actors:
  root=O[n+' locomotion'];size=root.scale.x
  ad=bpy.data.armatures.new(n+' native fixed-length support rig');rig=object_new(ad.name,ad,root);rig.show_in_front=True;ad.display_type='STICK';rig['support_solver']='Native legacy IK, chain2, no stretch; toe-aligned pole follows world ankle target.'
  bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
  for side,sign in [('left',-1),('right',1)]:
   upper=ad.edit_bones.new(side+' femur');upper.head=(sign*.12,0,.78);upper.tail=(sign*.12,-.05,.78-math.sqrt(.34**2-.05**2))
   lower=ad.edit_bones.new(side+' tibia');lower.head=upper.tail;lower.tail=upper.tail+Vector((0,.05,-math.sqrt(.375**2-.05**2)));lower.parent=upper;lower.use_connect=True
  bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
  for ix,side in enumerate(['left','right']):
   goal=object_new(n+' world ankle support '+side);goal.rotation_mode='QUATERNION';goal.scale=(size,)*3;goal.empty_display_type='PLAIN_AXES';goal.empty_display_size=.12
   pole=object_new(n+' anterior knee pole '+side,parent=goal);pole.location=(0,-1,0);pole.empty_display_size=.07
   locs=[];rots=[];previous=None
   for row in tables[n]:
    f=row['frame'];yaw=row['foot_yaws'][ix];toe=Vector((math.sin(yaw),-math.cos(yaw),0));point=Vector(row['sole_targets'][ix])-toe*(.065*size)+Vector((0,0,.100*size));q=Quaternion((0,0,1),yaw)
    if previous is not None and previous.dot(q)<0:q=-q
    previous=q.copy();locs.append((f,tuple(point)));rots.append((f,tuple(q)))
   curves(goal,'location',locs);curves(goal,'rotation_quaternion',rots);goals[(n,side)]=goal
   for bone in rig.pose.bones:bone.ik_stretch=0;bone.scale=(1,1,1)
   c=rig.pose.bones[side+' tibia'].constraints.new('IK');c.name='No-stretch two-link anatomical support';c.target=goal;c.pole_target=pole;c.chain_count=2;c.use_stretch=False;c.use_tail=True;c.iterations=512
   constraints.append((n,side,rig,goal,c))
   for tag,bone_name,empty_name in [('femur',side+' femur',n+' articulated leg '+side),('tibia',side+' tibia',n+' knee '+side)]:
    anchor=object_new(n+' evaluated '+tag+' bone frame '+side);link=anchor.constraints.new('COPY_TRANSFORMS');link.name='Native bone world frame';link.target=rig;link.subtarget=bone_name;link.owner_space='WORLD';link.target_space='WORLD'
    if hasattr(link,'head_tail'):link.head_tail=0
    aligned=object_new(n+' aligned '+tag+' skin frame '+side,parent=anchor);aligned.rotation_euler.x=math.pi/2
    target=O[empty_name];cc=target.constraints.new('COPY_TRANSFORMS');cc.name='Follow fixed-length native support bone';cc.target=aligned;cc.owner_space='WORLD';cc.target_space='WORLD'
   ankle=O[n+' level ankle '+side];cc=ankle.constraints.new('COPY_TRANSFORMS');cc.name='Exact world ankle support orientation';cc.target=goal;cc.owner_space='WORLD';cc.target_space='WORLD'
 # Calibrate one constant pole-angle convention against the actual anatomical
 # toe plane, not a world-axis sign or a per-frame branch switch.
 S.frame_set(1);bpy.context.view_layer.update()
 for n,side,rig,goal,c in constraints:
  choices=[]
  for angle in [0,math.pi/2,-math.pi/2,math.pi]:
   c.pole_angle=angle;rig.update_tag();S.frame_set(1,subframe=.0001);S.frame_set(1);bpy.context.view_layer.update();evaluated=rig.evaluated_get(bpy.context.evaluated_depsgraph_get());h=evaluated.matrix_world@evaluated.pose.bones[side+' femur'].head;k=evaluated.matrix_world@evaluated.pose.bones[side+' tibia'].head;a=goal.matrix_world.translation;d=a-h;toe=(goal.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();bend=k-h-d*((k-h).dot(d)/d.length_squared);want=toe-d*toe.dot(d)/d.length_squared
   score=bend.normalized().dot(want.normalized())if bend.length and want.length else -1;choices.append((score,angle))
  score,angle=max(choices);assert score>.999,(n,side,choices);c.pole_angle=angle;rig.update_tag();S.frame_set(1,subframe=.0001);S.frame_set(1);bpy.context.view_layer.update();evaluated=rig.evaluated_get(bpy.context.evaluated_depsgraph_get());tail=evaluated.matrix_world@evaluated.pose.bones[side+' tibia'].tail;residual=(tail-goal.matrix_world.translation).length
  calibration.append({'actor':n,'rig_side':side,'anatomical_side':'right'if side=='left'else'left','pole_angle_rad':angle,'anterior_plane_cosine':score,'initial_bone_tail_goal_residual_m':residual,'ik_stretch':False,'iterations':c.iterations});assert residual<.0001,(n,side,residual)
 return calibration
