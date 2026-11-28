import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
sc=bpy.data.scenes['The Borrowed Minute - full performance'];ms=bpy.data.scenes['Master - local picture and stereo']
assert sc.frame_end==ms.frame_end==360 and sc.render.fps==ms.render.fps==24
external=[im.name for im in bpy.data.images if im.source=='FILE' and im.filepath and not im.packed_file];assert not external,external
ed=ms.sequence_editor;strip=next(x for x in ed.strips if x.type=='SOUND');visual=next(x for x in ed.strips if x.type=='SCENE');assert visual.scene==sc
wav=hashlib.sha256(strip.sound.packed_file.data).hexdigest();assert wav==hashlib.sha256((D/'audio/mix.wav').read_bytes()).hexdigest()
curves={o.name:len(o.data.curves) for o in sc.objects if o.type=='CURVES'}
assert sum(curves.values())==19980
cams={}
for frame in (1,116,130,143,144,252,360):
    sc.frame_set(frame);cams[frame]=sc.camera.name
assert cams[130]=='Brake pedal detail' and cams[252]=='Performance camera'
record={'isolated_archive_opened':True,'images_external':external,'packed_sound_sha256':wav,'strands_by_object':curves,'shot_camera_by_frame':cams,'master_contains_performance_and_stereo':True,'end_frame':ms.frame_end}
(D/'checks'/'packed-scene.json').write_text(json.dumps(record,indent=2));print(record)

