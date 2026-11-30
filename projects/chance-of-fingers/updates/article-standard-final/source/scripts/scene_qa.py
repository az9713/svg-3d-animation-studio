"""Reopen the actual delivery scene and audit every frame's transforms."""
import bpy,bmesh,json,math,hashlib,numpy as np,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;O=bpy.data.objects
root=O['GLOBE assembly anchored station + man'];stage=O['MINIATURE fixed stage'];man=O['WEATHERMAN master root'];house=O['Teal chalet'];snow=[o for o in O if o.name.startswith('Snowflake ')]
S.frame_set(1);base_man=stage.matrix_world.inverted()@man.matrix_world;base_house=stage.matrix_world.inverted()@house.matrix_world
min_clearance=99;felt_clearance=99;anchor_error=0;max_outside=-99;lag_distance=0;upward_after_300=0;snow_rest_end=0;prior=None;drift=[]
prop_errors={'umbrella':0.,'sun_first_30_frames':0.,'placard_from_frame_50':0.}
skin_vertices={name:np.array([tuple(v.co) for v in O[name].data.vertices]) for name in ['CHILD continuous palm index and fingers']}
skin_clearance={name:99. for name in skin_vertices};board_low=99.;board_outer=-99.
skin_pose_cache={};depsgraph=bpy.context.evaluated_depsgraph_get()
umbrella_meshes=[o for o in O['UMBRELLA common hinge'].children_recursive if o.type=='MESH']
umbrella_vertices={o.name:np.array([tuple(v.co) for v in o.data.vertices]) for o in umbrella_meshes};umbrella_radius=0.
def transform_points(matrix,points):
 m=np.array(matrix);return points@m[:3,:3].T+m[:3,3]
for f in range(1,385):
    S.frame_set(f);bpy.context.view_layer.update()
    def glove(side):return O['BODY authored grip datum '+str(side)].matrix_world.translation
    prop_errors['umbrella']=max(prop_errors['umbrella'],(glove(1)-O['UMBRELLA common hinge'].matrix_world@Vector((0,0,-.11))).length)
    if f<=30:prop_errors['sun_first_30_frames']=max(prop_errors['sun_first_30_frames'],(glove(-1)-O['Sun ray.009'].matrix_world@Vector((0,0,.035))).length)
    if f>=50:prop_errors['placard_from_frame_50']=max(prop_errors['placard_from_frame_50'],(glove(-1)-O['dont-placard.svg EDITABLE SVG MASTER'].matrix_world@(Vector((-.19,.18,-.27))+(Vector((0,0,-.10))-Vector((-.19,.18,-.27))).normalized()*.07)).length)
    for name,vertices in skin_vertices.items():
        ob=O[name];pose=round(ob.data.shape_keys.key_blocks['Relaxed open grasp'].value,9)
        if pose not in skin_pose_cache:
            ev=ob.evaluated_get(depsgraph);me=ev.to_mesh();v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);skin_pose_cache[pose]=v.reshape((-1,3));ev.to_mesh_clear()
        vertices=skin_pose_cache[pose]
        local=transform_points(root.matrix_world.inverted()@O[name].matrix_world,vertices)
        skin_clearance[name]=min(skin_clearance[name],float(np.linalg.norm(local,axis=1).min()-2.64))
    board=O['dont-placard.svg board'];pts=transform_points(stage.matrix_world.inverted()@board.matrix_world,np.array([tuple(v) for v in board.bound_box]))
    board_low=min(board_low,float(pts[:,2].min()));board_outer=max(board_outer,float(np.linalg.norm(pts-np.array([0,0,2.95]),axis=1).max()))
    for name,vertices in umbrella_vertices.items():
        local=transform_points(root.matrix_world.inverted()@O[name].matrix_world,vertices)
        umbrella_radius=max(umbrella_radius,float(np.linalg.norm(local,axis=1).max()))
    anchor_error=max(anchor_error,max(abs((stage.matrix_world.inverted()@man.matrix_world)[i][j]-base_man[i][j]) for i in range(4) for j in range(4)),max(abs((stage.matrix_world.inverted()@house.matrix_world)[i][j]-base_house[i][j]) for i in range(4) for j in range(4)))
    low=min((O['Walnut plinth'].matrix_world@Vector(v)).z for v in O['Walnut plinth'].bound_box);min_clearance=min(min_clearance,low-.27)
    pad=O.get('Felt underside contact pad')
    if pad:felt_clearance=min(felt_clearance,min((pad.matrix_world@Vector(v)).z for v in pad.bound_box)-.27)
    pts=[o.matrix_world.translation.copy() for o in snow];center=root.matrix_world.translation
    max_outside=max(max_outside,max((p-center).length-2.565 for p in pts))
    if prior:
        if 240<=f<=264:lag_distance+=sum((p-q).length for p,q in zip(pts,prior))/len(pts)
        if f>300:upward_after_300+=sum(p.z>q.z+.0001 for p,q in zip(pts,prior))
    if f==384:
        inv=stage.matrix_world.inverted();snow_rest_end=sum((inv@p).z<1.22 for p in pts)
    prior=pts
