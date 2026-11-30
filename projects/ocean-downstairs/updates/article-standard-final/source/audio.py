"""ElevenLabs music, original foley and speech; credentials read locally only."""
from pathlib import Path
import json,hashlib,subprocess,concurrent.futures,os
import numpy as np,requests
from scipy.io import wavfile
D=Path(__file__).resolve().parent;A=D/'audio';A.mkdir(exist_ok=True);SR=48000
jobs={
'score':('music',dict(model_id='music_v2',music_length_ms=16000,force_instrumental=True,prompt='Sixteen second warm luminous chamber miniature inside a grand natural history museum. Gentle harp, softly bowed cello and a playful airy flute. Opening wistful isolated high notes; from six seconds an ascending phrase reveals underwater wonder, from ten seconds the tune opens into a joyful lilting shared flight, warm elegant final cadence at sixteen seconds. Instrumental only, no voice or sound effects. Light intimate acoustic texture, not an epic trailer.')),
'room':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=16,prompt_influence=.8,text='Quiet spacious stone museum interior, very soft distant aquarium water hum, airy room tone, subtle reverberation, no voices or music.')),
'footsteps':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=2.5,prompt_influence=.8,text='Several children hurrying up stone stairs in a big museum. Quick overlapping light shoe taps, dry clear transient footsteps with a gentle stone room echo. No talking, no music.')),
'cloth':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=1.5,prompt_influence=.8,text='Soft short cloth wiping a polished glass mirror, two delicate squeaks and a low quiet bronze hinge creak, isolated close foley. No talking or music.')),
'lock':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=.7,prompt_influence=.8,text='One single small positive brass locking latch click, clear soft metallic tick and very short resonance, isolated silence.')),
'whoosh':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=1.5,prompt_influence=.8,text='Small happy group of children making one playful delighted breathy whooooosh sound as if pretending to fly together. Gentle intimate cheerful voices, no words or music.')),
'guide':('text-to-speech/nPczCjzI2devNBz1zQrb',dict(model_id='eleven_multilingual_v2',text='Come see the ray!',voice_settings=dict(stability=.35,similarity_boost=.7,style=.25))),
'direct':('text-to-speech/EXAVITQu4vr4xnSDxMaL',dict(model_id='eleven_multilingual_v2',text='Back a bit. Stop!',voice_settings=dict(stability=.35,similarity_boost=.7,style=.28))),
'invite':('text-to-speech/EXAVITQu4vr4xnSDxMaL',dict(model_id='eleven_multilingual_v2',text='You can fly with it down here!',voice_settings=dict(stability=.35,similarity_boost=.7,style=.28)))
}
def fetch(k):
 path=A/(k+'.mp3');rec=A/(k+'.json')
 if path.exists() and rec.exists():return
 env=Path(os.getenv('OCEAN_ENV_FILE',str(D.parents[2]/'.env')))
 key=os.getenv('ELEVENLABS_API_KEY') or next(v.split('=',1)[1].strip().strip(chr(34)).strip(chr(39)) for v in env.read_text(encoding='utf-8-sig').splitlines() if v.lower().startswith('elevenlabs_api_key='))
 ep,body=jobs[k];r=requests.post('https://api.elevenlabs.io/v1/'+ep,json=body,headers={'xi-api-key':key},timeout=240)
 if not r.ok:raise RuntimeError(f'{k}: HTTP {r.status_code}: {r.text[:180]}')
 path.write_bytes(r.content);rec.write_text(json.dumps(dict(provider='ElevenLabs',endpoint=ep,request=body,request_id=r.headers.get('request-id'),bytes=len(r.content),sha256=hashlib.sha256(r.content).hexdigest()),indent=2));print('AUDIO_RECEIVED',k,flush=True)
def read(k):
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(A/(k+'.mp3')),'-ac','2','-ar',str(SR),'-f','f32le','-'])
 a=np.frombuffer(raw,np.float32).reshape(-1,2).copy()
 if k in ('guide','direct','invite','lock'):
  hit=np.where(abs(a).max(axis=1)>.035*abs(a).max())[0]
  a=a[max(0,hit[0]-240):min(len(a),hit[-1]+2400)]
 return a/max(.001,abs(a).max())
def main():
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(fetch,jobs))
 out=np.zeros((16*SR,2));cues=[]
 def put(k,t,gain,maxdur=None):
  a=read(k);n=min(len(a),len(out)-round(t*SR),round(maxdur*SR) if maxdur else len(a));a=a[:n].copy()
  if k in ('score','room'):
   tt=np.arange(n)/SR;a*=np.minimum(1,tt/.15)[:,None]*np.minimum(1,(n/SR-tt)/.25)[:,None]
  if k=='score':
   tt=np.arange(n)/SR;duck=np.ones(n)
   for st,en in [(1,2.1),(5.3,6.8),(8.2,10.4)]:duck*=1-.7*(1/(1+np.exp(np.clip(-(tt-st)*15,-50,50))))*(1/(1+np.exp(np.clip((tt-en)*15,-50,50))))
   a*=duck[:,None]
  j=round(t*SR);out[j:j+n]+=a*gain;cues.append(dict(stem=k,start=t,duration=n/SR,gain=gain))
 for k,t,g,lim in [('score',0,.38,None),('room',0,.065,None),('guide',.95,.52,1.3),('footsteps',1.6,.22,2.4),('cloth',4.6,.16,1.5),('direct',5.25,.60,1.8),('invite',8.15,.62,2.25),('lock',7.12,.26,.55),('footsteps',9.8,.25,2.2),('whoosh',12.6,.39,1.5),('whoosh',14.45,.31,1.35)]:put(k,t,g,lim)
 out*=min(1,.91/abs(out).max());out[-2400:]*=np.linspace(1,0,2400)[:,None]
 wavfile.write(A/'mix.wav',SR,np.int16(out*32767));(A/'cues.json').write_text(json.dumps(cues,indent=2));print('AUDIO_MIX_OK',flush=True)
if __name__=='__main__':main()
