"""Single outer mitten surface, authored C grasp and opening. No Boolean.
Palm/cuff, thumb and four-finger compartments have editable vertex groups.
Individual phalanges are not modeled. True wrist/MCP segment remains fixed.
"""
import bpy,math,numpy as np,json,sys,hashlib,shutil
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
import body_grips_authored as rig
import body_support_candidate as support
import body_arm_path as planner
import body_contact_instrument as contact_geometry
ARC=128;RING=24;GAP=.00005;ORIGINAL_ENSURE=rig.ensure

def shape(side,u,opened):
 case='umbrella' if side==1 else 'shaft';centers=[];normals=[];radii=[];widths=[];phis=[]
 for i in range(ARC+1):
  phi=math.radians(170-255*i/ARC);deg=math.degrees(phi);phis.append(deg)
  thumb=rig.smooth((deg-105)/30);palm=rig.smooth((deg-50)/20)*(1-thumb);r=.018*(1-palm-thumb)+.035*palm+.023*thumb+.04*math.exp(-((deg-29)/22)**2);width=.043*(1-palm-thumb)+.055*palm+.028*thumb+.015*math.exp(-((deg-29)/22)**2);z=side*.018*(1-rig.smooth((deg-55)/35))-side*.03*thumb*(u if side==-1 else 1)
  if side==1:
   q,R=rig.contact(case,phi,z,0);n=R@Vector((1,0,0))
  else:q=Vector((math.cos(phi),math.sin(phi),0))*(.014+.011*u);q.z=z;n=Vector((math.cos(phi),math.sin(phi),0))
  centers.append(q+n*(r+GAP));normals.append(n);radii.append(r);widths.append(width)
 closed=[p.copy() for p in centers]
 start=min(range(len(phis)),key=lambda i:abs(phis[i]))
 for i in range(start+1,len(centers)):
  delta=closed[i]-closed[i-1];direction=delta.normalized().lerp(Vector((0,-1,0)),opened).normalized();centers[i]=centers[i-1]+direction*delta.length
 start=min(range(len(phis)),key=lambda i:abs(phis[i]-110))
 for i in range(start-1,-1,-1):
  delta=closed[i]-closed[i+1];direction=delta.normalized().lerp(Vector((-1,0,-side*.6)).normalized(),opened).normalized();centers[i]=centers[i+1]+direction*delta.length
 vs=[]
 for i,(P,n,r,w) in enumerate(zip(centers,normals,radii,widths)):
  if opened and (phis[i]<0 or phis[i]>110):n=Vector((P.x,P.y,0)).normalized()
  tangent=Vector((-n.y,n.x,0)).normalized();long=n.cross(tangent).normalized()
  for j in range(RING):
   a=j*2*math.pi/RING;vs.append(P+n*(r*math.cos(a))+long*(w*math.sin(a)))
 return vs,phis

def ensure():
 O=bpy.data.objects
 if O.get('BODY single-surface mitten setup'):return
 ORIGINAL_ENSURE();rig.empty('BODY single-surface mitten setup',O['WEATHERMAN master root'])
 for ob in O['WEATHERMAN master root'].children_recursive:
  if ob.type=='CURVE' and ob.data.bevel_depth>0:ob.data.use_fill_caps=True
 for side,suf in [(-1,''),(1,'.001')]:
  hand=O['Wool mitten'+suf];hand.modifiers.clear();hand.animation_data_clear();hand.location=(0,0,0);hand.rotation_quaternion=Quaternion();hand.scale=(1,1,1);vs,phis=shape(side,0,0);faces=[]
  for i in range(ARC):
   for j in range(RING):a=i*RING+j;b=i*RING+(j+1)%RING;faces.append((a,b,b+RING,a+RING))
  faces.extend([tuple(reversed(range(RING))),tuple(range(ARC*RING,(ARC+1)*RING))]);me=bpy.data.meshes.new('Authored continuous C mitten '+str(side));me.from_pydata(vs,[],faces);me.update();me.materials.append(hand.data.materials[0]);hand.data=me
  for p in me.polygons:p.use_smooth=len(p.vertices)==4
  for label,predicate in [('Thumb compartment',lambda p:p>110),('Palm and cuff',lambda p:0<=p<=110),('Four finger compartment',lambda p:p<0)]:
   group=hand.vertex_groups.new(name=label);group.add([i*RING+j for i,phi in enumerate(phis) if predicate(phi) for j in range(RING)],1,'REPLACE')
  hand.shape_key_add(name='Basis');hand['authored_palmar_axis']=[0,-1,0];hand['construction']='One closed manifold authored parametric C surface; thumb, palm/cuff and four-finger compartments. No Boolean, no prop clipping. Finger opening follows fixed centerline segment lengths within each authored grip profile; individual phalanges unmodeled.'
 for ob in list(O):
  if ob.get('_body_grip_operand'):bpy.data.objects.remove(ob,do_unlink=True)

