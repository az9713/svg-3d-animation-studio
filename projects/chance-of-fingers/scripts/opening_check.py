import bpy,sys,math
from pathlib import Path
D=Path(__file__).resolve().parents[1];s=bpy.context.scene;o=bpy.data.objects
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=12;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True;s.render.threads_mode='FIXED';s.render.threads=2
bpy.data.materials['Thick optical glass IOR 1.46'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.08
s.frame_set(27);sun=o['SUN pendulum pivot'];sun.location=(-.15,-1.15,3.3);sun.keyframe_insert(data_path='location',frame=27)
a=o['Shoulder -1'];a.rotation_euler=(-2.9,-.45,0);a.keyframe_insert(data_path='rotation_euler',frame=27);el=o['Elbow -1'];el.rotation_euler=(.2,0,0);el.keyframe_insert(data_path='rotation_euler',frame=27)
light=o['Narrow glass reflection'].data;light.shape='RECTANGLE';light.size=.25;light.size_y=4
s.render.filepath=str(D/'qa'/'opening-candidate.png');bpy.ops.render.render(write_still=True)
