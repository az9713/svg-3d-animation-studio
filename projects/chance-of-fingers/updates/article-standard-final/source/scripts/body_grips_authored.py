"""Authored stable mittens: no live prop booleans; constant pad solids and hand segment."""
import bpy,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
WRISTS={side:Vector((.10,.055,side*.018)) for side in [-1,1]};MCPS={side:Vector((.02,.055,side*.018)) for side in [-1,1]};LONGS={side:(MCPS[side]-WRISTS[side]).normalized() for side in [-1,1]};FOREARM=Vector((0,-.025,-.20));CACHE={}
FINGER_ANGLES=[65,35,5,-25,-55,-85];THUMB_ANGLES=[110,140,170]

def safety_cost(G,Q,side):
 O=bpy.data.objects;hips=O['Pelvis pivot'];inv=hips.matrix_world.inverted();SH=O['Shoulder '+str(side)].location;B=O['Elbow '+str(side)].location;W=inv@(G+Q@WRISTS[side]);D=W-SH;d=D.length;L1=B.length;L2=FOREARM.length
 if d>=L1+L2:return 1e6*(d-L1-L2)+100
 direction=D.normalized();h=(inv.to_3x3()@(Q@LONGS[side])).normalized();bend=-h+direction*h.dot(direction)
 if bend.length<1e-6:return 100
 bend.normalize();x=(L1*L1-L2*L2+d*d)/(2*d);E=SH+direction*x+bend*math.sqrt(max(0,L1*L1-x*x));U=E-SH;V=W-E;cost=0.;M=O['Ochre parka body'].matrix_world.inverted();case='umbrella' if side==1 else ('sun' if CACHE.get('frame',1)<34 else 'shaft')
 pads=[(contact(case,math.pi/2,0,.035),Vector((.035,.065,.055)))]+[(contact(case,math.radians(a),side*.018,.018),Vector((.018,.035,.043))) for a in FINGER_ANGLES]+[(contact(case,math.radians(a),-side*.03 if side==1 else 0,.023),Vector((.023,.025,.028))) for a in THUMB_ANGLES]+[((WRISTS[side],Quaternion()),Vector((.045,.042,.045))),((Vector((.08,.055,side*.018)),Quaternion()),Vector((.04,.035,.04)))]
 pointkey=('closed hand point cloud',case,side)
 if pointkey not in CACHE:
  dirs=np.array([(math.sin(j*math.pi/12)*math.cos(i*math.pi/8),math.sin(j*math.pi/12)*math.sin(i*math.pi/8),math.cos(j*math.pi/12)) for j in range(13) for i in range(16)]);CACHE[pointkey]=np.concatenate([(dirs*np.array(scale))@np.array(R.to_matrix()).T+np.array(P) for (P,R),scale in pads])
 world=CACHE[pointkey]@np.array(Q.to_matrix()).T+np.array(G);p=world@np.array(inv.to_3x3()).T+np.array(inv.translation);t=np.clip((p-np.array(SH))@np.array(U)/U.length_squared,0,1);r=.086+(.06-.086)*t;gap=np.linalg.norm(p-(np.array(SH)+t[:,None]*np.array(U)),axis=1)-r;cost+=float(np.square(np.maximum(0,.008-gap)).sum())*1000000;q=world@np.array(M.to_3x3()).T+np.array(M.translation);cost+=float(np.square(np.maximum(0,1.03-np.linalg.norm(q,axis=1))).sum())*100000
 if side==-1 and CACHE.get('frame',1)<=30:
  raykey=('sun obstacle vertices',CACHE.get('frame',1))
  if raykey not in CACHE:CACHE[raykey]=np.array([o.matrix_world@v.co for o in O if o.name.startswith('Sun ray') and o.name!='Sun ray.009' for v in o.data.vertices])
  prop=(CACHE[raykey]-np.array(G))@np.array(Q.to_matrix())
  for (P,R),scale in pads:
   local=(prop-np.array(P))@np.array(R.to_matrix());rho=np.linalg.norm(local/np.array(scale),axis=1);cost+=float(np.square(np.maximum(0,1.02-rho)).sum())*10000000
 p=np.array([E+V*(i/10) for i in range(1,10)]);T=M@hips.matrix_world;q=p@np.array(T.to_3x3()).T+np.array(T.translation);cost+=float(np.square(np.maximum(0,1.35-np.linalg.norm(q,axis=1))).sum())*100000
 fw=V.normalized();angle=math.degrees(fw.angle(h));cost+=max(0,angle-45)**2*1000000+angle*angle*.002
 return cost

