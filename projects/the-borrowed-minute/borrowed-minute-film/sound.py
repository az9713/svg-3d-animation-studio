"""Compose a 15-second stereo master from cached ElevenLabs stems and timed foley."""
from pathlib import Path
import os,json,hashlib,subprocess,concurrent.futures
import requests,numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
D=Path(__file__).resolve().parent
A=D/'audio';A.mkdir(exist_ok=True)
SR=48000
requests_to_make={
 'score':('music',dict(model_id='music_v2',music_length_ms=15000,force_instrumental=True,prompt='Intimate stop-motion cuckoo-clock miniature. Spare soft pizzicato viola, celesta, warm solo cello. Playful expectant opening, big rests in the middle, tender sustained resolution. Instrumental, no singing, no bird calls, no percussion; leave room for dialogue.')),
 'mama':('text-to-speech/EXAVITQu4vr4xnSDxMaL',dict(text='Mama?',model_id='eleven_multilingual_v2',voice_settings={'stability':.35,'similarity_boost':.7,'style':.6})),
 'crack':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='A delicate speckled bird egg cracks twice then pieces of thin eggshell gently fall into a soft twig nest. Dry close-miked miniature foley, isolated.',duration_seconds=1.3)),
 'cart':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='An antique brass clockwork carriage rolls gently on two little wheels, tiny short clicking gears turning, dry close-up miniature mechanism.',duration_seconds=2.0)),
 'wood':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='A single mellow wooden hinge slowly creaks softly as a carved wooden wing folds around a baby bird. Intimate, gentle little creak. No ambient sounds.',duration_seconds=1.25))}
def fetch(k):
 f=A/(k+'.mp3')
 if f.is_file():return
 key=os.getenv('ELEVENLABS_API_KEY')
 if not key:key=next(l.partition('=')[2].strip().strip('"').strip("'") for l in (D.parents[1]/'.env').read_text(encoding='utf-8-sig').splitlines() if l.lower().startswith('elevenlabs_api_key='))
 endpoint,body=requests_to_make[k]
 r=requests.post('https://api.elevenlabs.io/v1/'+endpoint,json=body,headers={'xi-api-key':key},timeout=200)
 r.raise_for_status();f.write_bytes(r.content)
 (A/(k+'.json')).write_text(json.dumps({'endpoint':endpoint,'request':body,'sha256':hashlib.sha256(r.content).hexdigest()},indent=2))
 print(k,'received',flush=True)
def read(k):
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(A/(k+'.mp3')),'-f','f32le','-ac','2','-ar',str(SR),'-']),np.float32).reshape(-1,2)
 if k!='score':
  active=np.where(np.abs(a).max(axis=1)>.05*np.abs(a).max())[0]
  if len(active):a=a[max(0,active[0]-480):active[-1]+2400]
 return a/(np.abs(a).max()+1e-9)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:list(ex.map(fetch,requests_to_make))
 out=np.zeros((15*SR,2));cues=[]
 def add(k,t,sound,amp):
  if sound.ndim==1:sound=sound[:,None]
  n=min(len(sound),len(out)-round(t*SR));out[round(t*SR):round(t*SR)+n]+=sound[:n]*amp;cues.append([k,t,round(n/SR,4)])
 def tone(k,t,sec,hz,amp,part=.26,sleepy=False):
  u=np.arange(round(sec*SR))/SR
  f=hz*(1+.025*np.exp(-u/.06)-(.065 if sleepy else .014)*u/sec+.006*np.sin(2*np.pi*6*u))
  p=np.cumsum(2*np.pi*f/SR);env=np.minimum(1,u/.035)*np.minimum(1,(sec-u)/(.21 if sleepy else .05))
  add(k,t,env*(np.sin(p)+part*np.sin(2*p)+.09*np.sin(3*p))/(1+part+.09),amp)
 def tap(k,t,f,amp):
  u=np.arange(3500)/SR
  add(k,t,np.exp(-u*91)*(np.sin(2*np.pi*f*u)+.3*np.sin(2*np.pi*(1.87*f)*u)),amp)
 score=read('score');u=np.arange(len(score))/SR
 env=np.interp(u,[0,.2,1.45,2.3,3.2,5.8,6.2,9.55,10.3,12.1,12.9,15],[0,.37,.32,.10,.27,.25,0,0,.27,.3,0,0])
 add('ElevenLabs score',0,score*env[:,None],.7)
 for t in [.12,.64,1.14]:tap('clock tick',t,1920,.14)
 add('brass wheels',.7,read('cart'),.23)
 tone('cuckoo upper note',1.84,.46,784,.50)
 for t in [2.39,2.68]:tap('egg tap',t,2200,.36)
 add('eggshell',3.16,read('crack'),.38);tap('brake latch',5.42,1070,.64)
 mama=resample_poly(read('mama'),4,5,axis=0)
 add('Mama?',6.68,mama,.83)
 for t,f in [(8.21,1500),(8.78,1160)]:tap('exposed clock tick',t,f,.43)
 add('hinge',10.69,read('wood'),.28)
 tone('chick lower note',13.55,.75,622.25,.43,.20,True)
 out*=.90/max(.90,np.abs(out).max())
 wavfile.write(A/'mix.wav',SR,np.int16(np.clip(out,-1,1)*32767))
 (A/'cues.json').write_text(json.dumps(cues,indent=2))
 print('MIX_READY',flush=True)
