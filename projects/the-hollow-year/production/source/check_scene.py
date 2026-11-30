"""Verify the saved continuous camera and seasonal animation."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
p=Path(bpy.data.filepath).parent
assert len([o for o in s.objects if o.type=='CAMERA'])==1
assert all(m.camera is None for m in s.timeline_markers)
rows=[];pos=[];names=set()
for f in range(1,385):
    s.frame_set(f)
    camera=s.camera;names.add(camera.name)
    pos.append(camera.matrix_world.translation.copy())
    rows.append(tuple(bpy.data.lights[k].energy for k in ('Dawn window','High rim • across the pool','Low card • eye catchlight')))
speed=[(b-a).length for a,b in zip(pos,pos[1:])]
accel=[(pos[i-1]+pos[i+1]-2*pos[i]).length for i in range(1,383)]
assert len(names)==1 and max(speed)<.1 and max(accel)<.005
lightspeed=[max(abs(x-y) for x,y in zip(a,b)) for a,b in zip(rows,rows[1:])]
assert max(lightspeed)<30
switches=[]
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    if fc.data_path in ('hide_render','hide_viewport'):switches.append([action.name,fc.data_path])
assert not switches
assert s.sequence_editor.strips[0].sound.packed_file.size>3000000
result={'camera':next(iter(names)),'evaluated_frames':len(pos),'camera_cuts':0,'animated_visibility_switches':switches,'max_translation_per_frame':max(speed),'max_change_in_velocity_per_frame':max(accel),'max_area_light_energy_change_per_frame':max(lightspeed),'mesh_faces':sum(len(m.polygons) for m in bpy.data.meshes),'packed_audio_bytes':s.sequence_editor.strips[0].sound.packed_file.size}
(p/'proofs/native-check.json').write_text(json.dumps(result,indent=2))
print(result)