def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def empty(name,parent):o=bpy.data.objects.new(name,None);bpy.context.scene.collection.objects.link(o);o.parent=parent;return o
def continuous(q,key):
 q=q.copy();old=CACHE.get(('quaternion',key))
 if old is not None and q.dot(old)<0:q.negate()
 CACHE[('quaternion',key)]=q.copy();return q

def basis(X,Z):Y=Z.cross(X).normalized();X=Y.cross(Z).normalized();return Matrix((X,Y,Z)).transposed().to_quaternion()
def power_frame(G,Z,side,key):
 O=bpy.data.objects;man=O['WEATHERMAN master root'];SH=O['Shoulder '+str(side)].matrix_world.translation;L1=O['Elbow '+str(side)].location.length;L2=FOREARM.length;handL=(MCPS[side]-WRISTS[side]).length;K=MCPS[side]-LONGS[side]*(L2+handL);D=G-SH+Z*K.z;DP=D-Z*D.dot(Z);rad=math.hypot(K.x,K.y);gamma=math.atan2(K.y,K.x);A=DP.length
 if A<1e-8:DP=man.matrix_world.to_3x3()@Vector((0,-1,0));DP-=Z*DP.dot(Z);A=DP.length
 dhat=DP.normalized();normal=Z.cross(dhat).normalized();c=(L1*L1-D.length_squared-rad*rad)/(2*rad*A);cc=max(-1,min(1,c));ss=math.sqrt(max(0,1-cc*cc));previous=CACHE.get(('power previous',side,key));candidates=[]
 for sign in [-1,1]:
  T=dhat*cc+normal*(sign*ss);baseX=Quaternion(Z,-gamma)@T
  for degrees in [0,-15,15,-30,30,-45,45,-60,60,-90,90,180]:
   X=Quaternion(Z,math.radians(degrees))@baseX;Q=basis(X,Z);E=G+Q@K;el=(E-SH).normalized();localX=(man.matrix_world.inverted().to_3x3()@X).normalized();forward=(man.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();out=(man.matrix_world.to_3x3()@Vector((side,0,0))).normalized();score=.8*el.dot(forward)+.25*el.dot(out)
   if (G+Q@WRISTS[side]-SH).length>=L1+L2-.0001:continue
   if previous is not None:score+=4*localX.dot(previous)
   score-=10*safety_cost(G,Q,side);candidates.append((score,Q,localX,c))
 assert candidates,('No physically reachable grip frame',CACHE.get('frame'),side,key,list(G))
 _,Q,localX,c=max(candidates,key=lambda row:row[0]);CACHE[('power previous',side,key)]=localX;return Q,abs(c)<=1

def sun_grip():
 O=bpy.data.objects;ray=O['Sun ray.009'];Z=(ray.matrix_world.to_3x3()@Vector((0,0,1))).normalized();G=ray.matrix_world.translation+Z*.035;return G,Z

def frame(side,f):
 O=bpy.data.objects
 if side==1:
  prop=O['Umbrella grip'];G=prop.matrix_world.translation.copy();Z=(prop.matrix_world.to_3x3()@Vector((0,0,-1))).normalized();Q,possible=power_frame(G,Z,side,'umbrella');return G,Q,0.,0.
 if f<=34:
  sunG,sunZ=sun_grip();G=sunG if f<=30 else sunG+sunZ*(.10*smooth((f-30)/4));Q,_=power_frame(G,sunZ,side,'sun' if f<=30 else 'sun release');return G,Q,0.,0.
 sign=O['dont-placard.svg EDITABLE SVG MASTER'];a=Vector((-.19,.18,-.27));b=Vector((0,0,-.10));direction=(b-a).normalized();woodG=sign.matrix_world@(a+direction*.07);woodZ=-(sign.matrix_world.to_3x3()@direction).normalized();woodQ,_=power_frame(woodG,woodZ,side,'placard');woodY=woodQ@Vector((0,1,0))
 if f<=46:
  sunG,sunZ=sun_grip()
  t=smooth((f-34)/12);bow=O['WEATHERMAN master root'].matrix_world.to_3x3()@Vector((0,-.03,.12));G=(sunG+sunZ*.10).lerp(woodG+woodY*.03,t)+bow*math.sin(math.pi*t);Z=sunZ.lerp(woodZ,t).normalized();Q,_=power_frame(G,Z,side,'free transfer')
 elif f<=50:G=woodG+woodY*(.03*(1-smooth((f-46)/4)));Q,_=power_frame(G,woodZ,side,'placard approach')
 else:G=woodG;Q=woodQ
 amount=smooth((f-34)/12);opened=smooth((f-34)/4)*(1-smooth((f-50)/4));return G,Q,amount,opened

def canonical(name,G,Q):
 O=bpy.data.objects;ob=O[name];me=ob.data;vs=[Q.inverted()@(ob.matrix_world@v.co-G) for v in me.vertices];me.calc_loop_triangles();tri=[tuple(t.vertices) for t in me.loop_triangles];return BVHTree.FromPolygons(vs,tri,all_triangles=True)
def qpad(n):
 Z=Vector((0,0,1));Y=Z.cross(n).normalized();Z=n.cross(Y).normalized();return Matrix((n,Y,Z)).transposed().to_quaternion()
def contact(case,phi,z,radius):
 d=Vector((math.cos(phi),math.sin(phi),0));origin=Vector((0,0,z))
 if case in ['shaft','sun']:
  targetR=.025 if case=='shaft' else .014;q=origin+d*targetR;n=d
 else:
  # Authored axisymmetric envelope of the immutable native grip profile. This
  # supports every azimuth during a power-grip roll without a live prop cutter.
  rr=.04*math.sqrt(max(0,1-(z/.075)**2));n=Vector((rr*d.x/(.04**2),rr*d.y/(.04**2),z/(.075**2))).normalized();nr=math.hypot(n.x,n.y);profile=CACHE['umbrella profile'];_,rho,zz=max((math.hypot(v.x,v.y)*nr+v.z*n.z,math.hypot(v.x,v.y),v.z) for v in profile);q=Vector((rho*d.x,rho*d.y,zz))
 return q+n*radius,qpad(n)

def prepare():
 if 'umbrella profile' in CACHE:return
 prop=bpy.data.objects['Umbrella grip'];scale=prop.scale.copy();CACHE['umbrella profile']=[Vector((v.co.x*scale.x,v.co.y*scale.y,-v.co.z*scale.z)) for v in prop.data.vertices]

def sphere(name,parent,scale,material):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12);o=bpy.context.object;o.name=name;o.parent=parent;o.scale=scale;o.data.materials.append(material);o.rotation_mode='QUATERNION'
 for p in o.data.polygons:p.use_smooth=True
 return o

