"""Build and pack the animated miniature clock and the synchronized sound master."""
import sys,os,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from cast import *
from set import clock,egg
scene=bpy.context.scene;scene.name='The Borrowed Minute'
scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.max_bounces=5
scene.cycles.use_denoising=True
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
 prefs.compute_device_type='OPTIX';prefs.get_devices()
 for dev in prefs.devices:dev.use=dev.type=='OPTIX'
 if any(d.use for d in prefs.devices):scene.cycles.device='GPU';scene.cycles.denoiser='OPTIX'
except RuntimeError:pass
scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.fps=24;scene.frame_start=1;scene.frame_end=360;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=95;scene.render.use_persistent_data=True
scene.view_settings.view_transform='AgX'
scene.world=bpy.data.worlds.new('Afternoon room light');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.42,.34,.27,1);bg.inputs[1].default_value=.32
hands,hatch,gears=clock();cup,lid=egg()
cart,chest,neck,beak,wings,wheels,brake,toe=adult()
chick,head,mouth,eyes,lids,chickwings=hatchling()
cam=obj('Miniature camera',bpy.data.cameras.new('Macro lens'));scene.camera=cam;cam.data.type='ORTHO'
area('Left sun window',(-3,-1.2,5.8),(1,.75,.48),520,3.25,(0,0,1.4))
area('Softbox reflection',(1.3,-4.4,3.9),(1,.87,.74),340,3.8,(.35,0,1.45))
area('Feather edge light',(2.6,1.55,4.8),(1,.62,.24),680,2.6,(.6,0,1.0))
area('Cool eye light',(-.5,-3.4,2.5),(.71,.85,1),49,1.1,(0,0,1.6))
antique=material('Patinated brass train',(.27,.135,.037),.80,.39)
bronze=noise(antique,11,4);patina=ramp(antique,bronze,'Fac',[(.25,(.070,.060,.036)),(.77,(.40,.181,.048))]);link(antique,patina,'Color',bs(antique),'Base Color')
for g in gears:
 for o in g.children:
  if o.type=='MESH':o.data.materials[0]=antique
