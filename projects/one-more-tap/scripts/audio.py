from pathlib import Path
import concurrent.futures,hashlib,json,subprocess
import numpy as np,requests
from scipy.io import wavfile
from dotenv import dotenv_values
D=Path(__file__).resolve().parents[1];A=D/'audio';SR=48000
spec={
 'score':('music',dict(model_id='music_v2',prompt='Original 16 second 1930s silver screen theatre miniature. Elegant muted clarinet, brushed string bass and sustained warm strings. Playful intrigue becomes generous warm curtain call. Very sparse musical gestures, long held notes, no percussion, no piano attacks, no footsteps, no vocals. Leave room for tap dancing foley.',music_length_ms=16000,force_instrumental=True)),
 'tap':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='Exactly one isolated short dry tap dance shoe heel striking a wooden theatre stage, a crisp sharp click with a short wooden resonance, immediate attack then silence, no extra taps, no music.',duration_seconds=.7,prompt_influence=.9)),
 'hammer':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='Exactly one isolated small carpenter hammer strike on a wooden board, a single dry firm TOK with immediate onset, quiet short resonance, no other knocks, no music.',duration_seconds=.7,prompt_influence=.9)),
 'applause':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='Warm applause from an intimate theatre audience, gently swelling appreciative hand clapping and one happy cheer, no words, no music.',duration_seconds=5,prompt_influence=.8)),
 'squeak':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='One short comical creak of a loose wooden floorboard under a shoe, high little squeak bending down, isolated, no knock no footsteps no music.',duration_seconds=.8,prompt_influence=.9))}
def fetch(name):
 p=A/(name+'.mp3')
 if p.exists():return
 env={k.lower():v for k,v in dotenv_values(D.parents[2]/'.env').items()};token=env.get('elevenlabs_api_key')
 if not token:raise RuntimeError('Existing environment has no ElevenLabs key')
 ep,body=spec[name];r=requests.post('https://api.elevenlabs.io/v1/'+ep,headers={'xi-api-key':token},json=body,timeout=240)
 if r.status_code!=200:raise RuntimeError(f'{name}: HTTP {r.status_code}')
 p.write_bytes(r.content);(A/(name+'.json')).write_text(json.dumps(dict(provider='ElevenLabs',endpoint=ep,request=body,request_id=r.headers.get('request-id'),sha256=hashlib.sha256(r.content).hexdigest()),indent=2));print('Fetched',name,flush=True)
def signal(name):
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(A/(name+'.mp3')),'-ac','2','-ar',str(SR),'-f','f32le','-']),np.float32).reshape(-1,2).copy()
 if name in ['tap','hammer','squeak']:
  env=np.max(abs(a),axis=1);idx=np.where(env>env.max()*.12)[0];a=a[max(0,idx[0]-24):]
 return a/(abs(a).max()+1e-8)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(fetch,spec))
 out=np.zeros((16*SR,2));cues=[]
 def put(name,t,dur,gain,pan=0):
  a=signal(name)[:round(dur*SR)];n=min(len(a),len(out)-round(t*SR));a=a[:n];fade=min(round(.04*SR),n//3)
  if name not in ['tap','hammer']:a[:fade]*=np.linspace(0,1,fade)[:,None]
  a[-fade:]*=np.linspace(1,0,fade)[:,None]
  if name in ['tap','hammer']:a*=np.exp(-np.arange(n)/SR*15)[:,None]
  a*=np.array([1-max(0,pan)*.35,1+min(0,pan)*.35])[None,:]
  out[round(t*SR):round(t*SR)+n]+=a*gain;cues.append(dict(source=name,start=t,duration=n/SR,gain=gain,pan=pan))
 put('score',0,16,.16)
 contacts=json.loads((A/'contacts.json').read_text())
 for e in contacts:
  gain=(.92 if e['frame']==76 else .50 if e['frame'] in [52,60] else .66) if e['source']=='shoe' else (.38 if e['offscreen'] else .66)
  put('tap' if e['source']=='shoe' else 'hammer',e['time'],.19,gain,-.25 if e['source']=='shoe' else .25)
 put('applause',10.5,5,.42);put('squeak',15.35,.63,.72)
 out*=.93/max(.93,abs(out).max());wavfile.write(A/'mix.wav',SR,(out*32767).astype('int16'))
 (A/'cues.json').write_text(json.dumps(cues,indent=2));print('MIX_OK',flush=True)