def ensure():
 O=bpy.data.objects
 if O.get('BODY authored grip frame 1'):return
 umbrella=O['UMBRELLA common hinge'];shift=Vector((.05,-.05,.04))
 if not umbrella.get('_body_physical_staging'):
  for layer in umbrella.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      if fc.data_path=='location':
       amount=shift[fc.array_index]
       for kp in fc.keyframe_points:kp.co.y+=amount;kp.handle_left.y+=amount;kp.handle_right.y+=amount
       fc.update()
  umbrella.location+=shift;umbrella['_body_physical_staging']=list(shift);umbrella['physical_rest_staging']='Constant outward/anterior offset for neutral real power grip; native handle geometry unchanged.';bpy.context.scene.frame_set(bpy.context.scene.frame_current,subframe=bpy.context.scene.frame_subframe);bpy.context.view_layer.update()
 sign=O['dont-placard.svg EDITABLE SVG MASTER']
 if not sign.get('_body_physical_staging'):
  for layer in sign.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      if fc.data_path=='location' and fc.array_index==1:
       for kp in fc.keyframe_points:kp.co.y-=.10;kp.handle_left.y-=.10;kp.handle_right.y-=.10
       fc.update()
  sign.location.y-=.10;sign['_body_physical_staging']=[0,-.10,0];sign['physical_rest_staging']='Constant forward offset clears coat and thighs; native SVG board and actual slanted handle unchanged.';bpy.context.scene.frame_set(bpy.context.scene.frame_current,subframe=bpy.context.scene.frame_subframe);bpy.context.view_layer.update()
 prepare()
 man=O['WEATHERMAN master root'];material=O['Wool mitten'].data.materials[0]
 for side,suf in [(-1,''),(1,'.001')]:
  roll=empty('BODY forearm roll '+str(side),O['Elbow '+str(side)]);roll.rotation_mode='QUATERNION';roll['axis']=list(FOREARM.normalized());roll['semantics']='Independent pronation/supination axis along actual constant elbow-to-wrist segment; elbow remains one hinge.'
  for label in ['Forearm','Forearm joint A','Forearm joint B']:O[label+suf].parent=roll
  fr=empty('BODY authored grip frame '+str(side),man);fr.rotation_mode='QUATERNION';w=empty('BODY authored wrist '+str(side),fr);w.location=WRISTS[side];m=empty('BODY middle MCP '+str(side),fr);m.location=MCPS[side];empty('BODY authored grip datum '+str(side),fr)
  hand=O['Wool mitten'+suf];hand.parent=fr;hand.scale=(.035,.065,.055);hand.rotation_mode='QUATERNION';hand.rotation_quaternion=Quaternion();hand['anatomical_side']='LEFT' if side==1 else 'RIGHT';hand['construction']='One palm, one three-pad curled four-finger compartment, one two-pad opposing thumb compartment, and cuff. Constant ellipsoid solids; no live prop boolean. Individual phalanges remain unmodeled.'
  pieces=[sphere('BODY finger compartment '+str(side)+' pad '+str(i),fr,(.018,.035,.043),material) for i in range(len(FINGER_ANGLES))]+[sphere('BODY thumb compartment '+str(side)+' pad '+str(i),fr,(.023,.025,.028),material) for i in range(len(THUMB_ANGLES))]+[sphere('BODY cuff '+str(side),fr,(.045,.042,.045),material)]
  pieces[-1].location=WRISTS[side]
  bridge=sphere('BODY continuous wrist bridge '+str(side),fr,(.04,.035,.04),material);bridge.location=(.08,.055,side*.018);pieces.append(bridge)
  for o in pieces:
   o['_body_grip_operand']=True;o.hide_render=True;mod=hand.modifiers.new('One authored mitten garment: '+o.name,'BOOLEAN');mod.operation='UNION';mod.solver='MANIFOLD';mod.object=o;mod.show_viewport=False

