"""Test the published encode, including an unmuted browser run from start to finish."""
from pathlib import Path
import hashlib, json, subprocess, tempfile, os
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy.io import wavfile
from playwright.sync_api import sync_playwright

D=Path(__file__).resolve().parent
film=D/'The-Borrowed-Minute.mp4'
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(film)]))
video, sound=info['streams']
assert (video['width'],video['height'],video['avg_frame_rate'],video['nb_frames'])==(1280,720,'24/1','360')
assert sound['channels']==2 and sound['sample_rate']=='48000'
assert float(video['duration'])==float(sound['duration'])==15
times=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(film)]))
pts=[float(f['best_effort_timestamp_time']) for f in times['frames']]
assert np.allclose(pts,np.arange(360)/24,atol=.000001)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(film),'-f','null','-'],check=True)
cap=cv2.VideoCapture(str(film)); hashed=set(); selected={}; dif=[]; prev=None
beats={1:'Noon',45:'First note',63:'Taps from the egg',90:'The shell opens',131:'Brake',164:'Mama?',198:'Empty hatch',218:'Waiting',245:'Back to the chick',252:'Chick clearing the rim',278:'Wing settling',331:'Answering note'}
count=0
while True:
    ok,frame=cap.read()
    if not ok: break
    count+=1;hashed.add(hashlib.sha256(frame.tobytes()).digest())
    if count in beats:selected[count]=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
    tiny=cv2.cvtColor(cv2.resize(frame,(160,90)),cv2.COLOR_BGR2GRAY)
    if prev is not None:dif.append(float(cv2.absdiff(tiny,prev).mean()))
    prev=tiny
cap.release()
assert count==360
sheet=Image.new('RGB',(4*384,3*244),(25,24,21)); draw=ImageDraw.Draw(sheet)
for i,(f,img) in enumerate(selected.items()):
    x=i%4*384;y=i//4*244;sheet.paste(img.resize((384,216),Image.Resampling.LANCZOS),(x,y))
    draw.text((x+8,y+222),f'{(f-1)/24:05.2f}s   {beats[f]}',fill=(241,223,187))
sheet.save(D/'Film-contact-sheet.jpg',quality=94)
decoded=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(film),
    '-map','0:a','-f','f32le','-ar','48000','-ac','2','-']),dtype='<f4').reshape(-1,2)[:720000]
rate,master=wavfile.read(D/'audio/mix.wav');ref=master/32768
assert decoded.shape==ref.shape
corr=[float(np.corrcoef(decoded[:,i],ref[:,i])[0,1]) for i in range(2)]
assert min(corr)>.97
hits=[]
for t in [1.84,2.39,5.42,6.68,8.21,8.78,13.55]:
    idx=round(t*rate);seg=decoded[idx:idx+4800]
    hits.append({'target_s':t,'peak_s':round(t+np.argmax(np.max(abs(seg),axis=1))/rate,5),
                 'peak_dbfs':round(float(20*np.log10(abs(seg).max())),2)})
with sync_playwright() as p:
    options=dict(headless=True,args=['--autoplay-policy=no-user-gesture-required','--allow-file-access-from-files'])
    chrome=os.getenv('CHROME_PATH','C:/Program Files/Google/Chrome/Application/chrome.exe')
    if Path(chrome).is_file():options['executable_path']=chrome
    browser=p.chromium.launch(**options);page=browser.new_page();page.goto(film.as_uri())
    page.wait_for_selector('video');page.set_default_timeout(35000)
    playback=page.locator('video').evaluate("""async v=>{
      v.pause();v.muted=false;v.volume=1;v.currentTime=0;
      const ended=new Promise((res,rej)=>{v.addEventListener('ended',res,{once:true});
        v.addEventListener('error',()=>rej(v.error.message),{once:true})});
      await v.play();await Promise.race([ended,new Promise((_,rej)=>setTimeout(()=>rej('playback timeout'),28000))]);
      return {ended:v.ended,muted:v.muted,seconds:v.currentTime,
        videoFrames:v.getVideoPlaybackQuality().totalVideoFrames,
        dropped:v.getVideoPlaybackQuality().droppedVideoFrames,decodedAudioBytes:v.webkitAudioDecodedByteCount};
    }""")
    browser.close()
assert playback['ended'] and not playback['muted'] and playback['decodedAudioBytes']>0
record=dict(file=film.name,sha256=hashlib.sha256(film.read_bytes()).hexdigest(),bytes=film.stat().st_size,
    format='H.264 / AAC',dimensions=[1280,720],fps=24,seconds=15,all_frames_decoded=count,
    distinct_decoded_frames=len(hashed),frame_timestamps='all 360 within one microsecond of the 24 fps grid',
    largest_thumbnail_luma_change={'frame':int(np.argmax(dif)+2),'mean_8bit':round(max(dif),2)},
    audio_rate_hz=rate,audio_channels=2,encoded_audio_master_correlation=corr,cue_peak_checks=hits,
    browser_playback=playback)
record['measured_call_peaks_hz']={}
for label,start,duration,hz in [('adult_CU',1.91,.25,784),('chick_coo',13.62,.30,622.25)]:
    z=np.mean(decoded[round(start*rate):round((start+duration)*rate)],axis=1)
    freq=float(np.argmax(abs(np.fft.rfft(z*np.hanning(len(z)))))*rate/len(z))
    assert abs(freq-hz)<22,(label,freq)
    record['measured_call_peaks_hz'][label]=round(freq,2)
speech_model=os.environ.get('BM_SPEECH_MODEL')
if not speech_model:
    cache=Path.home()/'.cache/huggingface/hub/models--Systran--faster-whisper-small.en/snapshots'
    speech_model=next((str(d) for d in sorted(cache.glob('*')) if (d/'model.bin').is_file()),None)
if speech_model:
    from faster_whisper import WhisperModel
    engine=WhisperModel(speech_model,device='cpu',compute_type='int8')
    with tempfile.TemporaryDirectory() as tmp:
        snippet=Path(tmp)/'dialogue.wav'
        subprocess.run(['ffmpeg','-v','error','-ss','6.1','-t','1.85','-i',str(film),'-ar','16000','-ac','1',str(snippet)],check=True)
        words=' '.join(seg.text.strip() for seg in engine.transcribe(str(snippet),language='en',vad_filter=False)[0])
    assert 'mama' in words.lower() or 'momma' in words.lower(),words
    record['independent_dialogue_transcription']={'model':'faster-whisper-small.en','excerpt_seconds':[6.1,7.95],'text':words}
(D/'playback-check.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record,indent=2))
