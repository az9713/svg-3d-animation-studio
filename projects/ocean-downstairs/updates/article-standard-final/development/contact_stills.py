"""Cheap CPU diagnostic pose evidence; never changes saved native scene."""
import bpy,json,time,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent; S=bpy.context.scene; O=bpy.data.objects
dest=D/'checks/contact-stills-r3'; dest.mkdir(exist_ok=True)
S.cycles.device='CPU'; S.cycles.samples=4; S.cycles.use_denoising=True
S.cycles.denoiser='OPENIMAGEDENOISE'; S.render.threads_mode='FIXED'; S.render.threads=3
S.render.resolution_x=640; S.render.resolution_y=360; S.render.resolution_percentage=100
S.render.use_persistent_data=True
shots=[(48,'ascending'),(96,'upper-stairs'),(264,'descending'),(304,'floor-exit'),(368,'final-flock')]
rows=[]
for f,label in shots:
    S.frame_set(f); p=dest/f'{f:04d}-{label}.png'; S.render.filepath=str(p)
    bpy.ops.render.render(write_still=True)
    rows.append({'frame':f,'seconds':(f-1)/24,'label':label,'camera':S.camera.name,'path':str(p),'width':640,'height':360,'device':'CPU','samples':4})
# A distinct second-angle render makes the floor routing and shoe contacts inspectable.
d=bpy.data.cameras.new('Contact diagnostic camera'); c=bpy.data.objects.new(d.name,d); bpy.context.collection.objects.link(c)
for f,label,loc,target in [(264,'stair-second-angle',(-8.6,-4.6,6.3),(-4.8,1,1.8)),(326,'exit-second-angle',(-6,-5.8,5.3),(-2.2,-.5,.8))]:
    S.frame_set(f); S.camera=c;c.location=loc;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=40
    S.render.resolution_x=1280;S.render.resolution_y=720
    p=dest/f'{f:04d}-{label}.png';S.render.filepath=str(p);bpy.ops.render.render(write_still=True)
    rows.append({'frame':f,'seconds':(f-1)/24,'label':label,'camera':c.name,'path':str(p),'width':1280,'height':720,'device':'CPU','samples':4})
(dest/'manifest.json').write_text(json.dumps({'scene_sha256':hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),'purpose':'Native current-scene motion/contact diagnostics; no artistic acceptance or completed-film claim. Camera-bound full shots plus two second angles. No saved native edits.','stills':rows},indent=2))
print('CONTACT_STILLS_DONE',flush=True)