def pad_pose(side,u,opened,f):
 O=bpy.data.objects;suf='' if side==-1 else '.001';cases=('sun','shaft') if side==-1 else ('umbrella','umbrella');p0,q0=contact(cases[0],math.pi/2,0,.035);p1,q1=contact(cases[1],math.pi/2,0,.035);hand=O['Wool mitten'+suf];hand.location=p0.lerp(p1,u);hand.rotation_quaternion=q0.slerp(q1,u);H=LONGS[side];P=Vector((0,-1,0));R=H.cross(P)*(-1 if side==1 else 1)
 for kind,count,angles0,angles1,z,radius in [('finger',len(FINGER_ANGLES),FINGER_ANGLES,FINGER_ANGLES,side*.018,.018),('thumb',len(THUMB_ANGLES),THUMB_ANGLES,THUMB_ANGLES,-side*.03,.023)]:
  for i in range(count):
   a0=math.radians(angles0[i]);a1=math.radians(angles1[i])
   if side==1:a0=a1
   p0,q0=contact(cases[0],a0,(0 if side==-1 and kind=='thumb' else z),radius);p1,q1=contact(cases[1],a1,z,radius);closed=p0.lerp(p1,u);closedQ=q0.slerp(q1,u)
   if kind=='finger':op=MCPS[side]+H*(.005+.02*i);op.y=.07;tangent=H
   else:op=MCPS[side]+R*(.015+.025*i)-H*(.02 if i==0 else 0);op.y=.07;tangent=R
   on=Vector((0,1,0));openQ=Matrix((on,tangent,on.cross(tangent).normalized())).transposed().to_quaternion()
   if side==-1 and 50<f<54:
    orbit=([60+8*i for i in range(count)] if kind=='finger' else [100-5*i for i in range(count)])[i]
    if f<52:
     t=smooth((f-50)/2);d=Vector((math.cos(math.radians(orbit)),math.sin(math.radians(orbit)),0));mid=d*(.025+radius+.045);mid.z=z;pos=op.lerp(mid,t);rot=openQ.slerp(qpad(d),t)
    else:
     t=smooth((f-52)/2);angle=math.radians(orbit+(angles1[i]-orbit)*t);d=Vector((math.cos(angle),math.sin(angle),0));pos=d*(.025+radius+.045*(1-t));pos.z=z;rot=qpad(d)
   else:pos=closed.lerp(op,opened);rot=closedQ.slerp(openQ,opened)
   ob=O[f'BODY {kind} compartment {side} pad {i}'];ob.location=pos;ob.rotation_quaternion=rot