def pad_pose(side,u,opened,f):
 hand=bpy.data.objects['Wool mitten'+('' if side==-1 else '.001')];keyname='Authored grip %.8f opening %.8f'%(u,opened)
 if side==1:keyname='Basis'
 if keyname not in hand.data.shape_keys.key_blocks:
  key=hand.shape_key_add(name=keyname);vs,_=shape(side,u,opened)
  for v,p in zip(key.data,vs):v.co=p
  # Newly authored later shapes must not extrapolate their first active value
  # backward into earlier held poses. Bind each family to the actual timeline.
  key.value=0.;key.keyframe_insert(data_path='value',frame=1)
  if f>1:key.keyframe_insert(data_path='value',frame=max(1,f-.5))
 for key in hand.data.shape_keys.key_blocks:
  if key.name!='Basis':key.value=1. if key.name==keyname else 0.;key.keyframe_insert(data_path='value',frame=f)

OLD_COST=rig.safety_cost
def safety_cost(G,Q,side):
 O=bpy.data.objects;hips=O['Pelvis pivot'];inv=hips.matrix_world.inverted();SH=O['Shoulder '+str(side)].location;B=O['Elbow '+str(side)].location;W=inv@(G+Q@rig.WRISTS[side]);D=W-SH;d=D.length;L1=B.length;L2=rig.FOREARM.length
 if d>=L1+L2:return 1e6*(d-L1-L2)+100
 direction=D.normalized();h=(inv.to_3x3()@(Q@rig.LONGS[side])).normalized();bend=-h+direction*h.dot(direction)
 if bend.length<1e-6:return 100
 bend.normalize();x=(L1*L1-L2*L2+d*d)/(2*d);E=SH+direction*x+bend*math.sqrt(max(0,L1*L1-x*x));U=E-SH;V=W-E;M=O['Ochre parka body'].matrix_world.inverted();f=rig.CACHE.get('frame',1);u=rig.smooth((f-34)/12) if side==-1 else 0;opened=rig.smooth((f-34)/4)*(1-rig.smooth((f-50)/4)) if side==-1 else 0;key=('single surface cloud',side,u,opened)
 if key not in rig.CACHE:rig.CACHE[key]=np.array(shape(side,u,opened)[0])
 cloud=rig.CACHE[key];world=cloud@np.array(Q.to_matrix()).T+np.array(G);p=world@np.array(inv.to_3x3()).T+np.array(inv.translation);t=np.clip((p-np.array(SH))@np.array(U)/U.length_squared,0,1);r=.086+(.06-.086)*t;gap=np.linalg.norm(p-(np.array(SH)+t[:,None]*np.array(U)),axis=1)-r;cost=float(np.square(np.maximum(0,.008-gap)).sum())*1000000;q=world@np.array(M.to_3x3()).T+np.array(M.translation);cost+=float(np.square(np.maximum(0,1.03-np.linalg.norm(q,axis=1))).sum())*100000
 p=np.array([E+V*(i/10) for i in range(1,10)]);T=M@hips.matrix_world;q=p@np.array(T.to_3x3()).T+np.array(T.translation);cost+=float(np.square(np.maximum(0,1.35-np.linalg.norm(q,axis=1))).sum())*100000
 fittingkey=('actual coat fittings',f)
 if fittingkey not in rig.CACHE:
  points=[];dg=bpy.context.evaluated_depsgraph_get()
  for ob in [o for o in O if o.name.startswith(('Parka patch pocket','Coat zip','Brass coat fastening'))]:
   ev=ob.evaluated_get(dg);me=ev.to_mesh();points.extend(ev.matrix_world@v.co for v in me.vertices);ev.to_mesh_clear()
  rig.CACHE[fittingkey]=np.array(points)
 fitting=rig.CACHE[fittingkey]@np.array(inv.to_3x3()).T+np.array(inv.translation);t=np.clip((fitting-np.array(E))@np.array(V)/V.length_squared,0,1);radius=.065+(.05-.065)*t;clearance=np.linalg.norm(fitting-(np.array(E)+t[:,None]*np.array(V)),axis=1)-radius;cost+=float(np.square(np.maximum(0,.006-clearance)).sum())*100000000
 # Every Sun component remains an independent obstacle through the whole film,
 # including release and transfer. The authored cavity needs no exemption.
 if True:
  from body_contact_instrument import from_arrays,depth
  # Construction-space C surface is immutable for each profile. Parity applied
  # to ray endpoints costs little and prevents a neighboring spike entering it.
  ck=('single surface solid',side,u,opened)
  if ck not in rig.CACHE:
   tri=[]
   for i in range(ARC):
    for j in range(RING):a=i*RING+j;b=i*RING+(j+1)%RING;tri.extend([(a,b,b+RING),(a,b+RING,a+RING)])
   for j in range(1,RING-1):tri.append((0,j+1,j));tri.append((ARC*RING,ARC*RING+j,ARC*RING+j+1))
   rig.CACHE[ck]=from_arrays([Vector(v) for v in cloud],tri)
  pk=('sun forearm obstacles',f)
  if pk not in rig.CACHE:
   points=[]
   for ob in [o for o in O if o.name.startswith('Sun ray') or o.name in ['Hammered brass sun disk','Sun suspension wire']]:
    vertices=[ob.matrix_world@v.co for v in ob.data.vertices];points.extend(vertices)
    points.extend((vertices[e.vertices[0]]+vertices[e.vertices[1]])/2 for e in ob.data.edges)
   rig.CACHE[pk]=np.array(points)
  local=(rig.CACHE[pk]-np.array(G))@np.array(Q.to_matrix());solid=rig.CACHE[ck];minimum=np.array(solid['min']);maximum=np.array(solid['max']);near=local[np.all((local>=minimum)&(local<=maximum),axis=1)]
  for point in near:cost+=depth(Vector(point),solid)**2*100000000
  pp=rig.CACHE[pk]@np.array(inv.to_3x3()).T+np.array(inv.translation);t=np.clip((pp-np.array(E))@np.array(V)/V.length_squared,0,1);radius=.065+(.05-.065)*t;clearance=np.linalg.norm(pp-(np.array(E)+t[:,None]*np.array(V)),axis=1)-radius;cost+=float(np.square(np.maximum(0,.008-clearance)).sum())*100000000
  t=np.clip((pp-np.array(SH))@np.array(U)/U.length_squared,0,1);radius=.086+(.065-.086)*t;clearance=np.linalg.norm(pp-(np.array(SH)+t[:,None]*np.array(U)),axis=1)-radius;cost+=float(np.square(np.maximum(0,.008-clearance)).sum())*100000000
 fw=V.normalized();angle=math.degrees(fw.angle(h));cost+=max(0,angle-45)**2*1000000+angle*angle*.002;return cost

