import bpy,sys,json,math,csv,hashlib
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];kind,phase=args[:2]
N=Path(bpy.data.filepath);D=N.parent if phase=='after' else N.parent.parent.parent
# Frozen paths preserve the native basename and source directory.
if phase=='before':D=N.parents[3]
Q=D/'checks'/'joint-orientation';Q.mkdir(parents=True,exist_ok=True)
O=bpy.data.objects;S=bpy.context.scene
rows=[];landmarks=[]
def v(o):return o.matrix_world.translation.copy()
def pt(o,p):return o.matrix_world@Vector(p)
def angle(a,b):return math.degrees(a.angle(b)) if a.length*b.length>1e-12 else 0
def signed(a,b,axis):return math.degrees(math.atan2(a.cross(b).dot(axis.normalized()),a.dot(b)))
for k in range(767):
 f=1+k*.5;S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
 if kind=='fingers':
  man=O['WEATHERMAN master root'];hips=O['Pelvis pivot'];right=man.matrix_world.to_3x3()@Vector((1,0,0));ant=man.matrix_world.to_3x3()@Vector((0,-1,0))
  for side,suffix in [(-1,''),(1,'.001')]:
   knee=O['Knee '+str(side)];H=pt(hips,(side*.115,0,.57));K=v(knee);A=pt(knee,(0,-.015,-.25));upper=K-H;lower=A-K
   thighH=v(O['Trouser thigh joint A'+suffix]);thighK=v(O['Trouser thigh joint B'+suffix]);upper=thighK-thighH;boot=O['Heavy black boot'+suffix]
   B=pt(boot,(0,-.16,0));heel=pt(boot,(0,.16,0));sh=O['Shoulder '+str(side)];el=O['Elbow '+str(side)];SH=v(sh);E=v(el);W=pt(el,(0,-.03,-.23))
   rest=el.location.copy();anterior=Vector((0,-1,0));restaxis=rest.cross(anterior).normalized();localfore=el.rotation_quaternion@Vector((0,-.03,-.23));normal=rest.cross(localfore)
   hingealign=abs(normal.normalized().dot(restaxis)) if normal.length>1e-9 else 1
   u=max(0,min(1,(f-30)/20));u=u*u*(3-2*u)
   target=pt(O['UMBRELLA common hinge'],(0,0,-.11)) if side==1 else pt(O['dont-placard.svg EDITABLE SVG MASTER'],(-.19,.18,-.27)).lerp(pt(O['SUN pendulum pivot'],(0,-.05,-.81)),1-u)
   rows.append(dict(frame=f,actor='Forecaster',side=side,elbow_rest_hinge_alignment=hingealign,elbow_signed_rest_hinge_flex=signed(rest,localfore,restaxis),held_prop_contact_error=(W-target).length,knee_flex_deg=signed(upper,lower,right),hip_mesh_gap=(H-thighH).length,knee_mesh_gap=(K-thighK).length,thigh_length=upper.length,shin_length=lower.length,elbow_flex_deg=angle(E-SH,W-E),ankle_toe_anterior_dot=(B-heel).normalized().dot(ant),ankle_target_error=(A-pt(man,(side*.115,-.045,.14))).length))
   if f in [1,88,130,154,177,290,384]:landmarks.append(dict(frame=f,side=side,H=list(H),K=list(K),A=list(A),shoulder=list(SH),elbow=list(E),wrist=list(W),thigh_mesh_H=list(thighH),thigh_mesh_K=list(thighK)))
 elif kind=='knight':
  for side in ['far','near']:
   up=O['knight.leg.'+side+'.upper'];lo=O['knight.leg.'+side+'.lower'];boot=O['knight.boot.'+side];H=v(up);K=v(lo);A=v(boot)
   bootmesh=next(o for o in boot.children if o.type=='MESH');toe=pt(bootmesh,max(bootmesh.data.vertices,key=lambda v:(v.co.x,-v.co.y)).co);heel=pt(bootmesh,min(bootmesh.data.vertices,key=lambda v:(v.co.x,v.co.y)).co)
   artworktoe=toe.copy();artworktoe.z=0
   U=pt(up,(57,0,0));L=pt(lo,(57,0,0));SH=v(O['knight.arm.'+side+'.upper']);E=v(O['knight.arm.'+side+'.lower']);W=v(O['knight.hand.'+side]);axis=Vector((0,0,-1));upper=K-H;lower=A-K
   # Native picture XY is (screen x,-screen y); flex positive is anterior knee, posterior heel.
   rows.append(dict(frame=f,actor='Knight',side=side,actual_artwork_heel_to_toe_anterior_dot=(toe-heel).normalized().dot(Vector((1,0,0))),actual_artwork_brace_tooth_error=((artworktoe-Vector((674,-443,0))).length if side=='near' and 139<=f<=215 else 0),far_boot_stock_in_front_of_greave=(min(o.location.z for o in boot.children)-max(o.location.z for o in lo.children) if side=='far' else 0),upper_arm_length=(E-SH).length,forearm_length=(W-E).length,upper_arm_mesh_join_gap=(pt(O['knight.arm.'+side+'.upper'],(64 if side=='far' else 66,0,0))-E).length,forearm_to_hand_gap=(pt(O['knight.arm.'+side+'.lower'],(61 if side=='far' else 62,0,0))-W).length,shaft_grip_error=((W-pt(O['lance'],(-34 if side=='far' else 26,0,0))).length if 133<=f<=248 else 0),brace_tooth_error=((pt(boot,(24,-7,0))-Vector((674,-443,0))).length if side=='near' and 139<=f<=215 else 0),knee_flex_deg=signed(upper,lower,axis),hip_mesh_gap=0,knee_mesh_gap=(U-K).length,thigh_length=upper.length,shin_length=lower.length,elbow_flex_deg=angle(E-SH,W-E),ankle_toe_anterior_dot=(pt(boot,(24,0,0))-A).normalized().dot(Vector((1,0,0))),ankle_target_error=(L-A).length))
   if f in [1,88,130,139,181,215,248,290,384]:landmarks.append(dict(frame=f,side=side,H=list(H),K=list(K),A=list(A),shoulder=list(SH),elbow=list(E),wrist=list(W)))
 else:
  shoulders=[o for o in O if o.type=='EMPTY' and o.name.endswith(' shoulder')]
  for sh in shoulders:
   prefix=sh.name[:-len(' shoulder')];el=O.get(prefix+' elbow');ha=O.get(prefix+' hand contact')
   if not el or not ha:continue
   H=v(sh);E=v(el);W=v(ha);root=sh.parent;axis=root.matrix_world.to_3x3()@Vector((0,1,0));upper=E-H;lower=W-E
   rig=O.get(prefix+' continuous cloth rig');bonegap=0
   if rig:bonegap=(pt(rig,rig.pose.bones['forearm'].head)-E).length
   rows.append(dict(frame=f,actor=root.name,side=prefix.split()[-1],elbow_flex_deg=signed(upper,lower,axis),upper_length_actor_units=upper.length/root.matrix_world.to_scale().x,fore_length_actor_units=lower.length/root.matrix_world.to_scale().x,upper_length=upper.length,fore_length=lower.length,cloth_elbow_gap=bonegap,knee_status='NOT_MODELLED: rigid hip-to-boot SVG card'))
   if f in [309,311,316,318,321]:landmarks.append(dict(frame=f,actor=root.name,side=prefix.split()[-1],shoulder=list(H),elbow=list(E),hand=list(W),hip=[list(v(o)) for o in root.children if o.name.endswith(' hip')]))