def solve(side,f):
 ensure();CACHE['frame']=f;O=bpy.data.objects;man=O['WEATHERMAN master root'];hips=O['Pelvis pivot'];shoulder=O['Shoulder '+str(side)];elbow=O['Elbow '+str(side)];G,Q,u,opened=frame(side,f);fr=O['BODY authored grip frame '+str(side)];fr.location=man.matrix_world.inverted()@G;fr.rotation_quaternion=continuous(man.matrix_world.to_quaternion().inverted()@Q,fr.name);pad_pose(side,u,opened,f)
 objects=[fr,O['Wool mitten'+('' if side==-1 else '.001')]]+[O[f'BODY {kind} compartment {side} pad {i}'] for kind,num in [('finger',len(FINGER_ANGLES)),('thumb',len(THUMB_ANGLES))] for i in range(num)]
 for ob in objects:
  for path in ['location','rotation_quaternion']:ob.keyframe_insert(data_path=path,frame=f)
 W=G+Q@WRISTS[side];A=shoulder.location.copy();B=elbow.location.copy();C=FOREARM;L1=B.length;L2=C.length;target=hips.matrix_world.inverted()@W;delta=target-A;distance=delta.length;d=min(L1+L2-.00001,max(.00001,distance));direction=delta.normalized();h_local=hips.matrix_world.inverted().to_3x3()@(Q@LONGS[side]);pole=-h_local;bend=pole-direction*pole.dot(direction)
 if bend.length<1e-5:
  pole=Vector((side*.4,-1,-.25));bend=pole-direction*pole.dot(direction)
 bend.normalize();x=(L1*L1-L2*L2+d*d)/(2*d);E=A+direction*x+bend*math.sqrt(max(0,L1*L1-x*x));U=(E-A).normalized();V=(target-E).normalized();axis=U.cross(V).normalized();restU=B.normalized();restAxis=restU.cross(Vector((0,-1,0))).normalized();rest=Matrix((restU,restAxis,restU.cross(restAxis))).transposed();posed=Matrix((U,axis,U.cross(axis))).transposed();shoulder.rotation_mode='QUATERNION';shoulder.rotation_quaternion=(posed@rest.transposed()).to_quaternion();neutral=C.rotation_difference(restU*C.length);elbow.rotation_mode='QUATERNION';elbow.rotation_quaternion=Quaternion(restAxis,U.angle(V))@neutral
 for ob in [shoulder,elbow]:ob.rotation_quaternion=continuous(ob.rotation_quaternion,ob.name);ob.keyframe_insert(data_path='rotation_quaternion',frame=f)
 h=(Q@LONGS[side]).normalized();rawP=Vector(O['Wool mitten'+('' if side==-1 else '.001')].get('authored_palmar_axis',tuple(-(O['Wool mitten'+('' if side==-1 else '.001')].rotation_quaternion@Vector((1,0,0))))));localP=(rawP-LONGS[side]*rawP.dot(LONGS[side])).normalized();p=(Q@localP).normalized();radial=h.cross(p)*(-1 if side==1 else 1);fw=(hips.matrix_world.to_3x3()@V).normalized();aa,bb,cc=fw.dot(h),fw.dot(p),fw.dot(radial);flex=-math.degrees(math.atan2(bb,aa));dev=-math.degrees(math.atan2(cc,math.hypot(aa,bb)));total=math.degrees(fw.angle(h))
 bpy.context.view_layer.update();axis=C.normalized();restP=Vector((0,-1,0));restP=(restP-axis*restP.dot(axis)).normalized();transport=h.rotation_difference(fw)@p;targetP=elbow.matrix_world.to_3x3().inverted()@transport;targetP=(targetP-axis*targetP.dot(axis)).normalized();twist=math.atan2(axis.dot(restP.cross(targetP)),restP.dot(targetP));old=CACHE.get(('roll angle',side),twist)
 while twist-old>math.pi:twist-=2*math.pi
 while twist-old< -math.pi:twist+=2*math.pi
 CACHE[('roll angle',side)]=twist;roll=O['BODY forearm roll '+str(side)];roll.rotation_quaternion=continuous(Quaternion(axis,twist),roll.name);roll.keyframe_insert(data_path='rotation_quaternion',frame=f);elbow['anatomical_rest_hinge_axis']=list(restAxis);elbow['neutral_forearm_alignment_quaternion']=list(neutral);elbow['forearm_roll']='Independent BODY forearm roll node, actual authored palm frame.'
 witness={'frame':f,'raw_side':side,'anatomical_side':'LEFT' if side==1 else 'RIGHT','unreachable':max(0,distance-L1-L2),'wrist_flex_extension_deg':flex,'radial_ulnar_deviation_deg':dev,'total_wrist_angle_deg':total,'forearm_roll_deg':math.degrees(twist),'elbow_positive_flex_deg':math.degrees(U.angle(V)),'hand_segment_length':(MCPS[side]-WRISTS[side]).length,'grip_open_amount':opened,'longitudinal_world':list(h),'palmar_world':list(p),'radial_thumb_world':list(radial)};return witness

