from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector
D=Path(bpy.data.filepath).parent;N=Path(bpy.data.filepath);S=bpy.data.scenes['Open Wide • editable manuscript stage'];bpy.context.window.scene=S;O=bpy.data.objects;rows=[]
for f in [249.5,249.75,250,10.5,10.75,11]:
 S.frame_set(int(f),subframe=f%1);bpy.context.view_layer.update();parts=[]
 for side,u,l in [('far',64,61),('near',66,62)]:
  U=O['knight.arm.'+side+'.upper'];L=O['knight.arm.'+side+'.lower'];H=O['knight.hand.'+side];parts.append({'side':side,'upper_mesh_to_elbow_gap':((U.matrix_world@Vector((u,0,0)))-L.matrix_world.translation).length,'lower_mesh_to_hand_gap':((L.matrix_world@Vector((l,0,0)))-H.matrix_world.translation).length,'upper_euler_z_deg':math.degrees(U.rotation_euler.z),'lower_euler_z_deg':math.degrees(L.rotation_euler.z)})
 rows.append({'frame':f,'actual_parts':parts})
report={'native_sha256':hashlib.sha256(N.read_bytes()).hexdigest(),'instrument_scope':'Bounded actual evaluation at two known Euler-wrap intervals, not new all-film density escalation. Original 767 tests sample endpoints and omit these quarter frames.','rows':rows,'maximum_actual_mesh_join_gap':max(max(p['upper_mesh_to_elbow_gap'],p['lower_mesh_to_hand_gap']) for r in rows for p in r['actual_parts']),'no_pose_correction_under_final_cap':True};report['quarter_frame_join_failure']=report['maximum_actual_mesh_join_gap']>.001
(D/'qa/temporal-wrap-witness.json').write_text(json.dumps(report,indent=2));S.frame_set(249,subframe=.75);S.render.filepath=str(D/'diagnostics/retained-failure-249.75.png');S.render.threads_mode='FIXED';S.render.threads=2;bpy.ops.render.render(write_still=True);print('RETAINED_TEMPORAL_JOIN_FAILURE',report['quarter_frame_join_failure'],report['maximum_actual_mesh_join_gap'])
