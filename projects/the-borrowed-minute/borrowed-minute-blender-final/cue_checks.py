from pathlib import Path
import bpy,json,math
D=Path(__file__).resolve().parent;s=bpy.context.scene;O=bpy.data.objects
samples={}
for f in (1,45,49,57,64,79,100,123,131,158,162,166,170,198,212,234,252,279,320,334,350):
    s.frame_set(f)
    samples[f]={'time_s':round((f-1)/24,4),'carriage_x':round(O['Moving carriage and performer'].location.x,3),
        'upper_shell_pitch':round(O['Matching upper eggshell'].rotation_euler.y,3),'adult_head_yaw':round(O['head'].rotation_euler.z,3),
        'adult_jaw_pitch':round(O['Articulated lower cuckoo bill'].rotation_euler.y,3),'chick_gape':round(O['face'].data.shape_keys.key_blocks['Syllables and answering coo'].value,3),
        'wing_yaw':round(O['wing'].rotation_euler.z,3),'brake_press':round(O['leg'].data.shape_keys.key_blocks['Toe brake press'].value,3)}
assert samples[49]['adult_jaw_pitch']>.2
assert samples[131]['brake_press']==1 and samples[131]['carriage_x']==0
assert samples[162]['chick_gape']>.4 and samples[170]['chick_gape']>.4
assert abs(samples[198]['adult_head_yaw']-samples[212]['adult_head_yaw'])<.01 and abs(samples[198]['adult_head_yaw']-samples[234]['adult_head_yaw'])>2
assert samples[334]['chick_gape']>.8 and samples[320]['chick_gape']==0
(D/'checks'/'cues-and-poses.json').write_text(json.dumps(samples,indent=2))
# Render the actual release scene's full face from the exterior inspection camera.
s.timeline_markers.clear();s.camera=O['Exterior dial inspection'];s.render.resolution_x=670;s.render.resolution_y=625
s.render.image_settings.file_format='PNG';s.render.filepath=str(D/'checks'/'Exterior-dial.png')
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=8;bpy.ops.render.render(write_still=True)


