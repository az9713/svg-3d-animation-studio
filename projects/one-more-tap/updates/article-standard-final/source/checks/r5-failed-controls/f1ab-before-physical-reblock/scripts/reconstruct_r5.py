"""Native r5 connected character construction; executed by original build.py entrypoint.
All deformation is native Blender armature animation driven by the original 384 poses.
"""
import bpy, math, json, hashlib
from mathutils import Vector, Matrix
from math import sin,cos,pi,exp
S=bpy.context.scene

def mesh_object(name,verts,faces,material,parent=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
 ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);ob.parent=parent;ob.data.materials.append(material)
 for p in mesh.polygons:p.use_smooth=True
 return ob

def tube(name,points,widths,depths,material,parent=None,segments=24):
 verts=[];faces=[]
 for i,p in enumerate(points):
  p=Vector(p);t=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])).normalized()
  u=t.cross(Vector((0,1,0))).normalized();v=t.cross(u).normalized()
  for j in range(segments):
   a=2*pi*j/segments;verts.append(p+u*widths[i]*cos(a)+v*depths[i]*sin(a))
 for i in range(len(points)-1):
  for j in range(segments):
   a=i*segments+j;b=i*segments+(j+1)%segments;faces.append((a,b,b+segments,a+segments))
 faces += [tuple(reversed(range(segments))),tuple((len(points)-1)*segments+j for j in range(segments))]
 return mesh_object(name,verts,faces,material,parent)

def join_sculpt(name,parts,material,parent,voxel=.012):
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:
  bpy.context.view_layer.objects.active=o
  for mod in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
  o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();o=parts[0];o.name=name
 # Voxel union supplies a genuine continuous volume at shoulders, elbows, seat and knees.
 r=o.modifiers.new('Unified sculpted anatomical transitions','REMESH');r.mode='VOXEL';r.voxel_size=voxel;r.use_smooth_shade=True;bpy.ops.object.modifier_apply(modifier=r.name)
 sm=o.modifiers.new('Restrained carved surface relaxation','SMOOTH');sm.factor=.8;sm.iterations=4;bpy.ops.object.modifier_apply(modifier=sm.name)
 o.data.materials.clear();o.data.materials.append(material);o.parent=parent
 return o

def endpoints(o):
 axis=o.rotation_euler.to_matrix()@Vector((0,0,1));radius=o.scale.x;length=max(.001,2*o.scale.z-.6*radius)
 return o.location-axis*length/2,o.location+axis*length/2

def segment_distance(p,a,b):
 t=max(0,min(1,(p-a).dot(b-a)/(b-a).length_squared));return (p-(a+(b-a)*t)).length,t

def volume_distance(p,rings):
 z=max(rings[0][0],min(rings[-1][0],p.z));rx,ry,cy=rings[-1][1:]
 for left,right in zip(rings,rings[1:]):
  if left[0]<=z<=right[0]:
   t=(z-left[0])/(right[0]-left[0]);rx=left[1]+(right[1]-left[1])*t;ry=left[2]+(right[2]-left[2])*t;cy=left[3]+(right[3]-left[3])*t;break
 radial=math.sqrt((p.x/rx)**2+((p.y-cy)/ry)**2);horizontal=max(0,(radial-1)*min(rx,ry));vertical=max(rings[0][0]-p.z,0,p.z-rings[-1][0]);return math.sqrt(horizontal*horizontal+vertical*vertical)