shell=O['GLASS watertight optical wall 1.875 mm'];bm=bmesh.new();bm.from_mesh(shell.data)
report={'frames_audited':384,'render_size':[S.render.resolution_x,S.render.resolution_y],'fps':S.render.fps,'assembly_anchor_matrix_max_error':anchor_error,'plinth_min_table_clearance_scene_units':min_clearance,'plinth_min_table_clearance_mm':min_clearance*25,'snow_max_outer_penetration_scene_units':max_outside,'snow_mean_path_length_after_globe_stop_frames_240_264':lag_distance,'snow_upward_steps_after_300':upward_after_300,'snow_on_low_stage_at_end_count':snow_rest_end,'snow_total':len(snow),'glass_nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'glass_signed_volume':bm.calc_volume(signed=True),'svg_letter_curve_count':sum(o.type=='CURVE' and '.svg letter-' in o.name for o in O),'packed_sounds':[{'name':s.name,'packed':bool(s.packed_file)} for s in bpy.data.sounds],'external_images':[im.filepath for im in bpy.data.images if im.source=='FILE' and not im.packed_file]};bm.free()
report['passed']=anchor_error<1e-5 and min_clearance>-.001 and max_outside<.02 and report['glass_nonmanifold_edges']==0 and report['glass_signed_volume']>0 and report['svg_letter_curve_count']>=10 and all(s['packed'] for s in report['packed_sounds']) and not report['external_images']
report['felt_pad_min_table_clearance_mm']=felt_clearance*25
report['packed_audio_matches_master']=all(hashlib.sha256(bytes(sound.packed_file.data)).digest()==hashlib.sha256((D/'audio'/'mix.wav').read_bytes()).digest() for sound in bpy.data.sounds if sound.packed_file)
report['passed']=report['passed'] and report['packed_audio_matches_master']
# Connectivity catches a detached digit even when the glass-clearance tests pass.
hand_mesh=O['CHILD continuous palm index and fingers'].data
adjacent=[[] for _ in hand_mesh.vertices]
for edge in hand_mesh.edges:
 a,b=edge.vertices;adjacent[a].append(b);adjacent[b].append(a)
unseen=set(range(len(hand_mesh.vertices)));components=[]
while unseen:
 seed=unseen.pop();pending=[seed];count=0
 while pending:
  v=pending.pop();count+=1
  for neighbor in adjacent[v]:
   if neighbor in unseen:unseen.remove(neighbor);pending.append(neighbor)
 components.append(count)
report['hand_skin_connected_components']=sorted(components,reverse=True)
report['passed']=report['passed'] and len(components)==1
report['prop_grip_max_errors_scene_units']=prop_errors
report['prop_alignment_scope']='Actual authored grip-frame centre to native prop datum. Surface contacts and open/close clearance are separately audited; frame alignment is not a surface PASS.'
report['all_frame_hand_glass_min_clearance_scene_units']=skin_clearance
report['placard_min_stage_local_z']=board_low
report['placard_max_radius_from_globe_center']=board_outer
report['umbrella_max_interior_radius']=umbrella_radius
report['passed']=report['passed'] and max(prop_errors.values())<.005 and min(skin_clearance.values())>-.001 and board_low>1.15 and board_outer<2.565 and umbrella_radius<2.565
sys.path.insert(0,str(D/'scripts'))
from hand_r4_audit import audit
hand_r3=audit(D/'qa'/'hand-r4'/'physical-contact.json')
report['hand_r4_half_frame_checks']=hand_r3['geometric_checks']
report['passed']=report['passed'] and all(hand_r3['geometric_checks'].values())
(D/'qa'/'scene-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['passed']
