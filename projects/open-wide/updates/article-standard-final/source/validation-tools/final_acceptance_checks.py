from pathlib import Path
import bpy,sys,json,math,hashlib
from mathutils import Vector
N=Path(bpy.data.filepath);D=N.parent;sys.path.insert(0,str(D));from motion import pose,ik
S=bpy.data.scenes['Open Wide • editable manuscript stage'];bpy.context.window.scene=S;O=bpy.data.objects;rows=[];errors=[];previous={};steps=[]
def signed(a,b):return math.degrees(math.atan2(a.x*b.y-a.y*b.x,a.dot(b)))
for k in range(767):
 f=1+k*.5;S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();expected=pose(f)
 for name,p in expected.items():
  o=O[name];err=math.hypot(o.location.x-p[0],o.location.y+p[1]);errors.append(err)
  a=o.rotation_euler.z
  if name in previous:steps.append({'frame':f,'group':name,'rotation_step_deg':abs(math.degrees(a-previous[name]))})
  previous[name]=a
 for side in ['far','near']:
  up=O['knight.leg.'+side+'.upper'];lo=O['knight.leg.'+side+'.lower'];boot=O['knight.boot.'+side];h=up.matrix_world.translation;knee=lo.matrix_world.translation;a=boot.matrix_world.translation;U=Vector((knee.x-h.x,-knee.y+h.y));V=Vector((a.x-knee.x,-a.y+knee.y));flex=signed(U,V)
  mesh=next(x for x in boot.children if x.type=='MESH');toe=max(mesh.data.vertices,key=lambda v:(v.co.x,-v.co.y)).co;heel=min(mesh.data.vertices,key=lambda v:(v.co.x,v.co.y)).co;forward=(toe-heel).normalized().dot(Vector((1,0,0)))
  actualtoe=mesh.matrix_world@toe;brace=math.hypot(actualtoe.x-674,actualtoe.y+443) if side=='near' and 139<=f<=215 else 0
  rows.append({'frame':f,'side':side,'signed_knee_flex':flex,'thigh':U.length,'shin':V.length,'actual_toe_anterior_dot':forward,'actual_brace_error':brace,'toe_local':list(toe),'heel_local':list(heel)})
# Unsaved instrument controls distinguish a reverse branch and reversed artwork.
h=(0,0);a=(75,70);valid=ik(h,a,57,57,-1)[0];bad=ik(h,a,57,57,1)[0]
def flex2(k):return signed(Vector(k),Vector((a[0]-k[0],a[1]-k[1])))
controls={'correct_knee_branch_positive':flex2(valid)>0,'reverse_branch_detected_negative':flex2(bad)<0,'reversed_actual_toe_vector_detected':(-Vector((44,0,0))).dot(Vector((1,0,0)))<0,'scope':'Synthetic signed-plane and actual artwork-direction controls, unsaved. No biological elbow/palm certificate.'}
report={'native_sha256':hashlib.sha256(N.read_bytes()).hexdigest(),'frames':767,'rows':rows,'controls':controls,'maximum_native_to_source_position_error':max(errors),'worst_native_half_step':sorted(steps,key=lambda x:x['rotation_step_deg'],reverse=True)[:15],'knee_direction_pass':all(x['signed_knee_flex']>0 for x in rows),'actual_boot_direction_pass':all(x['actual_toe_anterior_dot']>.99999 for x in rows),'actual_boot_brace_pass':all(x['actual_brace_error']<.001 for x in rows),'fixed_leg_length_pass':all(abs(x['thigh']-57)<.001 and abs(x['shin']-57)<.001 for x in rows),'scope':'Actual saved-native projected motion in the manuscript plane. Head/shoulder/wrist/elbow biological axial orientation, palm mechanics, 3D selfcollision and force dynamics UNVERIFIED. Editable outlined fist is a planar shape, not articulated phalanges.'}
report['passed_projected_controls']=all(controls[k] for k in controls if k!='scope') and all(report[k] for k in ['knee_direction_pass','actual_boot_direction_pass','actual_boot_brace_pass','fixed_leg_length_pass']) and max(errors)<.001
(D/'qa/final-native-controls.json').write_text(json.dumps(report,indent=2));print('FINAL_PROJECTED_CONTROLS',report['passed_projected_controls']);assert report['passed_projected_controls']