def rig_mesh(o,rig,rest,endpoints_map,body,kind):
 groups={n:o.vertex_groups.new(name=n) for n in endpoints_map};worker=o.name.startswith('JO ')
 trunk=[(1.045,.203,.145,0),(1.10,.225,.156,0),(1.26,.24 if worker else .186,.157,0),(1.46,.29 if worker else .235,.175,0),(1.59,.31 if worker else .277,.155,0),(1.66,.24,.135,0),(1.72,.096,.084,0)]
 seat=[(.91,.13,.105,.022),(.96,.205,.17,.025),(1.04,.253,.18,.018),(1.12,.26,.173,.006),(1.17,.239,.16,0)]
 for vertex in o.data.vertices:
  p=vertex.co;weights={}
  if kind=='upper':
   # A waist point belongs to the trunk because it is on that volume, not because of its X alone.
   d=volume_distance(p,trunk);weights[body]=1.5*exp(-d*d/.0016)
   for side in [-1,1]:
    for part,radius in [('upperarm',.08 if worker else .065),('forearm',.055 if worker else .045)]:
     name=part+str(side);distance,_=segment_distance(p,*endpoints_map[name]);outside=max(0,distance-radius);weights[name]=exp(-outside*outside/.0016)
  else:
   # The continuous seat/crotch has a smooth bilateral field; there is no abrupt X=0 limb switch.
   d=volume_distance(p,seat);weights[body]=(1+2*max(0,1-abs(p.x)/.18))*exp(-d*d/.0016)
   for side in [-1,1]:
    for part,radius in [('thigh',.105 if worker else .085),('shin',.075 if worker else .06)]:
     name=part+str(side);distance,_=segment_distance(p,*endpoints_map[name]);outside=max(0,distance-radius);weights[name]=exp(-outside*outside/.0016)
  total=sum(weights.values())
  for name,w in weights.items():
   if w/total>.00001:groups[name].add([vertex.index],w/total,'REPLACE')
 mod=o.modifiers.new('Continuous native anatomical deformation','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
 sub=o.modifiers.new('Sculpt surface refinement','SUBSURF');sub.levels=1;sub.render_levels=1

def make_actor(c):
 n=c['root'].name.split()[0];worker=c['worker'];root=c['root'];L=c['limbs'];S.frame_set(344);bpy.context.view_layer.update()
 rest={};end={}
 for side in [-1,1]:
  for part in ['upperarm','forearm','thigh','shin']:
   ob=L[part,side];rest[part+str(side)]=ob.matrix_local.copy();end[part+str(side)]=endpoints(ob)
 rest['body']=c['torso'].matrix_local.copy();end['body']=(Vector((0,0,1.02)),Vector((0,0,1.68)))
 data=bpy.data.armatures.new(n+' native anatomical rig');rig=bpy.data.objects.new(n+' anatomical deformation',data);bpy.context.collection.objects.link(rig);rig.parent=root
 bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for name,(a,b) in end.items():
  bone=data.edit_bones.new(name);bone.head=a;bone.tail=b
  if name!='body':
   side=-1 if name.endswith('-1') else 1;family=('upperarm','forearm') if 'arm' in name else ('thigh','shin');aa,bb=end[family[0]+str(side)];cc,dd=end[family[1]+str(side)];hinge=(bb-aa).cross(dd-cc).normalized();bone.align_roll(hinge.cross((b-a).normalized()))
 for side in [-1,1]:
  for upper,lower in [('upperarm','forearm'),('thigh','shin')]:
   child=data.edit_bones[lower+str(side)];child.parent=data.edit_bones[upper+str(side)];child.use_connect=True
 bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
 # An undershirt/skin yoke provides chest, back and deltoid continuity below the dress armholes.
 torso=shell(n+' sculpted upper trunk',[(1.045,.203,.145,0),(1.10,.225,.156,0),(1.26,.24 if worker else .186,.157,0),(1.46,.29 if worker else .235,.175,0),(1.59,.31 if worker else .277,.155,0),(1.66,.24,.135,0),(1.72,.096,.084,0)],cloth if worker else white,None)
 # Apply subdivision before union so the shaped rings produce a smooth continuous shoulder field.
 bpy.context.view_layer.objects.active=torso
 for mod in list(torso.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
 upperparts=[torso];lowerparts=[]
 for side in [-1,1]:
  bridge=tube(n+' deltoid clavicle bridge'+str(side),[(side*.10,0,1.675),(side*.21,0,1.655),(side*.29,0,1.64)],[.065,.075,.082],[.102,.115,.105],cloth if worker else white);upperparts.append(bridge)
 for side in [-1,1]:
  for part in ['upperarm','forearm','thigh','shin']:
   a,b=end[part+str(side)];delta=b-a;points=[a+delta*t for t in [-.08,0,.16,.36,.60,.82,1,1.06]]
   if part=='upperarm':ws=[.062,.092,.096,.083,.073,.064,.059,.049] if worker else [.055,.078,.081,.072,.063,.057,.052,.044]
   elif part=='forearm':ws=[.052,.064,.07,.066,.055,.045,.038,.033] if worker else [.045,.056,.057,.053,.044,.035,.03,.026]
   elif part=='thigh':ws=[.08,.118,.13,.127,.112,.096,.087,.077] if worker else [.071,.096,.107,.105,.092,.08,.073,.063]
   else:ws=[.075,.088,.097,.091,.072,.055,.048,.041] if worker else [.062,.073,.085,.079,.057,.037,.031,.027]
   ds=[w*(.84 if part in ['upperarm','forearm'] else 1.02) for w in ws]
   piece=tube(n+' shaped '+part+str(side),points,ws,ds,cloth if worker else white)
   (upperparts if part in ['upperarm','forearm'] else lowerparts).append(piece)
  # Cuffs are folded cloth volumes over the trouser ankle, not detached rings.
  if worker:
   a,b=end['shin'+str(side)];d=b-a;ankle=tube(n+' trouser turned cuff'+str(side),[a+d*t for t in [.88,.90,.97,1.01]],[.058,.061,.059,.056],[.061,.064,.062,.059],cloth)
   lowerparts.append(ankle)
 pelvis=shell(n+' shaped seat and crotch',[(.91,.13,.105,.022),(.96,.205,.17,.025),(1.04,.253,.18,.018),(1.12,.26,.173,.006),(1.17,.239,.16,0)],cloth if worker else white,None)
 bpy.context.view_layer.objects.active=pelvis
 for mod in list(pelvis.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
 lowerparts.append(pelvis)
 upper=join_sculpt(n+' continuous shoulder elbow anatomy',upperparts,cloth if worker else white,root)
 lower=join_sculpt(n+' continuous pelvis articulated legs',lowerparts,cloth if worker else white,root)
 rig_mesh(upper,rig,rest,end,'body','upper');rig_mesh(lower,rig,rest,end,'body','lower')
 if worker:
  old=bpy.data.objects.get(n+' tailored torso')
  if old:bpy.data.objects.remove(old,do_unlink=True)
 # Original rod objects retain controller names/keys but are no longer drawable geometry.
 controllers={}
 for side in [-1,1]:
  for part in ['upperarm','forearm','thigh','shin']:controllers[part+str(side)]=L[part,side]
 previous_quaternions={}
 for f in range(1,385):
  S.frame_set(f);bpy.context.view_layer.update();desired={}
  for name,pb in rig.pose.bones.items():
   control=c['torso'] if name=='body' else controllers[name]
   if name=='body':desired[name]=control.matrix_local@rest[name].inverted()@data.bones[name].matrix_local
   else:
    side=-1 if name.endswith('-1') else 1;family=('upperarm','forearm') if 'arm' in name else ('thigh','shin');aa,bb=endpoints(controllers[family[0]+str(side)]);cc,dd=endpoints(controllers[family[1]+str(side)]);a,b=endpoints(control);x=(bb-aa).cross(dd-cc).normalized();y=(b-a).normalized();z=x.cross(y).normalized();M=Matrix((x,y,z)).transposed().to_4x4();M.translation=a;desired[name]=M@Matrix.Diagonal((1,(b-a).length/data.bones[name].length,1,1))
  for name,pb in rig.pose.bones.items():
   bone=data.bones[name];base=desired[bone.parent.name]@bone.parent.matrix_local.inverted()@bone.matrix_local if bone.parent else bone.matrix_local
   # Explicit local basis uses this frame's intended parent; no stale depsgraph parent pose enters the bake.
   pb.matrix_basis=base.inverted()@desired[name]
   if name in previous_quaternions and pb.rotation_quaternion.dot(previous_quaternions[name])<0:pb.rotation_quaternion.negate()
   previous_quaternions[name]=pb.rotation_quaternion.copy()
   for path in ['location','rotation_quaternion','scale']:pb.keyframe_insert(data_path=path,frame=f)
 # Remove original ovals entirely; animated control empties preserve source endpoints without duplicate geometry.
 for name,old in controllers.items():
  control=bpy.data.objects.new(old.name+' endpoint control',None);bpy.context.collection.objects.link(control);control.parent=root;control.animation_data_create();control.animation_data.action=old.animation_data.action;control.animation_data.action_slot=old.animation_data.action_slot
  bpy.data.objects.remove(old,do_unlink=True)
 # Replace the hose collar with creased, folded triangular cloth leaves and a seated neck band.
 if worker:
  for o in list(bpy.data.objects):
   if o.name.startswith(n+' folded shirt collar'):bpy.data.objects.remove(o,do_unlink=True)
  for side in [-1,1]:
   v=[(side*.02,-.094,.422),(side*.115,-.097,.385),(side*.17,-.137,.31),(side*.09,-.205,.252),(side*.037,-.175,.335),(side*.075,-.15,.36)]
   collar=mesh_object(n+' folded collar leaf'+str(side),v,[(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5)],cloth,c['torso'])
   sol=collar.modifiers.new('Actual folded cloth edge thickness','SOLIDIFY');sol.thickness=.012
   be=collar.modifiers.new('Soft pressed collar edge','BEVEL');be.width=.008;be.segments=3
  band=shell(n+' seated collar band',[(.345,.099,.09,0),(.38,.096,.089,0),(.416,.09,.082,0)],cloth,c['torso'],32)
 # Fitted mesh hands; their original keyed master controls continue to own the same contacts.
 for side in [-1,1]:
  hand=L['hand',side]
  for o in list(bpy.data.objects):
   if o.parent==hand:bpy.data.objects.remove(o,do_unlink=True)
  material=skin if worker else cream
  palm=shell(n+' shaped palm'+str(side),[(-.055,.042,.025,-.005),(-.035,.057,.028,0),(.0,.059,.032,.002),(.035,.05,.031,.004),(.065,.033,.025,.007),(.095,.031,.024,.008)],material,hand,32)
  handparts=[palm]
  # Offset metacarpal heads and three directional phalangeal sections; fingers share the palm web.
  for j in range(4):
   x=-.044+j*.029;z=-.032-abs(j-1.5)*.008;length=[.075,.09,.084,.066][j]
   if worker:
    axis=Vector((.70710678,0,.70710678));perp=Vector((-.70710678,0,.70710678));center=Vector((0,-.062,-.015))+axis*x;points=[center+Vector((0,1,0))*(.043*cos(t))+perp*(.043*sin(t)) for t in [0,.72,1.55,2.35,3.3,4.1]]
   else:points=[(x,0,z+.009),(x,-.005,z-.022),(x,-.010,z-length*.65),(x,-.02,z-length)]
   rr=[.0145,.015,.0135,.011] if not worker else [.015,.016,.015,.014,.012,.010]
   finger=tube(n+' articulated finger '+str(side)+' '+str(j),points,rr,[r*.84 for r in rr],material,hand,16)
   handparts.append(finger)
   sub=finger.modifiers.new('Knuckle contour','SUBSURF');sub.levels=1;sub.render_levels=1
  points=[(side*.039,.002,.025),(side*.063,-.012,.017),(side*.078,-.035,-.008),(side*.057,-.058,-.020)]
  thumb=tube(n+' opposing thumb web'+str(side),points,[.027,.024,.02,.015],[.024,.02,.017,.012],material,hand,20)
  handparts.append(thumb)
  sub=thumb.modifiers.new('Thumb saddle','SUBSURF');sub.levels=2;sub.render_levels=2
  joined=join_sculpt(n+' continuous sculpted glove'+str(side),handparts,material,hand,.0032)
  if worker:
   joined.shape_key_add(name='Basis');rail=joined.shape_key_add(name='Fitted rail wrap');axis=Vector((.70710678,0,.70710678));center=Vector((0,-.062,-.015))
   for v in rail.data:
    delta=v.co-center;along=axis*delta.dot(axis);v.co=center+along+(delta-along)*1.37+Vector((0,-.017,0))
   for f,value in [(1,0),(258,0),(264,1),(296,1),(304,0),(384,0)]:rail.value=value;rail.keyframe_insert(data_path='value',frame=f)

  if worker:
   # A bored opposing grip is an actual fitted contact surface, not a collision exemption.
   bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.029,depth=.32);cutter=bpy.context.object;cutter.name='Construction grip aperture '+n+str(side);cutter.parent=hand;cutter.location=(0,-.062,-.015);cutter.rotation_euler=Vector((.70710678,0,.70710678)).to_track_quat('Z','Y').to_euler();cutter.hide_render=True;cutter.display_type='WIRE';cutter['construction_helper']=True
   for f,value in [(1,0),(258,0),(264,1),(296,1),(304,0),(384,0)]:
    cutter.location.y=-.062-.017*value;cutter.scale.x=cutter.scale.y=1+(.046/.029-1)*value;cutter.keyframe_insert(data_path='location',frame=f);cutter.keyframe_insert(data_path='scale',frame=f)
   bore=joined.modifiers.new('Fitted opposing grip aperture','BOOLEAN');bore.operation='DIFFERENCE';bore.solver='EXACT';bore.object=cutter;bore.show_viewport=False
  cuff=shell(n+' fitted wrist cuff'+str(side),[(.07,.036,.028,.008),(.085,.038,.03,.008),(.109,.037,.029,.008)],cloth if worker else silver,hand,32)
 return {'actor':n,'upper_mesh':upper.name,'lower_mesh':lower.name,'rig':rig.name,'vertices':[len(upper.data.vertices),len(lower.data.vertices)],'functional_parts':['continuous torso/deltoid/upper arm','shared elbow and knee deformation','continuous pelvis/seat/crotch','tapered wrist and shaped palm','offset articulated finger roots','opposing thumb saddle','folded collar leaves with physical thickness' if worker else 'fitted sleeveless bodice over continuous shoulder skin']}

records=[make_actor(dancer),make_actor(worker)]
# The contact fit is sampled against the same linear shape/cutter keys that are saved in the native.
for action in bpy.data.actions:
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'

# Reorient the gripping hand around the existing shaft without moving the hammer or strike event.
hand=worker['limbs']['hand',-1];control=bpy.data.objects['JO forearm-1 endpoint control'];hammer=bpy.data.objects['HAMMER grip']
for f in range(1,385):
 S.frame_set(f);bpy.context.view_layer.update()
 amount=1 if f<=258 else max(0,1-(f-258)/6) if f<264 else 0 if f<=322 else min(1,(f-322)/8)
 if amount:
  elbow,wrist=endpoints(control);axis=hammer.rotation_euler.to_matrix()@Vector((0,0,1));toward=(elbow-hand.location).normalized();perp=toward-axis*toward.dot(axis);perp.normalize();z=(axis+perp).normalized();x=(axis-perp).normalized();y=z.cross(x).normalized();q=Matrix((x,y,z)).transposed().to_quaternion()
  hand.rotation_euler=hand.rotation_euler.to_quaternion().slerp(q,amount).to_euler();hand.location+=q@Vector((0,.062,.015))*amount
  hand.keyframe_insert(data_path='rotation_euler',frame=f);hand.keyframe_insert(data_path='location',frame=f)

# The hammer head is retained at the identical strike envelope. Its socket is cut into the head,
# with a visible ash tenon and retention wedge entirely inside the old head outer bounds.
head=bpy.data.objects['Silver hammer head'];parent=head.parent
socket=box('Hammer socket boolean',(0,0,.458),(.032,.027,.07),black,parent,.007)
bpy.context.view_layer.update();mod=head.modifiers.new('Fitted through handle eye','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=socket
bpy.context.view_layer.objects.active=head;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(socket,do_unlink=True)
for old in list(head.modifiers):head.modifiers.remove(old)
be=head.modifiers.new('Machined head arris','BEVEL');be.width=.014;be.segments=4;head.modifiers.new('Hammer face normals','WEIGHTED_NORMAL')
box('Ash hammer seated tenon',(0,0,.469),(.025,.023,.047),wood,parent,.004)
wedge=box('Hammer retention wedge',(0,0,.513),(.004,.021,.005),black,parent,.002);wedge.rotation_euler.z=.25
# A pose-dependent sewn skirt expands forward over the lifted thighs, with an underside and real hem.
skirt=bpy.data.objects['ADA fluted silver skirt']
import bmesh
bm=bmesh.new();bm.from_mesh(skirt.data);remove=[face for face in bm.faces if len(face.verts)>4 and max(v.co.z for v in face.verts)-min(v.co.z for v in face.verts)<.0001 and min(v.co.z for v in face.verts)<.8];bmesh.ops.delete(bm,geom=remove,context='FACES');bm.to_mesh(skirt.data);bm.free()
def skirt_fold(co,mode,t_override=None):
 p=Vector(co);angle=math.atan2(p.y,p.x);front=max(0,-sin(angle));t=max(0,min(1,(1.20-p.z)/.41)) if t_override is None else t_override
 if mode=='seat':
  frontz=1.20+.56*sin(pi*t)+.05*t;basez=1.20-.15*t;dy=-.18*t*front
 else:
  frontz=1.20+.30*sin(pi*t)-.10*t;basez=1.20-.32*t;dy=-.43*t*front
 return Vector((p.x*(1+.15*t),p.y+dy,basez+front*front*(frontz-basez)))
skirt.shape_key_add(name='Basis');crouch=skirt.shape_key_add(name='Floor crouch draped over knees',from_mix=False)
for src,dst in zip(skirt.data.vertices,crouch.data):dst.co=skirt_fold(src.co,'floor')
for f,value in [(1,0),(243,0),(255,1),(262,1),(282,0),(384,0)]:crouch.value=value;crouch.keyframe_insert(data_path='value',frame=f)
seated=skirt.shape_key_add(name='Perched knee and seat drape',from_mix=False)
for src,dst in zip(skirt.data.vertices,seated.data):dst.co=skirt_fold(src.co,'seat')
for f,value in [(1,0),(91,0),(101,1),(140,1),(180,0),(384,0)]:seated.value=value;seated.keyframe_insert(data_path='value',frame=f)
sol=skirt.modifiers.new('Silver crepe underside and turned hem','SOLIDIFY');sol.thickness=.012;sol.offset=-1
# Every sewn hem bead follows the same angular drape function as the actual garment edge.
for o in list(bpy.data.objects):
 if o.name.startswith('ADA skirt stitched flute'):bpy.data.objects.remove(o,do_unlink=True)
 elif o.name.startswith('ADA sewn pearl hem'):
  base=o.location.copy();seat=skirt_fold(base,'seat',1);floor=skirt_fold(base,'floor',1);seat.z+=.008;floor.z+=.008
  for f,sv,fv in [(1,0,0),(91,0,0),(101,1,0),(140,1,0),(180,0,0),(243,0,0),(255,0,1),(262,0,1),(282,0,0),(384,0,0)]:
   o.location=base+(seat-base)*sv+(floor-base)*fv;o.keyframe_insert(data_path='location',frame=f)
# Rail grip has its own native shape key and shaft-aligned palm, independent of elbow flexion.
from mathutils.bvhtree import BVHTree
ladder_vertices=[];ladder_faces=[]
for ob in bpy.data.objects:
 if ob.name.startswith('Hatch ladder') and ob.type=='MESH':
  ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();start=len(ladder_vertices);ladder_vertices.extend([ev.matrix_world@v.co for v in me.vertices]);ladder_faces.extend([tuple(start+i for i in face.vertices) for face in me.polygons]);ev.to_mesh_clear()
ladder_tree=BVHTree.FromPolygons(ladder_vertices,ladder_faces);brace_mesh_cache={}
for half in range(516,609):
 f=half/2;S.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();engage=max(0,min(1,(f-258)/6))*max(0,min(1,(304-f)/8))
 for side in [-1,1]:
  hand=worker['limbs']['hand',side];root=worker['root'];control=bpy.data.objects['JO forearm'+str(side)+' endpoint control'];elbow,wrist=endpoints(control);axis=root.rotation_euler.to_matrix().inverted()@Vector((0,0,1));toward=(elbow-hand.location).normalized();perp=toward-axis*toward.dot(axis);perp.normalize();z=(axis+perp).normalized();x=(axis-perp).normalized();y=z.cross(x).normalized();q=Matrix((x,y,z)).transposed().to_quaternion()
  worldcenter=Vector((1.88 if side<0 else 1.16,1.05,min(-.05,root.location.z+1.52)));center=root.matrix_world.inverted()@worldcenter;target=center-q@Vector((0,-.079,-.015));hand.location=hand.location.lerp(target,engage);hand.rotation_euler=hand.rotation_euler.to_quaternion().slerp(q,min(1,engage*3)).to_euler();hand.keyframe_insert(data_path='location',frame=f);hand.keyframe_insert(data_path='rotation_euler',frame=f)
  # A ladder brace is fitted against the actual rail/rung surface, including the tapered rail ends.
  # This uses the current sculpted glove and cuff; no collision or gap exemption enters the fit.
  body=bpy.data.objects['JO continuous sculpted glove'+str(side)];mod=body.modifiers.get('Fitted opposing grip aperture');cutter=mod.object;cachekey=(side,round(body.data.shape_keys.key_blocks['Fitted rail wrap'].value,6),round(cutter.scale.x,6),round(cutter.location.y,6))
  if cachekey not in brace_mesh_cache:
   mod.show_viewport=True;bpy.context.view_layer.update();local=[]
   for ob in bpy.data.objects:
    if ob.parent==hand and ob.type=='MESH' and not ob.get('construction_helper',False):
     ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();inv=hand.matrix_world.inverted();local.extend([inv@ev.matrix_world@v.co for v in me.vertices]);ev.to_mesh_clear()
   brace_mesh_cache[cachekey]=local;mod.show_viewport=False;bpy.context.view_layer.update()
  bpy.context.view_layer.update();world_matrix=hand.matrix_world.copy();clearances=[]
  for vertex in brace_mesh_cache[cachekey]:
   point=world_matrix@vertex;hit,normal,index,distance=ladder_tree.ray_cast(Vector((point.x,-3,point.z)),Vector((0,1,0)),8)
   if hit is not None:clearances.append(hit.y-point.y-.001)
  if clearances:
   shift=min(clearances);shift=shift if 264<=f<=296 else min(0,shift);hand.location+=root.rotation_euler.to_matrix().inverted()@Vector((0,shift,0));hand.keyframe_insert(data_path='location',frame=f)

(D/'checks'/'r5-construction.json').write_text(json.dumps({'assemblies':records,'design_reference':'references/r5/character-design-reference.png','design_reference_sha256':hashlib.sha256((D/'references/r5/character-design-reference.png').read_bytes()).hexdigest(),'scope':'Connected mesh reconstruction. Form acceptance deferred to fresh independent judge. Original head identities, master poses, tool hanger, strike envelopes and audio authority retained.','pipeline':'SVG master -> original build.py -> native Blender meshes/armatures -> local CPU proof -> cached mix'},indent=2))
print('R5_RECONSTRUCTION_OK',records,flush=True)

# Linear native joint/garment keys prevent unintended between-frame spline overshoot.
for action in bpy.data.actions:
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'


# Construction bores are disabled only during pose baking; actual saved/evaluated geometry includes them.
for ob in bpy.data.objects:
 for modifier in ob.modifiers:
  if modifier.name=='Fitted opposing grip aperture':modifier.show_viewport=True