if __name__=='__main__':
 from pathlib import Path
 import json,hashlib,sys
 sys.path.insert(0,str(Path(__file__).resolve().parent));import body_support_candidate as support
 D=Path(bpy.data.filepath).parent;Q=D/'checks/joint-orientation/rebuild-control/grip-authored-v16';Q.mkdir(exist_ok=True);rows=[];support.ensure();supportrows=[]
 samples=[1,18,27,30,30.5,32,34,40,46,49.5,50,51,52,54,58,70,88,130,149,166.5,168,177,200,290,333,359,384] if '--bounded' in sys.argv else [1+k*.5 for k in range(767)]
 for k,f in enumerate(samples):
  bpy.context.scene.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
  supportrows.append(support.pose(f));bpy.context.view_layer.update()
  for side in [-1,1]:rows.append(solve(side,f))
  if k%96==0:print('AUTHORED_GRIP_BAKE',f,flush=True)
 for name in ['Wool mitten','Wool mitten.001']:
  for mod in bpy.data.objects[name].modifiers:mod.show_viewport=True
 bpy.context.scene.frame_set(149);bpy.context.view_layer.update();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(Q/'scene.blend'));(Q/'joint-frames.json').write_text(json.dumps(rows,indent=2));(Q/'support-poses.json').write_text(json.dumps(supportrows,indent=2));print('AUTHORED_GRIP_TRIAL',max(r['unreachable'] for r in rows),max(r['total_wrist_angle_deg'] for r in rows),min(r['wrist_flex_extension_deg'] for r in rows),max(r['wrist_flex_extension_deg'] for r in rows),min(r['radial_ulnar_deviation_deg'] for r in rows),max(r['radial_ulnar_deviation_deg'] for r in rows),flush=True)
