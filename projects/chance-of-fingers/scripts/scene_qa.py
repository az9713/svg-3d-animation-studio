"""Reopen the actual delivery scene and audit every frame's transforms."""
import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;O=bpy.data.objects
root=O['GLOBE assembly anchored station + man'];stage=O['MINIATURE fixed stage'];man=O['WEATHERMAN master root'];house=O['Teal chalet'];snow=[o for o in O if o.name.startswith('Snowflake ')]
S.frame_set(1);base_man=stage.matrix_world.inverted()@man.matrix_world;base_house=stage.matrix_world.inverted()@house.matrix_world
min_clearance=99;felt_clearance=99;anchor_error=0;max_outside=-99;lag_distance=0;upward_after_300=0;snow_rest_end=0;prior=None;drift=[]
for f in range(1,385):
    S.frame_set(f);bpy.context.view_layer.update()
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
(D/'qa'/'scene-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['passed']