for lamp,p in [('Left sun window',380),('Softbox reflection',165),('Feather edge light',405),('Cool eye light',67)]:bpy.data.objects[lamp].data.energy=p
bs(gold).inputs['Base Color'].default_value=(.83,.303,.025,1);bs(flax).inputs['Base Color'].default_value=(.98,.56,.13,1)
bs(gold).inputs['Sheen Weight'].default_value=.17
nap=noise(gold,105,3);colors=ramp(gold,nap,'Fac',[(.16,(.45,.163,.014)),(.86,(.99,.53,.067))]);link(gold,colors,'Color',bs(gold),'Base Color');bump(gold,135,.010,.25)
adult_eyes=[o for o in neck.children if o.name.startswith('Dark glass cuckoo eye')]
def move(o,at,f):o.location=at;keyed(o,'location',f)
def rot(o,angles,f):o.rotation_euler=angles;keyed(o,'rotation_euler',f)
def scale(o,xyz,f):o.scale=xyz;keyed(o,'scale',f)
def E(t,a,b):return sm((t-a)/(b-a))
def pulse(t,a,b):return sin(pi*max(0,min(1,(t-a)/(b-a))))**2
lidbase=lid.location.copy();cupbase=cup.location.copy()
for f in range(1,361):
 t=(f-1)/24
 advance=E(t,.48,5.48);move(cart,(-.22-.63*advance,0,0),f)
 for wh in wheels:rot(wh,(0,-.63*advance/.17,0),f)
 rot(brake,(0,.34*E(t,5.16,5.43),0),f);rot(toe,(0,-.24*pulse(t,4.76,5.37)+.35*E(t,5.18,5.43),0),f)
 rot(hatch,(0,0,1.54*E(t,.37,1.22)),f)
 for j,h in enumerate(hands):rot(h,(0,-(.008 if j==0 else .109)*(1-E(t,0,.66)),0),f)
 for j,g in enumerate(gears):rot(g,(0,(1 if j==1 else -1)*(.030+.009*j)*t,0),f)
 # Alternating head turns maintain an unbroken silhouette and a readable look to the empty hatch.
 yawv=curve(t,[(0,-2.79),(2.32,-2.79),(3.49,-.21),(6.89,-.21),(7.32,-.38),(7.98,-2.89),(9.02,-2.89),(9.72,-.16),(15,-.16)])
 hug=E(t,10.36,12.85);bow=.23*E(t,3.02,3.74)*(1-E(t,7.31,7.97))+.11*hug-.61*E(t,10.02,11.45)
 rot(chest,(0,-.12*pulse(t,1.28,2.45)+.32*hug,0),f)
 rot(neck,(.045*sin(t*2),bow-.11*pulse(t,1.55,2.41),yawv),f)
 rot(beak,(0,.45*pulse(t,1.74,2.37)+.13*E(t,3.02,3.64)*(1-E(t,9.32,9.90)),0),f)
 for i,w in enumerate(wings):
  s=(-1,1)[i];rot(w,(0,-.08*pulse(t,1.3,2.4)+.16*hug,-s*(2.72 if i==0 else 2.66)*hug),f)
 tap=.045*pulse(t,2.34,2.56)-.052*pulse(t,2.62,2.90)
 rot(cup,(0,tap-.42*E(t,10.12,11.52),0),f)
 move(cup,cupbase+Vector((.32,.39,-.025))*E(t,10.40,11.33),f)
 opening=E(t,3.30,4.82)
 rot(lid,(0,tap+3.04*opening,-.38*opening),f)
 tap_offset=Matrix.Rotation(tap,3,'Y')@(lidbase-cupbase)-(lidbase-cupbase)
 roll=E(t,3.17,4.61)
 location=lidbase+tap_offset+Vector((.30*roll,-.40*roll,.25*E(t,3.09,3.45)))
 # Catch the rolling shell on the shelf. The lowest point stays above its top.
 rot3=lid.rotation_euler.to_matrix()
 lowest=min((rot3@v.co).z for v in lid.children[0].data.vertices)
 landing=E(t,4.36,5.16)
 location.z=max(.471-lowest,location.z*(1-landing)+(.472-lowest)*landing)
 move(lid,location,f)
 born=E(t,3.42,4.97);jump=max(0,min(1,(t-10.86)/.48));nestle=E(t,10.86,11.34)
 # Brief parabolic hop, followed by the visible ankle compression on contact.
 lift=4*.34*jump*(1-jump)-.068*pulse(t,10.48,10.86)-.062*pulse(t,11.34,11.64)
 move(chick,(1.47-.50*nestle,.015-.18*nestle,.735+.275*born+lift-.02*nestle+.105*pulse(t,5.68,6.76)),f)
 for leg in [o for o in chick.children if o.name.startswith('Chick ankle')]:
  sq=E(t,10.42,10.82)*(1-E(t,11.18,11.35))
  move(leg,(.012,leg.location.y,.10+.13*sq-.083*nestle),f)
  rot(leg,(0,-.65*sq,0),f)
 scale(chick,(.57+.43*born,)*3,f)
 rot(chick,(0,-.10*nestle,0),f)
 rot(head,(.065*sin(t*3)*born,.38*E(t,5.6,6.38)-.32*nestle+.10*pulse(t,6.62,7.11),.65*born+.26*nestle),f)
 shut=E(t,12.17,12.85)
 for e in eyes:scale(e,(.080,.058,.088*max(.012,1-shut)),f)
 for l in lids:scale(l,(1,1,1) if shut>.5 else (.001,.001,.001),f)
 gape=.48*pulse(t,6.65,6.86)+.54*pulse(t,6.85,7.11)+.22*pulse(t,13.52,14.29)
 rot(mouth,(0,gape,pi),f)
 reach=E(t,5.70,6.58)*(1-E(t,10.62,11.74))
 for i,w in enumerate(chickwings):
  s=(-1,1)[i];rot(w,(s*(.04+.10*reach),-.08-s*2.16*reach,0),f)
 center=Vector((curve(t,[(0,-2.55),(.55,-2.55),(2.28,-.26),(10.05,-.26),(13.06,.12)]),0,curve(t,[(0,2.06),(2.28,1.59),(10,1.59),(13,1.73)])))
 cam.location=center+Vector((.04,-10.3,1.01));aim(cam,center);keyed(cam,'location',f);keyed(cam,'rotation_euler',f)
 cam.data.ortho_scale=curve(t,[(0,4.48),(.55,4.48),(2.28,6.84),(10.05,6.84),(13.10,4.63)]);cam.data.keyframe_insert('ortho_scale',frame=f)
from nuzzle import finish
finish(scene,neck,head,adult_eyes)
for a in bpy.data.actions:
 for l in a.layers:
  for s in l.strips:
   for bag in s.channelbags:
    for fc in bag.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
for f,n in [(1,'Noon'),(45,'CU'),(58,'Tap tap'),(78,'Hatch'),(131,'Brake'),(161,'Mama?'),(198,'Tick'),(212,'Tock'),(254,'The answer'),(326,'coo')]:scene.timeline_markers.new(n,frame=f)
scene.frame_set(151);scene.render.filepath='//frames/frame_'
master=bpy.data.scenes.new('Master - picture and stereo');master.frame_start=1;master.frame_end=360;master.render.fps=24;master.render.resolution_x=1280;master.render.resolution_y=720;master.render.resolution_percentage=100
seq=master.sequence_editor_create();seq.strips.new_scene('Clock theatre',scene,1,1)
flac=D/'audio/mix.flac';subprocess.run(['ffmpeg','-y','-v','error','-i',str(D/'audio/mix.wav'),str(flac)],check=True)
snd=seq.strips.new_sound('Score, voice and foley',str(flac),2,1);snd.sound.pack()
master.render.image_settings.media_type='VIDEO';master.render.image_settings.file_format='FFMPEG';master.render.ffmpeg.format='MPEG4';master.render.ffmpeg.codec='H264';master.render.ffmpeg.audio_codec='AAC';master.render.filepath='//The-Borrowed-Minute-master.mp4'
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(D/'The Borrowed Minute.blend'))
scene.render.resolution_percentage=68
for f in [1,57,105,162,205,276,325]:
 scene.frame_set(f);scene.render.filepath=str(D/f'proof-{f:03}.jpg');bpy.ops.render.render(write_still=True)
print('PICTURE_BUILT',flush=True)
