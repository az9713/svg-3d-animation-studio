"""Encode proof/final, extract matching keyframes and independently decode the delivery."""
from pathlib import Path
import sys,subprocess,json,hashlib,zipfile,shutil
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1]
def run(*args):return subprocess.check_output(list(map(str,args)),stderr=subprocess.STDOUT)
mode=sys.argv[1] if len(sys.argv)>1 else 'final'
if mode=='proof':
    source=D/'frames' if (D/'frames'/'0384.png').is_file() else D/'qa'/'proof-frames-final'
    run('ffmpeg','-v','error','-y','-threads','2','-framerate','24','-start_number','193','-i',source/'%04d.png','-frames:v','48','-an','-c:v','libx264','-threads','2','-preset','medium','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',D/'proof.mp4')
    pm=json.loads(run('ffprobe','-v','error','-count_frames','-show_streams','-of','json',D/'proof.mp4'))['streams'][0]
    assert int(pm['nb_read_frames'])==48
    (D/'qa'/'proof-qa.json').write_text(json.dumps({'actual_decoded_frames':int(pm['nb_read_frames']),'fps':pm['avg_frame_rate'],'duration':pm['duration'],'resolution':[pm['width'],pm['height']],'source_frames':[193,240],'passed':True},indent=2))
    print('PROOF_READY');sys.exit()
assert len(list((D/'frames').glob('*.png')))==384
for name,crf in [('film-master.mp4',16),('film.mp4',21)]:
    run('ffmpeg','-v','error','-y','-threads','2','-framerate','24','-start_number','1','-i',D/'frames'/'%04d.png','-i',D/'audio'/'mix.wav','-frames:v','384','-t','16','-c:v','libx264','-threads','2','-preset','medium','-crf',str(crf),'-maxrate','4000k','-bufsize','8000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-ac','2','-movflags','+faststart',D/name)
for i,f in enumerate([27,181,290],1):shutil.copyfile(D/'frames'/f'{f:04}.png',D/f'keyframe-{i}.png')
movie=D/'film.mp4';meta=json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',movie));video=next(s for s in meta['streams'] if s['codec_type']=='video');audio=next(s for s in meta['streams'] if s['codec_type']=='audio')
run('ffmpeg','-v','error','-xerror','-i',movie,'-f','null','-')
cap=cv2.VideoCapture(str(movie));n=0;hashes=[];selected={1,27,50,88,130,154,181,201,231,252,280,290,313,335,359,384};sheet=Image.new('RGB',(1280,4*200),(12,20,26));dr=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16);tiles=0
while True:
    ok,fr=cap.read()
    if not ok:break
    n+=1;hashes.append(hashlib.sha256(fr.tobytes()).hexdigest())
    if n in selected:
        tile=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)).resize((320,180),Image.Resampling.LANCZOS);x=tiles%4*320;y=tiles//4*200;sheet.paste(tile,(x,y));dr.text((x+7,y+182),f'{(n-1)/24:.2f}s   frame {n}',font=font,fill='#e6e5de');tiles+=1
cap.release();sheet.save(D/'contact-sheet.jpg',quality=91)
a=np.frombuffer(run('ffmpeg','-v','error','-i',movie,'-map','0:a:0','-f','f32le','-ac','2','-ar','48000','-'),np.float32).reshape(-1,2)
report={'actual_decoded_video_frames':n,'unique_decoded_frames':len(set(hashes)),'fps':video['avg_frame_rate'],'resolution':[video['width'],video['height']],'video_duration':float(video['duration']),'audio_duration':float(audio['duration']),'audio_channels':audio['channels'],'audio_sample_rate':audio['sample_rate'],'decoded_audio_samples_per_channel':len(a),'channel_rms':np.sqrt((a*a).mean(axis=0)).tolist(),'channel_difference_rms':float(np.sqrt(np.mean((a[:,0]-a[:,1])**2))),'audio_peak':float(np.abs(a).max()),'file_bytes':movie.stat().st_size,'under_10_MiB':movie.stat().st_size<10*1024**2,'sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'ffmpeg_strict_decode':'passed'}
report['passed']=n==384 and video['avg_frame_rate']=='24/1' and video['width']==1280 and video['height']==720 and audio['channels']==2 and abs(float(audio['duration'])-16)<.06 and min(report['channel_rms'])>.005 and report['under_10_MiB']
(D/'qa'/'delivery-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['passed']
