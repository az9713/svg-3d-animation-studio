"""Decode actual delivery, inspect contact sheet, and exercise unmuted browser playback."""
from pathlib import Path
import json,hashlib,subprocess,shutil
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
def command(*a):return subprocess.check_output(a)
def main():
 movie=D/'film.mp4';probe=json.loads(command('ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(movie)))
 v=next(x for x in probe['streams'] if x['codec_type']=='video');a=next(x for x in probe['streams'] if x['codec_type']=='audio')
 assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(1280,720,'24/1',384)
 assert a['channels']==2 and abs(float(a['duration'])-16)<.03
 command('ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-')
 cap=cv2.VideoCapture(str(movie));hashes=set();motions=[];prev=None
 selected=[1,24,48,72,96,120,144,168,192,216,240,264,288,312,348,380]
 sheet=Image.new('RGB',(1280,800),(19,28,32));dr=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
 for f in range(1,385):
  ok,im=cap.read();assert ok,f
  small=cv2.resize(im,(240,135));hashes.add(hashlib.sha256(small.tobytes()).hexdigest())
  if prev is not None:motions.append(float(cv2.absdiff(small,prev).mean()))
  prev=small
  if f in selected:
   j=selected.index(f);x=j%4*320;y=j//4*200;tile=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((320,180),Image.Resampling.LANCZOS);sheet.paste(tile,(x,y));dr.text((x+7,y+181),f'{(f-1)/24:.2f} s',fill=(224,229,224),font=font)
 assert not cap.read()[0];cap.release();sheet.save(D/'contact-sheet.jpg',quality=93)
 raw=command('ffmpeg','-v','error','-i',str(movie),'-vn','-ar','48000','-ac','2','-f','f32le','-');audio=np.frombuffer(raw,np.float32).reshape(-1,2)
 assert np.isfinite(audio).all() and len(audio)>=16*48000 and abs(audio).max()<1
 rms=np.sqrt((audio*audio).mean(axis=0));assert (rms>.005).all()
 browser={}
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--autoplay-policy=no-PRIVATE_REFERENCE_REMOVED'])
  page=b.new_page();page.goto(movie.as_uri())
  browser=page.locator('video').evaluate('''async v=>{v.pause();v.currentTime=0;v.muted=false;v.volume=1;const ended=new Promise((ok,no)=>{v.onended=ok;v.onerror=no;setTimeout(()=>no('playback timeout'),35000)});await v.play();await ended;return {ended:v.ended,seconds:v.currentTime,muted:v.muted,volume:v.volume,audioDecodedBytes:v.webkitAudioDecodedByteCount,droppedFrames:v.getVideoPlaybackQuality().droppedVideoFrames}}''')
  b.close()
 assert browser['ended'] and not browser['muted'] and browser['audioDecodedBytes']>0
 for i,(f,n) in enumerate([(88,'left-behind'),(175,'her-discovery'),(368,'her-flock')],1):shutil.copy2(D/'frames'/f'frame_{f:04d}.png',D/f'keyframe-0{i}-{n}.png')
 proof=json.loads(command('ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(D/'proof.mp4')));pv=next(x for x in proof['streams'] if x['codec_type']=='video');assert int(pv['nb_read_frames'])==48
 assert movie.stat().st_size<10*1024**2
 report={'title':'An Ocean Downstairs','sha256':hashlib.sha256(movie.read_bytes()).hexdigest(),'dimensions':[1280,720],'fps':'24/1','decoded_frames':384,'duration_seconds':float(v['duration']),'video_codec':v['codec_name'],'audio_codec':a['codec_name'],'audio_channels':2,'sample_rate':int(a['sample_rate']),'decoded_audio_frames':len(audio),'audio_peak':float(abs(audio).max()),'audio_rms_per_channel':rms.tolist(),'stereo_difference_rms':float(np.sqrt(np.mean((audio[:,0]-audio[:,1])**2))),'unique_decoded_frame_fingerprints':len(hashes),'browser_unmuted_playback':browser,'proof_decoded_frames':48,'film_bytes':movie.stat().st_size,'master_bytes':(D/'master.mp4').stat().st_size,'qa_scope':'Actual encoded MP4 decoded completely; browser ran unmuted to end. This is programmatic playback verification, not a claim of human listening.'}
 (D/'checks/final-qa.json').write_text(json.dumps(report,indent=2));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
