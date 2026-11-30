"""Encode only after all frames exist. Verify the mux, derive the contact sheet from the MP4, package sources."""
import hashlib,json,subprocess,zipfile
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy.io.wavfile import read
p=Path(__file__).resolve().parent.parent
video=p/'The Hollow Year.mp4'
def run(args,**kwargs):
    return subprocess.run([str(a) for a in args],check=True,**kwargs)
def sha(f):
    return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
imgs=[p/'final-frames'/f'frame-{n:04}.jpg' for n in range(1,385)]
for img in imgs:
    with Image.open(img) as im:
        assert im.size==(1280,720)
        im.verify()
run(['ffmpeg','-v','error','-y','-framerate','24','-start_number','1','-i',p/'final-frames/frame-%04d.jpg','-i',p/'Woodland soundscape.wav','-map','0:v','-map','1:a','-c:v','libx264','-profile:v','high','-preset','medium','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',video])
probe=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',video],capture_output=True).stdout)
vs=next(a for a in probe['streams'] if a['codec_type']=='video')
au=next(a for a in probe['streams'] if a['codec_type']=='audio')
assert (int(vs['nb_frames']),vs['avg_frame_rate'],vs['width'],vs['height'])==(384,'24/1',1280,720)
assert au['channels']==2 and int(au['sample_rate'])==48000 and abs(float(au['duration'])-16)<.03
# Decode every final video frame; check motion within shots and gross blackout.
cmd=['ffmpeg','-v','error','-xerror','-i',str(video),'-map','0:v','-vf','scale=128:72','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
raw=run(cmd,capture_output=True).stdout
tiny=np.frombuffer(raw,dtype=np.uint8).reshape((384,72,128,3)).astype('float32')
assert tiny.mean(axis=(1,2,3)).min()>12
motion=np.abs(np.diff(tiny,axis=0)).mean(axis=(1,2,3))
assert all(np.percentile(motion[i:i+95],5)>.05 for i in (0,96,192,288))
sound=np.frombuffer(run(['ffmpeg','-v','error','-xerror','-i',video,'-map','0:a','-t','16','-f','f32le','pipe:1'],capture_output=True).stdout,dtype='<f4').reshape((-1,2))
rms=[round(float(np.sqrt(np.mean(sound[i*48000:(i+4)*48000]**2))),4) for i in (0,4,8,12)]
assert min(rms)>.01 and np.abs(sound).max()<1
contact=Image.new('RGB',(1280,800),(25,27,24))
draw=ImageDraw.Draw(contact)
try:font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',24)
except OSError:font=ImageFont.load_default()
review=[]
for i,(num,label) in enumerate(zip((62,149,239,339),('I    Wood anemones','II    The rain pool','III    Copper afternoon','IV    The empty perch'))):
    f=p/'proofs'/f'final-{num:03}.png'
    run(['ffmpeg','-v','error','-y','-i',video,'-vf',f'select=eq(n\\,{num-1})','-frames:v','1',f])
    with Image.open(f) as im,Image.open(imgs[num-1]) as src:
        err=float(np.abs(np.array(im.convert('RGB'),dtype='float32')-np.array(src,dtype='float32')).mean())
        assert err<9
        review.append({'frame':num,'source_to_final_mean_absolute_rgb_error':round(err,3)})
        x,y=(i%2)*640,(i//2)*400;contact.paste(im.resize((640,360),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+13,y+366),label,font=font,fill=(228,223,205))
contact.save(p/'The four seasons.jpg',quality=94)
receipt={'title':'The Hollow Year','edition':'autumn flight','video_sha256':sha(video),'blend_sha256':sha(p/'The Hollow Year.blend'),'rendered_frames':384,'distinct_source_frame_hashes':len({sha(f) for f in imgs}),'codec':vs['codec_name'],'pixels':[1280,720],'fps':24,'seconds':16,'sound':{'codec':au['codec_name'],'channels':2,'sample_rate':48000,'decoded_season_rms':rms},'four_final_frame_comparisons':review,'all_frames_decoded':True,'motion_median_per_shot':[round(float(np.median(motion[i:i+95])),3) for i in (0,96,192,288)],'source_frame_sha256':[sha(f) for f in imgs]}
(p/'verification.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
members=[p/'The Hollow Year.blend',p/'Woodland soundscape.wav',p/'The four seasons.jpg',p/'verification.json',p/'README.md']+sorted((p/'source').glob('*.py'))+sorted((p/'source').glob('*.svg'))+sorted((p/'proofs').glob('*.jpg'))+sorted((p/'proofs').glob('final-*.png'))
run([sys.executable,p/'source/check_continuity.py'])
members.extend([p/'proofs/native-check.json',p/'proofs/continuity.json',p/'proofs/season-boundaries.jpg'])
run([sys.executable,p/'source/playback_check.py'])
members.append(p/'proofs/playback-check.json')
run([sys.executable,p/'source/flight_sheet.py'])
members.extend([p/'proofs/flight-check.json',p/'proofs/autumn-departure.jpg'])
with zipfile.ZipFile(p/'Woodland source and proofs.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as out:
    for file in dict.fromkeys(members):out.write(file,file.relative_to(p))
with zipfile.ZipFile(p/'Woodland source and proofs.zip') as out:assert out.testzip() is None
print(json.dumps({k:v for k,v in receipt.items() if k!='source_frame_sha256'},indent=2))
