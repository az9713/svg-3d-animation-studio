"""Inspect decoded media, actual rendered motion, and unmuted stereo browser playback."""
from pathlib import Path
import subprocess,json,hashlib,math,threading,http.server,functools
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent;Q=D/'qa'
def cmd(*a):return subprocess.check_output(a)
def inspect(movie,frames,seconds):
 meta=json.loads(cmd('ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(movie)))
 v=next(x for x in meta['streams'] if x['codec_type']=='video');a=next(x for x in meta['streams'] if x['codec_type']=='audio')
 assert (v['width'],v['height'])==(1280,720)
 assert v['r_frame_rate']=='24/1' and int(v['nb_read_frames'])==frames
 assert a['channels']==2 and abs(float(meta['format']['duration'])-seconds)<.05
 cmd('ffmpeg','-v','error','-xerror','-i',str(movie),'-map','0:v:0','-map','0:a:0','-f','null','-')
 return dict(file=movie.name,sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),bytes=movie.stat().st_size,decoded_frames=int(v['nb_read_frames']),dimensions=[v['width'],v['height']],fps=v['r_frame_rate'],duration=float(meta['format']['duration']),video_codec=v['codec_name'],audio_codec=a['codec_name'],audio_channels=a['channels'],audio_sample_rate=a['sample_rate'],strict_ffmpeg_full_decode='passed')
def video():
 record=inspect(D/'film.mp4',384,16);proof=inspect(D/'proof.mp4',48,2)
 cap=cv2.VideoCapture(str(D/'film.mp4'));seen=set();changes=[];previous=None;psnr={};sampleframes=[1,24,48,72,96,120,139,157,181,204,216,240,278,295,336,365]
 sheet=Image.new('RGB',(1280,816),(31,34,38));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/georgia.ttf',13)
 names={64:'01-the-inconvenience',181:'02-the-heave',365:'03-the-next-patient'}
 for f in range(1,385):
  ok,im=cap.read();assert ok,f
  small=cv2.resize(im,(240,135));seen.add(hashlib.sha256(small.tobytes()).hexdigest())
  assert im.std()>20
  if previous is not None:changes.append(float(cv2.absdiff(previous,small).mean()))
  previous=small
  if f in names:
   cv2.imwrite(str(Q/f'decoded-{f:03}.png'),im)
   source=cv2.imread(str(D/(names[f]+'.png')));mse=float(np.mean((im.astype('float32')-source)**2));psnr[str(f)]=10*math.log10(255**2/max(mse,1e-9))
   assert psnr[str(f)]>30
  if f in sampleframes:
   i=sampleframes.index(f);x=i%4*320;y=i//4*204
   tile=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((320,180),Image.Resampling.LANCZOS);sheet.paste(tile,(x,y));draw.text((x+7,y+184),f'{(f-1)/24:.3f}s · frame {f}',font=font,fill='white')
 assert not cap.read()[0];cap.release();sheet.save(D/'contact-sheet.jpg',quality=94)
 snd=np.frombuffer(cmd('ffmpeg','-v','error','-i',str(D/'film.mp4'),'-vn','-ac','2','-ar','48000','-f','f32le','-'),np.float32).reshape(-1,2)
 assert np.isfinite(snd).all() and snd.shape[0]>=16*48000
 rms=np.sqrt((snd**2).mean(axis=0));assert min(rms)>.01
 record.update(unique_decoded_frame_fingerprints=len(seen),largest_mean_frame_change=max(changes),keyframe_psnr_db=psnr,audio_rms_per_channel=rms.tolist(),audio_peak=float(abs(snd).max()),stereo_difference_rms=float(np.sqrt(np.mean((snd[:,0]-snd[:,1])**2))))
 class QuietHandler(http.server.SimpleHTTPRequestHandler):
  def log_message(self,*args):pass
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(D)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path='C:/Program Files/Google/Chrome/Application/chrome.exe',headless=True,args=['--autoplay-policy=no-PRIVATE_REFERENCE_REMOVED'])
  page=browser.new_page();page.goto(f'http://127.0.0.1:{server.server_port}/film.mp4')
  playback=page.locator('video').evaluate('''async v=>{
    v.pause();v.currentTime=0;v.muted=false;v.volume=1;
    const ctx=new AudioContext(),src=ctx.createMediaElementSource(v),split=ctx.createChannelSplitter(2);
    const aa=[ctx.createAnalyser(),ctx.createAnalyser()];src.connect(split);src.connect(ctx.destination);
    aa.forEach((a,i)=>{a.fftSize=2048;split.connect(a,i)});
    let peaks=[0,0],audible=[0,0],samples=0;
    const timer=setInterval(()=>{aa.forEach((a,i)=>{let b=new Float32Array(2048);a.getFloatTimeDomainData(b);let r=Math.sqrt(b.reduce((s,x)=>s+x*x,0)/b.length);peaks[i]=Math.max(peaks[i],r);if(r>.005)audible[i]++});samples++},80);
    const ended=new Promise((ok,no)=>{v.onended=ok;v.onerror=()=>no(v.error);setTimeout(()=>no('Playback timeout'),36000)});
    await ctx.resume();await v.play();await ended;clearInterval(timer);
    let out={ended:v.ended,seconds:v.currentTime,muted:v.muted,volume:v.volume,decodedAudioBytes:v.webkitAudioDecodedByteCount,stereoPeakRMS:peaks,audibleSamples:audible,samples,dropped:v.getVideoPlaybackQuality().droppedVideoFrames};await ctx.close();return out;
  }''')
  browser.close()
 server.shutdown();server.server_close()
 assert playback['ended'] and not playback['muted'] and playback['decodedAudioBytes']>0 and min(playback['stereoPeakRMS'])>.005,playback
 record['browser_stereo_playback']=playback
 record['proof']=proof
 (Q/'video-verification.json').write_text(json.dumps(record,indent=2));print(json.dumps(record,indent=2))
if __name__=='__main__':video()