rig.ensure=ensure;rig.pad_pose=pad_pose;rig.safety_cost=safety_cost
# The original arm solver keys the old compartment objects; retain tiny editable
# nonrendered datum empties with their names so only actual single skin renders.
original_ensure=ensure
def setup():
 original_ensure();O=bpy.data.objects
 for side in [-1,1]:
  for kind,num in [('finger',len(rig.FINGER_ANGLES)),('thumb',len(rig.THUMB_ANGLES))]:
   for i in range(num):
    name=f'BODY {kind} compartment {side} pad {i}'
    if name not in O:rig.empty(name,O['BODY authored grip frame '+str(side)])
rig.ensure=setup

def install(samples=None):
 S=bpy.context.scene;assert not S.get('body_physical_revision'), 'Start from the source build or preserved control; physical install is a one-time authored bake.'
 samples=samples or [1+k*.5 for k in range(767)];support.ensure();rig.ensure();rows=[];supportrows=[];stats=[]
 for k,f in enumerate(samples):
  S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();supportrows.append(support.pose(f))
  if k%96==0:print('BODY_SUPPORT_BAKE',f,flush=True)
 paths={}
 for side in [-1,1]:
  paths[side],trace=planner.path(rig,side,samples);stats.extend(trace)
 chosen={(side,f):pose for side in [-1,1] for f,pose in zip(samples,paths[side])};oldframe=rig.frame
 def authored_frame(side,f):
  pose=chosen[(side,f)];return pose['G'],pose['Q'],pose['u'],pose['opened']
 rig.frame=authored_frame
 for k,f in enumerate(samples):
  S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
  for side in [-1,1]:rows.append(rig.solve(side,f))
  # Retain the authored soft safety cords while their existing endpoints follow
  # the corrected coat/placard transforms. No dynamic cord/tension claim.
  O=bpy.data.objects;man=O['WEATHERMAN master root'];inv=man.matrix_world.inverted();hips=O['Pelvis pivot'];sign=O['dont-placard.svg EDITABLE SVG MASTER'];lift=rig.smooth((f-267)/18)-rig.smooth((f-323)/17)
  for side in [-1,1]:
   start=inv@(hips.matrix_world@Vector((side*.15,-.18,.95)));end=inv@(sign.matrix_world@Vector((side*.51,-.04,.1)));middle=(start+end)/2;middle.y-=.06;middle.z-=.035+.08*lift
   for p,co in zip(O['Placard linen safety lanyard '+str(side)].data.splines[0].bezier_points,[start,middle,end]):p.co=co;p.keyframe_insert(data_path='co',frame=f)
  if k%96==0:print('SINGLE_SURFACE_BAKE',f,flush=True)
 rig.frame=oldframe
 controls=[O['Pelvis pivot']]+[O[p+str(side)] for side in [-1,1] for p in ['Anatomical hip ','Knee ','Shoulder ','Elbow ','BODY forearm roll ','BODY authored grip frame ']]
 data=[o.animation_data for o in controls]+[O['Wool mitten'+suf].data.shape_keys.animation_data for suf in ['', '.001']]
 for animation in data:
  if not animation or not animation.action:continue
  for layer in animation.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 S['body_physical_revision']='continuous-C-grasp-9';return rows,supportrows,stats

