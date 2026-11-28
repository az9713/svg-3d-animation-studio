from pathlib import Path
import concurrent.futures, hashlib, json, subprocess
import numpy as np, requests
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d
ROOT=Path(__file__).resolve().parent; AUDIO=ROOT/'audio'; AUDIO.mkdir(exist_ok=True)
music="15 second original chamber score for a jewel beetle in a forest, tender pizzicato cello walking bass, bassoon answering a celesta, impish silent movie comedy, small and intimate, middle section hushed and luminous, comic space at end. Instrumental, no vocals, no percussion."
effects={'glass':(.8,'One single clear pitched hollow BONK on a small thick glass jar, close dry foley, a firm round plunk with a tiny bright glass ring, immediate onset followed by decay. No breaking, no rattling or room sounds.'),'wings':(2.1,'Close-up small beetle taking flight, delicate rising fluttering insect wing buzz, high intimate papery motor sound, no other sounds.'),'steps':(2,'Close dry foley of tiny brisk purposeful footsteps on a crisp autumn leaf, alternating delicate taps and rustles in a comic march, alone.'),'forest':(15,'Quiet damp forest at dawn, airy gentle woodland room tone and a distant bird, soft subtle leaf movement, no music.')}
def fetch(k):
 path=AUDIO/(k+'.mp3')
 if path.is_file():return
 token=next(l.split('=',1)[1].strip().strip(chr(34)).strip(chr(39)) for l in (ROOT.parents[1]/'.env').read_text(encoding='utf-8-sig').splitlines() if l.lower().startswith('elevenlabs_api_key='))
 if k=='score':ep='music';body=dict(model_id='music_v2',prompt=music,music_length_ms=15000,force_instrumental=True)
 else:ep='sound-generation';secs,prompt=effects[k];body=dict(model_id='eleven_text_to_sound_v3',text=prompt,duration_seconds=secs,prompt_influence=.8)
 resp=requests.post('https://api.elevenlabs.io/v1/'+ep,json=body,headers={'xi-api-key':token},timeout=160);resp.raise_for_status();path.write_bytes(resp.content)
 (AUDIO/(k+'.json')).write_text(json.dumps(dict(endpoint=ep,request=body,request_id=resp.headers.get('request-id'),sha256=hashlib.sha256(resp.content).hexdigest()),indent=2))
 print(k,'OK',flush=True)
def signal(k):
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(AUDIO/(k+'.mp3')),'-f','f32le','-ac','2','-ar','48000','-'])
 a=np.frombuffer(raw,np.float32).reshape(-1,2).copy()
 if k=='glass':
  peak=abs(a).max(axis=1); hits=np.where(peak>.16*peak.max())[0];a=a[max(0,hits[0]-16):]
 return a/(abs(a).max()+1e-9)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(fetch,['score',*effects]))
 sr=48000;out=np.zeros((15*sr,2));t=np.arange(len(out))/sr
 cues=[]
 def put(k,start,seconds,amp,fade=.04,source_offset=0):
  snd=signal(k)[int(source_offset*sr):];a=int(round(start*sr));n=min(len(out)-a,len(snd),int(seconds*sr));u=np.arange(n)/sr
  env=np.minimum(1,(seconds-u)/fade).clip(0,1)
  if k!='glass':env*=np.minimum(1,u/fade)
  if k=='score':
   for c in [1.625,11.875]:env*=1-.83*np.exp(-((u-c)/.32)**2)
   env*=1-.74*np.exp(-((u-12.85)/.65)**2)
   env*=1-.38*np.clip((u-13.25)/.7,0,1)
  out[a:a+n]+=snd[:n]*env[:,None]*amp
  cues.append(dict(source=k,start=start,duration=n/sr,source_offset=source_offset))
 def foley(label,start,snd,amp):
  a=round(start*sr);n=len(snd)
  out[a:a+n]+=amp*snd[:,None]
  cues.append(dict(source=label,start=start,duration=n/sr))
 def squeak(start,dur,freq,drift,amp):
  u=np.arange(round(dur*sr))/sr;env=np.sin(np.pi*u/dur)**2
  phase=2*np.pi*np.cumsum(freq+drift*u/dur+31*np.sin(u*48))/sr
  foley('Synthesized friction squeak',start,env*(np.sin(phase)+.28*np.sin(2*phase))/.99,amp)
 put('score',0,15,.37,.23);put('forest',0,15,.14,.28)
 for hit,d in [(1.625,.65),(11.875,.65)]:
  put('wings',hit-d,d,.36);put('glass',hit,.75,.85)
 squeak(1.81,.65,670,-360,.16)
 put('steps',4.1,1.30,.105,.12,.40)
 put('steps',7.3,1.7,.16)
 u=np.arange(round(.11*sr))/sr
 foley('Synthesized release pop',8.38,np.sin(2*np.pi*(440*u-1300*u*u))*np.exp(-41*u)*np.minimum(1,u/.004),.20)
 squeak(9.31,.12,840,410,.18);squeak(9.59,.14,970,-390,.18)
 for i,tap in enumerate([13.53,13.75,13.97,14.19,14.41,14.63]):
  put('steps',tap,.165,[.39,.48,.43,.48,.44,.52][i],.009,[.19,.69,.19,.69,.19,.69][i])
 out*=.9/max(.7,abs(out).max());wavfile.write(AUDIO/'mix.wav',sr,(out*32767).astype('int16'))
 (AUDIO/'cues.json').write_text(json.dumps(sorted(cues,key=lambda x:x['start']),indent=2))
 print('MIX_OK',flush=True)
