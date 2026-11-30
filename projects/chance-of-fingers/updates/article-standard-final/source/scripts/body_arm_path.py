"""Continuous authored IK branch selection with immutable held prop targets.
Dynamic programming chooses a whole motion path; no phase reset or pose clipping.
"""
import bpy,math,numpy as np
from mathutils import Vector,Matrix,Quaternion

def geometry(rig,G,Q,side):
 O=bpy.data.objects;hips=O['Pelvis pivot'];man=O['WEATHERMAN master root'];A=O['Shoulder '+str(side)].location.copy();B=O['Elbow '+str(side)].location;C=rig.FOREARM;L1=B.length;L2=C.length;W=hips.matrix_world.inverted()@(G+Q@rig.WRISTS[side]);D=W-A;d=D.length
 if not abs(L1-L2)+.0001<d<L1+L2-.0001:return None
 direction=D.normalized();hlocal=(hips.matrix_world.inverted().to_3x3()@(Q@rig.LONGS[side])).normalized();bend=-hlocal+direction*hlocal.dot(direction)
 if bend.length<1e-7:return None
 bend.normalize();x=(L1*L1-L2*L2+d*d)/(2*d);E=A+direction*x+bend*math.sqrt(max(0,L1*L1-x*x));U=(E-A).normalized();V=(W-E).normalized();flex=U.angle(V);h=(Q@rig.LONGS[side]).normalized();fw=(hips.matrix_world.to_3x3()@V).normalized();wrist=h.angle(fw)
 if math.degrees(flex)>145 or math.degrees(wrist)>45:return None
 axis=U.cross(V).normalized();restU=B.normalized();restAxis=restU.cross(Vector((0,-1,0))).normalized();rest=Matrix((restU,restAxis,restU.cross(restAxis))).transposed();posed=Matrix((U,axis,U.cross(axis))).transposed();shoulder=(posed@rest.transposed()).to_quaternion();elbow=Quaternion(restAxis,flex)@C.rotation_difference(restU*C.length);hand=man.matrix_world.to_quaternion().inverted()@Q;p=(Q@Vector((0,-1,0))).normalized();p=(p-h*p.dot(h)).normalized();transport=h.rotation_difference(fw)@p;ew=hips.matrix_world.to_3x3()@shoulder.to_matrix()@elbow.to_matrix();tp=ew.inverted()@transport;ca=C.normalized();rp=Vector((0,-1,0));rp=(rp-ca*rp.dot(ca)).normalized();tp=(tp-ca*tp.dot(ca)).normalized();roll=math.atan2(ca.dot(rp.cross(tp)),rp.dot(tp));return {'shoulder':np.array(shoulder),'hand':np.array(hand),'roll':roll,'flex':flex,'wrist':wrist}

def held_target(rig,side,f):
 O=bpy.data.objects;man=O['WEATHERMAN master root']
 if side==1:
  ob=O['Umbrella grip'];return ob.matrix_world.translation.copy(),(ob.matrix_world.to_3x3()@Vector((0,0,-1))).normalized(),0.,0.,0.
 if f<=34:
  G,Z=rig.sun_grip()
  if f>30:G+=Z*(.10*rig.smooth((f-30)/4))
  return G,Z,0.,0.,0.
 sign=O['dont-placard.svg EDITABLE SVG MASTER'];a=Vector((-.19,.18,-.27));b=Vector((0,0,-.10));v=(b-a).normalized();wood=sign.matrix_world@(a+v*.07);Zwood=-(sign.matrix_world.to_3x3()@v).normalized()
 if f<=46:
  sun,Zsun=rig.sun_grip();t=rig.smooth((f-34)/12);G=(sun+Zsun*.10).lerp(wood,t)+(man.matrix_world.to_3x3()@Vector((0,-.03,.12)))*math.sin(math.pi*t);Z=Zsun.lerp(Zwood,t).normalized();approach=.03*t
 elif f<=50:G=wood;Z=Zwood;approach=.03*(1-rig.smooth((f-46)/4))
 else:G=wood;Z=Zwood;approach=0.
 return G,Z,rig.smooth((f-34)/12),rig.smooth((f-34)/4)*(1-rig.smooth((f-50)/4)),approach

