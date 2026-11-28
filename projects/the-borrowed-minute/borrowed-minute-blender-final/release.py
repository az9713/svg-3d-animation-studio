"""Collect visual and machine-readable evidence from the delivery MP4."""
from pathlib import Path
import hashlib,json,zipfile
import numpy as np,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;C=D/'checks';movie=D/'The-Borrowed-Minute.mp4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
cap=cv.VideoCapture(str(movie));pairs=[];div=[];prev=None;hop=None
for f in range(1,361):
    ok,bgr=cap.read();assert ok,f
    original=cv.imread(str(D/'frames'/f'film-{f:03}.jpg'))
    pairs.append(cv.PSNR(bgr,original))
    small=cv.resize(bgr,(240,135),interpolation=cv.INTER_AREA)
    if prev is not None:div.append(round(float(cv.absdiff(small,prev).mean()),3))
    prev=small
    if f==252:hop=Image.fromarray(cv.cvtColor(bgr,cv.COLOR_BGR2RGB))
assert not cap.read()[0] and min(pairs)>31
cap.release()
font=ImageFont.truetype('segoeuib.ttf',19)
subfont=ImageFont.truetype('segoeui.ttf',15)
sheet=Image.new('RGB',(1100,432),(29,25,21));draw=ImageDraw.Draw(sheet)
ref=D.parent/'borrowed-minute-review'/'01-the-brake.png'
proof=D.parent/'borrowed-minute-blender-proof'/'frames'/'proof-18.png'
crop=(586,138,776,344)
def pose(im):
    xscale=im.width/960
    return im.crop(tuple(round(a*xscale) for a in crop)).resize((352,364),Image.Resampling.LANCZOS)
right=Image.open(ref).crop((1100,393,1280,562)).resize((352,364),Image.Resampling.LANCZOS)
for i,(im,title,subtitle) in enumerate([(pose(Image.open(proof)),'Approved motion proof','Same airborne pose, before the new down'),(pose(hop),'Finished film','Frame 252 decoded from the delivered MP4'),(right,'Approved hatch artwork','Reference for the chick’s soft, directional down')]):
    x=10+366*i
    draw.text((x,7),title,font=font,fill='#ffebc9');draw.text((x,33),subtitle,font=subfont,fill='#d9c8b4')
    sheet.paste(im,(x,60))
sheet.save(D/'Breast-down-comparison.jpg',quality=95)
play=json.loads((D/'playback-check.json').read_text());assert play['sha256']==sha(movie)
g=json.loads((C/'geometry.json').read_text());assert g['overlaps']=={} and g['rim_crossings']==g['toe_vertices'] and g['least_clearance']>0
record={'release_mp4_sha256':sha(movie),'editable_scene_zip_sha256':sha(D/'Editable-Blender-film.zip'),
        'full_blend_sha256':sha(D/'The Borrowed Minute.blend'),'approved_base_blend_sha256':sha(D.parent/'borrowed-minute-blender-proof'/'Rim and wing.blend'),
        'signed_off_motion_frame':18,'corresponding_finished_frame':252,'approved_hatch_art_sha256':sha(ref),
        'decoded_frames_compared_with_native_renders':len(pairs),'minimum_rgb_psnr_db':round(min(pairs),3),
        'median_rgb_psnr_db':round(float(np.median(pairs)),3),'largest_successive_frame_changes':[{'cut_into_frame':int(i+2),'mean_abs_difference':div[i]} for i in np.argsort(div)[-5:][::-1]]}
(C/'source-to-delivery.json').write_text(json.dumps(record,indent=2))
files=['Production-record.md','checks/geometry.json','checks/cues-and-poses.json','checks/packed-scene.json','checks/source-to-delivery.json','checks/plumage.json','playback-check.json','audio/cues.json','checks/Exterior-dial.png','Breast-down-comparison.jpg','Film-contact-sheet.jpg','build.py','plumage.py','render.py','geometry.py','encode.py','verify.py','cue_checks.py','prepare_coat.py','check_packed.py','golden-breast.png']
with zipfile.ZipFile(D/'Film-receipts.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in files:z.write(D/f,f)
print(json.dumps(record,indent=2))

