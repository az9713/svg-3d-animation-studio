from pathlib import Path
import sys,os,subprocess,shutil
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from common import *
from beetle import create_beetle
from set_design import scene_set
from motion import animate_bug
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.name='A Crack of Daylight';scene.render.engine='BLENDER_EEVEE'
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.01
scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.fps=24;scene.frame_start=1;scene.frame_end=360;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='AgX'
if hasattr(scene,'eevee'):scene.eevee.taa_render_samples=12
scene.world=bpy.data.worlds.new('Open forest shade');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.38,.46,.52,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.29
pivot,jar,shrooms=scene_set();rig=create_beetle()
from finish_art import finish_art
from refine import refine
refine(scene,pivot,rig)
finish_art(scene,pivot,rig)
cam=obj('Camera • eight-degree arc',bpy.data.cameras.new('Macro lens'));scene.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=6.03;cam.data.clip_start=.02
key=area('Sun through alder leaves',(-2.3,3.2,5.8),(1,.66,.30),530,3.2,(0,0,.3))
area('Silver sky softbox',(-1,-3.7,4),(.64,.83,1),280,3.6,(0,0,.4))
area('Narrow rim strip',(4.7,1.9,3.1),(1,.80,.46),475,2.8,(0,0,1));area('Eye glint',(2.7,-4.1,2.7),(1,.89,.66),130,1.2,(0,0,.5))
for f in range(1,361):
 a=tilt(f);pivot.rotation_euler.y=-a;keyed(pivot,'rotation_euler',f)
 for g,cx,weight in shrooms:
  # The cap crown stays tangent to the rim plane, including its slope.
  px=2.5+sqrt(2.45**2-g.location.y**2);dx=-5.02+px*cos(a)-cx;zt=.01+px*sin(a);slant=math.atan2(dx,zt)
  g.scale=(.85+.15*sm((f-77)/86),.85+.15*sm((f-77)/86),math.hypot(dx,zt)*weight)
  g.rotation_euler.y=slant;keyed(g,'scale',f);keyed(g,'rotation_euler',f)
 animate_bug(rig,f)
 u=sm((f-73)/88);ang=math.radians(-3+8*u);target=Vector((.54,0,1.03));cam.location=target+Vector((9.2*sin(ang),-9.2*cos(ang),1.33));aim(cam,target)
 keyed(cam,'location',f);keyed(cam,'rotation_euler',f)
 key.data.energy=curve(f,[(1,430),(72,430),(103,180),(154,565),(360,565)]);key.data.keyframe_insert('energy',frame=f)
 # The photographed woodland and practical lamps share the same night-to-dawn cue.
 night=sm((f-70)/27)*(1-sm((f-109)/54))
 bg=next(n for n in bpy.data.materials['Sunrise forest photographic backing'].node_tree.nodes if n.type=='EMISSION')
 bg.inputs['Strength'].default_value=1.42*(1-.94*night);bg.inputs['Strength'].keyframe_insert('default_value',frame=f)
 for lamp,color,power in [(key,(1,.66,.30),key.data.energy),(bpy.data.objects['Silver sky softbox'],(.64,.83,1),280),(bpy.data.objects['Narrow rim strip'],(1,.80,.46),475),(bpy.data.objects['Eye glint'],(1,.89,.66),130)]:
  lamp.data.color=[(1-night)*a+night*b for a,b in zip(color,(.21,.44,1))]
  lamp.data.energy=power*(1-.85*night);lamp.data.keyframe_insert('energy',frame=f);lamp.data.keyframe_insert('color',frame=f)
# Linear between baked samples avoids curve overshoot through the solid glass.
for act in bpy.data.actions:
 for layer in act.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
for f,n in [(1,'Inside'),(40,'BONK inside'),(78,'Overnight'),(168,'Gap clears shell'),(220,'Red leaf'),(252,'Turn'),(286,'BONK outside'),(311,'Fold'),(328,'Walk')]:scene.timeline_markers.new(n,frame=f)
scene.cycles.samples=12;scene.cycles.denoiser="OPTIX";scene.cycles.adaptive_threshold=.085;scene.render.use_persistent_data=True;scene.render.filepath='//frames/frame_';scene.frame_set(195)
(D/'frames').mkdir(exist_ok=True)
master=bpy.data.scenes.new('Master • picture and stereo mix')
master.frame_start=1;master.frame_end=360;master.render.fps=24
master.render.resolution_x=1280;master.render.resolution_y=720;master.render.resolution_percentage=100
master.render.image_settings.media_type='VIDEO';master.render.image_settings.file_format='FFMPEG';master.render.ffmpeg.format='MPEG4'
master.render.ffmpeg.codec='H264';master.render.ffmpeg.audio_codec='AAC';master.render.ffmpeg.audio_bitrate=192
master.render.filepath='//A-Crack-of-Daylight-master.mp4'
seq=master.sequence_editor_create()
seq.strips.new_scene('Continuous macro shot',scene,1,1)
mix=D/'audio/mix.wav'
if shutil.which('ffmpeg'):
 flac=mix.with_suffix('.flac')
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(mix),'-c:a','flac','-compression_level','12',str(flac)],check=True)
 mix=flac
audio=seq.strips.new_sound('Chamber score and synchronized foley',str(mix),2,1)
audio.sound.pack()
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'A Crack of Daylight.blend'))
scene.render.resolution_percentage=65
for f in [40,196,286]:
 scene.frame_set(f);scene.render.filepath=str(D/f'blocking-{f:03}.jpg');bpy.ops.render.render(write_still=True)
print('DAYLIGHT_BLOCKING_OK',flush=True)