def candidates(rig,side,f):
 rig.CACHE['frame']=f;O=bpy.data.objects;Gbase,Z,u,opened,approach=held_target(rig,side,f);SH=O['Shoulder '+str(side)].matrix_world.translation;L1=O['Elbow '+str(side)].location.length;K=rig.MCPS[side]+Vector((0,approach,0))-rig.LONGS[side]*(rig.FOREARM.length+(rig.MCPS[side]-rig.WRISTS[side]).length);D=Gbase-SH+Z*K.z;DP=D-Z*D.dot(Z);A=DP.length;rad=math.hypot(K.x,K.y)
 if A<1e-8:return []
 dhat=DP.normalized();normal=Z.cross(dhat).normalized();c=(L1*L1-D.length_squared-rad*rad)/(2*rad*A);cc=max(-1,min(1,c));ss=math.sqrt(max(0,1-cc*cc));gamma=math.atan2(K.y,K.x);out=[];seen=[]
 for sign in [-1,1]:
  X0=Quaternion(Z,-gamma)@(dhat*cc+normal*(sign*ss))
  for degrees in list(range(-60,61,5))+[-90,-75,75,90,180]:
   Q=rig.basis(Quaternion(Z,math.radians(degrees))@X0,Z)
   G=Gbase+Q@Vector((0,approach,0))
   if any(abs(Q.dot(old))>1-1e-8 for old in seen):continue
   seen.append(Q.copy());geo=geometry(rig,G,Q,side)
   if geo is None:continue
   cost=rig.safety_cost(G,Q,side);out.append({'G':G.copy(),'Q':Q.copy(),'u':u,'opened':opened,'cost':cost,**geo})
 return out

def path(rig,side,frames):
 layers=[];back=[];scores=None;stats=[]
 for k,f in enumerate(frames):
  bpy.context.scene.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();cur=candidates(rig,side,f);assert cur,('No reachable anatomically bounded arm candidates',side,f);Q=np.stack([p['shoulder'] for p in cur]);H=np.stack([p['hand'] for p in cur]);R=np.array([p['roll'] for p in cur]);F=np.array([p['flex'] for p in cur]);cost=np.array([p['cost'] for p in cur])
  if scores is None:scores=cost;back.append(None)
  else:
   prev=layers[-1];PQ=np.stack([p['shoulder'] for p in prev]);PH=np.stack([p['hand'] for p in prev]);PR=np.array([p['roll'] for p in prev]);PF=np.array([p['flex'] for p in prev]);dq=2*np.arccos(np.clip(np.abs(PQ@Q.T),0,1));dh=2*np.arccos(np.clip(np.abs(PH@H.T),0,1));dr=np.abs(np.arctan2(np.sin(PR[:,None]-R),np.cos(PR[:,None]-R)));df=np.abs(PF[:,None]-F);dt=f-frames[k-1];limit=math.radians(20)*dt/.5;valid=(dq<=limit)&(dh<=limit)&(dr<=limit)&(df<=limit);transition=(dq*dq+dh*dh+dr*dr+df*df)*10;total=scores[:,None]+transition;total[~valid]=np.inf;ids=np.argmin(total,axis=0);scores=cost+total[ids,np.arange(len(cur))];assert np.isfinite(scores).any(),('No continuous branch path',side,f,len(cur));back.append(ids)
  layers.append(cur);stats.append({'frame':f,'side':side,'candidates':len(cur),'reachable_path_nodes':int(np.isfinite(scores).sum()),'minimum_accumulated_proxy_cost':float(scores.min())})
  if k%96==0:print('ARM_PATH',side,f,len(cur),flush=True)
 index=int(np.argmin(scores));selected=[None]*len(frames)
 for k in range(len(frames)-1,-1,-1):
  selected[k]=layers[k][index]
  if k:index=int(back[k][index])
 return selected,stats
