"""Read-only actual-mesh anatomical-frame audit, all six humans, integer+quarter+event times."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent;S=bpy.context.scene;O=bpy.data.objects
names=['Guide','Child 1','Child 2','Child 3','Girl red coat','Cleaner'];U=Vector((0,-1,0));Z=Vector((0,0,1));X=Vector((1,0,0))
plan=json.loads((D/'checks/planted-gait-plan.json').read_text());times=sorted(set([1+j*.125 for j in range(3065)]+[r['frame'] for r in plan]));rows=[];failures=[];elbow_failures=[];extremes={};caps={};elbow_baselines={}
def unit(v):return v.normalized() if v.length>1e-10 else Vector()
def angle(a,b):return math.degrees(math.acos(max(-1,min(1,unit(a).dot(unit(b))))))
def cap_local(ob):
 if ob.name not in caps:
  vs=[v.co.copy() for v in ob.data.vertices];lo=min(v.z for v in vs);hi=max(v.z for v in vs)
  caps[ob.name]=[sum((v for v in vs if abs(v.z-z)<1e-5),Vector())/sum(abs(v.z-z)<1e-5 for v in vs) for z in [lo,hi]]
 return caps[ob.name]
def ends(ob,near):
 p=[ob.matrix_world@v for v in cap_local(ob)];p.sort(key=lambda v:(v-near).length);return p

def extreme(name,metric,value,frame,side):
 key=name+'|'+metric
 if key not in extremes or value>extremes[key]['value']:extremes[key]={'actor':name,'metric':metric,'value':value,'frame':frame,'side':side}
for f in times:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update()
 for name in names:
  root=O[name+' locomotion'];inv=root.matrix_world.inverted();rot=inv.to_3x3();size=root.scale.x
  for side,suffix in [(-1,'left'),(1,'right')]:
   legname=name+' articulated leg '+suffix
   if legname in O:
    h=O[legname].matrix_world.translation;k=O[name+' knee '+suffix].matrix_world.translation;a=O[name+' level ankle '+suffix].matrix_world.translation
    shoe=O[('Girl polished shoe'+('' if suffix=='left' else '.001')) if name=='Girl red coat' else name+' shoe '+suffix];toe=unit(rot@(shoe.matrix_world.to_3x3()@U));up=unit(rot@(shoe.matrix_world.to_3x3()@Z));right=unit(toe.cross(up))
    hp,kp,ap=[inv@v for v in [h,k,a]];thigh=kp-hp;shin=ap-kp;axis=unit((hp-kp).cross(ap-kp));expected=unit(thigh.cross(toe));flex=angle(thigh,shin)
    posterior=-(shin-unit(thigh)*shin.dot(unit(thigh))).dot(unit(toe-unit(thigh)*toe.dot(unit(thigh))))
    signed=flex if posterior>=-1e-8 else -flex;error=angle(axis,expected) if axis.length and expected.length else 0
    d=ap-hp;proj=hp+d*((kp-hp).dot(d)/d.length_squared);anterior=(kp-proj).dot(unit(toe-unit(d)*toe.dot(unit(d))))
    upper=O[name+' trouser thigh '+suffix];lower=O[('Girl lower leg'+('' if suffix=='left' else '.001')) if name=='Girl red coat' else name+' trouser shin '+suffix]
    uc=ends(upper,h);lc=ends(lower,k);res=max((uc[0]-h).length,(uc[1]-k).length,(lc[0]-k).length,(lc[1]-a).length)
    shinup=unit(kp-ap);dorsi=math.degrees(math.atan2(shinup.dot(toe),shinup.dot(up)));inversion=math.degrees(math.atan2(shinup.dot(right),shinup.dot(up)));twist=math.degrees(math.atan2(toe.x,-toe.y))
    row={'frame':f,'actor':name,'side':suffix,'rig_side':suffix,'anatomical_side':('right' if side<0 else 'left'),'kind':'knee','hinge_direction_observable':flex>.1,'signed_flexion_deg':signed,'heel_flexion_posterior_m':posterior,'knee_anterior_to_hip_ankle_chord_m':anterior,'hinge_axis_error_to_toe_femur_plane_deg':error,'lr_lateral_normal_signed':axis.dot(-side*right),'lr_expected_sign':-side,'toe_yaw_relative_actor_deg':twist,'ankle_dorsiflexion_proxy_deg':dorsi,'ankle_frontal_tibia_tilt_toward_anatomical_right_deg':inversion,'hip_external_rotation_toe_proxy_deg':side*twist,'shoe_up_tilt_deg':angle(up,Z),'visible_mesh_landmark_residual_m':res,'hip_knee_ankle_world_m':[list(v) for v in [h,k,a]],'hinge_axis_actor_local':list(axis),'expected_axis_actor_local':list(expected),'toe_actor_local':list(toe),'thigh_length_actor_m':thigh.length,'shin_length_actor_m':shin.length}
    rows.append(row)
    if flex>.1 and (signed<-.1 or anterior<-1e-6 or error>1):failures.append({'frame':f,'actor':name,'side':suffix,'rig_side':suffix,'anatomical_side':('right' if side<0 else 'left'),'hinge_direction_observable':flex>.1,'signed_flexion_deg':signed,'axis_error_deg':error,'anterior_m':anterior})
    for metric,value in [('knee_axis_error_deg',error),('knee_flexion_deg',abs(signed)),('hip_toe_twist_deg',abs(twist)),('ankle_proxy_extreme_deg',max(abs(dorsi),abs(inversion)))]:extreme(name,metric,value,f,suffix)
   arm=O[name+(' left arm bank' if side<0 else ' right arm bank')]
   upper=next(o for o in arm.children_recursive if o.name.startswith(name+' coat sleeve'));lower=next(o for o in arm.children_recursive if o.name.startswith(name+' forearm sleeve'));palm=next(o for o in arm.children_recursive if o.name.startswith(name+' hand'))
   sw=arm.matrix_world.translation;uc=ends(upper,sw);ew=uc[1];lc=ends(lower,ew);ww=lc[1];pw=palm.matrix_world.translation;ai=arm.matrix_world.inverted();hh=ai@ew-ai@sw;ff=ai@ww-ai@ew
   el_axis=unit(hh.cross(ff));forward=unit(U-unit(hh)*U.dot(unit(hh)));el_forward=(ff-unit(hh)*ff.dot(unit(hh))).dot(forward)
   shoulder=unit(rot@(ew-sw));flex_sh=math.degrees(math.atan2(shoulder.dot(U),-shoulder.dot(Z)));abd_sh=math.degrees(math.atan2(side*shoulder.dot(X),math.sqrt(shoulder.dot(U)**2+shoulder.dot(Z)**2)))
   fingers=[o for o in arm.children_recursive if o.name.startswith(name+' finger')];finger_axes=[]
   for ob in fingers:
    p=ends(ob,ww);finger_axes.append(unit(p[1]-p[0]))
   fingeraxis=unit(sum(finger_axes,Vector())) if finger_axes else unit(palm.matrix_world.to_3x3()@Vector((0,0,-1)));wrist=angle(ww-ew,fingeraxis)
   key=(name,suffix)
   if key not in elbow_baselines:elbow_baselines[key]=el_axis.copy()
   canonical=unit(O[name+' elbow '+suffix].location.cross(O[name+' wrist '+suffix].location));elbowflex=angle(hh,ff);signed_elbow=elbowflex if el_axis.dot(canonical)>=0 else -elbowflex;hinge_error=angle(el_axis,canonical) if el_axis.length else 0
   if elbowflex>.1 and (signed_elbow<-.1 or hinge_error>1):elbow_failures.append({'frame':f,'actor':name,'rig_side':suffix,'anatomical_side':'right'if side<0 else'left','signed_flexion_deg':signed_elbow,'hinge_error_to_rest_humerus_plane_deg':hinge_error})
   drift=angle(el_axis,elbow_baselines[key]);foreaxis=unit(ww-ew);ref=arm.matrix_world.to_3x3()@U;palmnormal=palm.matrix_world.to_3x3()@U;ref=unit(ref-foreaxis*ref.dot(foreaxis));palmnormal=unit(palmnormal-foreaxis*palmnormal.dot(foreaxis));roll=math.degrees(math.atan2(foreaxis.dot(ref.cross(palmnormal)),ref.dot(palmnormal)))
   rows.append({'frame':f,'actor':name,'side':suffix,'rig_side':suffix,'anatomical_side':('right' if side<0 else 'left'),'kind':'elbow','signed_flexion_deg':signed_elbow,'hinge_error_to_rest_humerus_plane_deg':hinge_error,'hinge_direction_observable':elbowflex>.1,'flexion_deg':elbowflex,'anterior_flexion_component_actor_m':el_forward,'hinge_axis_humerus_parent_local':list(el_axis),'elbow_plane_drift_in_humerus_parent_deg':drift,'forearm_roll_measured_separately_deg':roll,'upper_arm_length_actor_m':(ew-sw).length/size,'forearm_length_actor_m':(ww-ew).length/size,'shoulder_flexion_proxy_deg':flex_sh,'shoulder_abduction_proxy_deg':abd_sh,'wrist_forearm_finger_axis_angle_deg':wrist,'uniform_arm_scale':list(arm.scale),'upper_forearm_cap_join_residual_m':(lc[0]-ew).length,'shoulder_elbow_wrist_palm_world_m':[list(v) for v in [sw,ew,ww,pw]],'articulation':'Fixed-length upper arm and distal forearm under explicit elbow control, plus independent wrist. Forearm roll measured separately from hinge plane; digit articulations remain mitten/fixed shapes.'})
   extreme(name,'elbow_flexion_deg',elbowflex,f,suffix)
   extreme(name,'shoulder_proxy_extreme_deg',max(abs(flex_sh),abs(abd_sh)),f,suffix)
 if f%48==0:print('ANATOMY_FRAME',f,'knee_failures',len(failures),flush=True)
report={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'anatomical_side_mapping':{'rig_left_negative_X':'anatomical_right','rig_right_positive_X':'anatomical_left','pelvis_anterior':'local -Y from coat/face construction','pelvis_superior':'local +Z','anatomical_right_axis':'anterior cross superior = local -X'},'actors':names,'elbow_signed_hinge_failures':elbow_failures,'elbow_signed_hinge_passed':not elbow_failures,'sample_times':len(times),'scope':'Actual rigid mesh cap centers checked against hip/knee/ankle rig landmarks. Signed knee flexion, heel posterior flexion, anterior pole, toe/femur plane and handed lateral axis in actor-local frames. Eighth frames plus quantized support samples. Axis1degree is a rig-plane consistency criterion, not a clinical joint range. Actual upper/forearm cap centers measured in transported humerus-parent frame with independent elbow and wrist controls. Modeled seated girl femur/knee/calf chain included despite film-camera skirt occlusion. Shoulder/hip/wrist/ankle proxy angles are reported for visual/anatomical review, not passed from arbitrary angle limits.','straight_knee_hinge_direction_unverified_samples':sum(x['kind']=='knee' and not x['hinge_direction_observable'] for x in rows),'moving_knee_direction_tested_samples':sum(x['kind']=='knee' and x['hinge_direction_observable'] for x in rows),'fixed_elbow_geometry_passed':all(x['anterior_flexion_component_actor_m']>0 and x['elbow_plane_drift_in_humerus_parent_deg']<1 and x['upper_forearm_cap_join_residual_m']<.00001 for x in rows if x['kind']=='elbow'),'knees_passed':not failures,'knee_failure_count':len(failures),'knee_failures':failures,'extremes':list(extremes.values()),'samples':rows,'unverified':['Seated girl modeled static hip/thigh/knee chain is occluded by skirt in film camera; requires isolated native underside view','Cleaner straight knees have no observable hinge direction; only straight alignment is measured','Independent finger-bone articulation within rigid or pose-key mitten geometry','Clinical plausibility of shoulder/hip/ankle proxy ranges; requires actual extreme-pose image review','Volumetric/internal character self-collision and continuous-time swept geometry']}
(D/'checks/anatomy-r4.json').write_text(json.dumps(report,indent=2));print('ANATOMY_DONE',len(failures),flush=True)
