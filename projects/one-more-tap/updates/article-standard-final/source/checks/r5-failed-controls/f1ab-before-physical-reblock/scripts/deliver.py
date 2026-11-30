"""Encode final output; verify real decoded frames, stereo data and browser playback."""
from pathlib import Path
import subprocess,json,hashlib,zipfile,shutil,sys
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parents[1]
def run(*a):return subprocess.check_output(list(map(str,a)))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def encode():
 assert len(list((D/'frames').glob('frame_*.jpg')))==384
 for name,crf in [('master.mp4',14),('film.mp4',20)]:
  run('ffmpeg','-v','error','-y','-framerate','24','-i',D/'frames/frame_%04d.jpg','-i',D/'audio/mix.wav','-frames:v','384','-t','16','-c:v','libx264','-crf',crf,'-preset','slow','-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart',D/name)
 for n,f in enumerate([108,154,307],1):shutil.copy2(D/'frames'/f'frame_{f:04}.jpg',D/f'keyframe-{n}.jpg')
def verify():
 p=D/'film.mp4';meta=json.loads(run('ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',p))
 v=next(x for x in meta['streams'] if x['codec_type']=='video');a=next(x for x in meta['streams'] if x['codec_type']=='audio')
 assert int(v['nb_read_frames'])==384 and (v['width'],v['height'])==(1280,720) and v['avg_frame_rate']=='24/1'
 assert a['channels']==2 and abs(float(meta['format']['duration'])-16)<.03
 run('ffmpeg','-v','error','-xerror','-i',p,'-f','null','-')
 cap=cv2.VideoCapture(str(p));count=0;unique=set();selected={1,24,48,76,108,119,142,154,180,207,239,255,270,307,341,380}
 sheet=Image.new('RGB',(1280,4*200),(12,18,24));pen=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14)
 while True:
  ok,bgr=cap.read()
  if not ok:break
  count+=1;unique.add(hashlib.sha256(cv2.resize(bgr,(160,90)).tobytes()).hexdigest())
  if count in selected:
   i=sorted(selected).index(count);x=i%4*320;y=i//4*200
   sheet.paste(Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)).resize((320,180),Image.Resampling.LANCZOS),(x,y));pen.text((x+6,y+181),f'{(count-1)/24:.2f} s',font=font,fill='#ded8c9')
 cap.release();assert count==384;sheet.save(D/'contact-sheet.jpg',quality=93)
 raw=run('ffmpeg','-v','error','-i',p,'-vn','-ac','2','-ar','48000','-f','f32le','-');samples=np.frombuffer(raw,np.float32).reshape(-1,2)
 rms=np.sqrt(np.mean(samples**2,axis=0));assert np.isfinite(samples).all() and min(rms)>.003
 stereo_difference=float(np.sqrt(np.mean((samples[:,0]-samples[:,1])**2)));assert stereo_difference>.001
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--autoplay-policy=no-PRIVATE_REFERENCE_REMOVED'])
  page=b.new_page();page.goto(p.as_uri())
  play=page.locator('video').evaluate('''async v=>{v.pause();v.currentTime=0;v.muted=false;const ended=new Promise((yes,no)=>{v.onended=yes;v.onerror=no;setTimeout(()=>no('timeout'),25000)});await v.play();await ended;return {ended:v.ended,currentTime:v.currentTime,muted:v.muted,dropped:v.getVideoPlaybackQuality().droppedVideoFrames,audioDecodedBytes:v.webkitAudioDecodedByteCount}}''');b.close()
 assert play['ended'] and not play['muted'] and play['audioDecodedBytes']>0 and abs(play['currentTime']-16)<.04
 report=dict(actual_decoded_frames=count,unique_small_frames=len(unique),dimensions=[v['width'],v['height']],fps=v['avg_frame_rate'],duration=meta['format']['duration'],channels=a['channels'],audio_RMS_LR=rms.tolist(),stereo_difference_RMS=stereo_difference,browser_playback=play,file_bytes=p.stat().st_size,under_10_MiB=p.stat().st_size<10*1024**2,sha256=digest(p),passed=True)
 (D/'checks'/'final-playback.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
def package():
 files=[D/'One More Tap.blend',D/'README.md',D/'requirements.txt',D/'proof.mp4',D/'contact-sheet.jpg',*[D/f'keyframe-{i}.jpg' for i in range(1,4)]]
 for folder in ['scripts','svg','audio']:
  files.extend(p for p in (D/folder).rglob('*') if p.is_file() and p.suffix in ['.py','.svg','.png','.jpg','.json','.mp3','.wav','.md'] and '__pycache__' not in p.parts and p.name!='eevee_test.py' and not p.name.startswith(('sample-','fast-','ray-','eevee')))
 files.extend(p for p in (D/'checks').iterdir() if p.is_file() and p.name not in ['delivery-hashes.json','receipts-manifest.json'] and (p.suffix=='.json' or p.name in ['proof-sheet.jpg','edit-and-second-angle.jpg']))
 manifest=D/'checks'/'receipts-manifest.json'
 manifest.write_text(json.dumps({str(p.relative_to(D)).replace('\\','/'):dict(bytes=p.stat().st_size,sha256=digest(p)) for p in sorted(set(files))},indent=2))
 files.append(manifest)
 with zipfile.ZipFile(D/'receipts.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9,strict_timestamps=False) as z:
  for p in sorted(set(files)):z.write(p,p.relative_to(D))
 with zipfile.ZipFile(D/'receipts.zip') as z:
  assert z.testzip() is None and not any(Path(x).name=='.env' for x in z.namelist())
  from dotenv import dotenv_values
  envpath=D.parents[2]/'.env'
  secrets=[v.encode() for v in dotenv_values(envpath).values() if v and len(v)>12] if envpath.exists() else []
  assert not any(secret in z.read(n) for n in z.namelist() for secret in secrets),'Credential bytes found in archive'
 assert (D/'receipts.zip').stat().st_size<10*1024**2
 (D/'checks'/'delivery-hashes.json').write_text(json.dumps({p.name:dict(bytes=p.stat().st_size,sha256=digest(p)) for p in [D/'film.mp4',D/'master.mp4',D/'One More Tap.blend',D/'receipts.zip',D/'proof.mp4']},indent=2))
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'all'
 if mode in ['all','encode']:encode()
 if mode in ['all','verify']:verify()
 if mode in ['all','package']:package()