keys=sorted(set().union(*(r.keys() for r in rows)))
with (Q/(phase+'-metrics.csv')).open('w',newline='') as out:
 w=csv.DictWriter(out,fieldnames=keys);w.writeheader();w.writerows(rows)
summary={'kind':kind,'phase':phase,'native':str(N),'native_sha256':hashlib.sha256(N.read_bytes()).hexdigest(),'sample_count':767,'frames':'1..384 inclusive in 0.5 frame increments','rows':len(rows),'metrics':{},'limits':[]}
for key in keys:
 vals=[r for r in rows if isinstance(r.get(key),(int,float)) and key not in ['frame','side']]
 if vals:summary['metrics'][key]={'minimum':min(r[key] for r in vals),'maximum':max(r[key] for r in vals),'minimum_row':min(vals,key=lambda r:r[key]),'maximum_row':max(vals,key=lambda r:r[key])}
summary['limits']=['Knee sign is computed in the actor rest frame, not a global Euler range.','Shoulder and elbow landmark connectivity is measured; multi-axis biological range and wrist pronation are not fully modelled.','Layered 2D art has no volumetric anatomical skeleton.' if kind!='fingers' else 'R4 giant hand shape keys have no biological skeletal axis certificate. R5 thumb CMC opposition remains UNVERIFIED.']
(Q/(phase+'-metrics.json')).write_text(json.dumps(summary,indent=2));(Q/(phase+'-landmarks.json')).write_text(json.dumps(landmarks,indent=2));print(json.dumps(summary,indent=2))