if __name__=='__main__':
 D=Path(bpy.data.filepath).parent;Q=D/'checks/joint-orientation/rebuild-control'/('grip-surface-v9-bounded' if '--bounded' in sys.argv else 'grip-surface-v9-full');Q.mkdir(exist_ok=True);sourcepaths=[Path(__file__),Path(rig.__file__),Path(support.__file__),Path(planner.__file__),Path(contact_geometry.__file__)];frozen={p.name:p.read_bytes() for p in sourcepaths};original_input_hash=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();samples=sorted(set([1,18,27,30,30.5,32,34,40,46,49.5,50,51,52,54,58,70,88,130,148.5,149,166.5,168,177,200,290,333,359,384]+[30+k*.5 for k in range(49)]+[270+k*.5 for k in range(25)])) if '--bounded' in sys.argv else [1+k*.5 for k in range(767)];src=Q/'source';src.mkdir(exist_ok=True)
 for name,contents in frozen.items():(src/name).write_bytes(contents)
 (Q/'input-and-source.json').write_text(json.dumps({'input_native_sha256':original_input_hash,'build_kind':'focused saved-native migration; original complete source rebuild is a separate gate','frames':samples,'source':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in src.iterdir()]},indent=2))
 try:rows,supportrows,stats=install(samples)
 except Exception as exc:
  import traceback
  (Q/'failed-build-receipt.json').write_text(json.dumps({'exception':repr(exc),'traceback':traceback.format_exc(),'native_saved':False},indent=2));raise
 bpy.context.scene.frame_set(149);bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Q/'scene.blend'));(Q/'joint-frames.json').write_text(json.dumps(rows,indent=2));(Q/'support-poses.json').write_text(json.dumps(supportrows,indent=2));src=Q/'source';src.mkdir(exist_ok=True)
 for name,contents in frozen.items():(src/name).write_bytes(contents)
 (Q/'path-planner-trace.json').write_text(json.dumps(stats,indent=2));(Q/'candidate-manifest.json').write_text(json.dumps({'native_sha256':hashlib.sha256((Q/'scene.blend').read_bytes()).hexdigest(),'input_native_sha256':original_input_hash,'source':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in src.iterdir()],'scope':'Bounded candidate, no physical acceptance.' if len(samples)<767 else '767 sampled candidate, audits pending.','frames':samples},indent=2));print('SINGLE_SURFACE_DONE',max(r['unreachable'] for r in rows),max(r['total_wrist_angle_deg'] for r in rows),flush=True)
