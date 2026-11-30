"""ElevenLabs requests use only the existing project .env; receipts omit credentials."""
from pathlib import Path
import json,hashlib,requests,subprocess,concurrent.futures
import numpy as np
from scipy.io import wavfile
from dotenv import dotenv_values
D=Path(__file__).resolve().parent;A=D/'audio';A.mkdir(exist_ok=True)
ROOT=D.parents[2] if len(D.parents)>2 else D.parent
score='Sixteen-second original miniature medieval chamber comedy: courtly plucked lute and recorder duet, warm viol drone, tiny tabor pulse. A stately brave entrance, then delicate comic effort, a small resolving pluck around nine seconds, airy pause for a dragon sigh at eleven, a wry unanswered recorder question in the final three seconds. Elegant illuminated manuscript come alive. Instrumental, no vocals, no modern synths or drums.'
effects={
 'steel':(1.4,'A single medieval sword gently drawn from a leather scabbard, bright short steel shing, dry close foley, no voices no music.'),
 'put-down':(.8,'A single light steel sword laid flat on packed earth, soft metal clink and short dry thud, close intimate foley, no ringing clang, no voices.'),
 'heave':(3.0,'Long wooden tournament lance being pulled with effort out of a tight leathery crevice, dry wooden creaking friction, a little stop start strain, ends in one small satisfying cork pop, close foley, no voices no music.'),
 'sigh':(1.8,'A friendly large dragon quietly exhales one relieved airy smoky sigh through its nostrils, warm low breath and soft billowing whoosh, not a roar, no words, no music.'),
 'armor':(1.6,'One medieval knight removes his steel helmet and adjusts rolled fabric sleeves, tiny gentle chainmail and metal rattles then cloth rustles, quiet close dry foley, no voices no music.'),
 'steps':(2.0,'A large friendly creature makes three slow heavy soft padded footfalls on earth, soft leather and light grit, no roar, no voices, no music.')}
def fetch(k):
 dst=A/(k+'.mp3')
 if dst.exists():return
 conf=dotenv_values(ROOT/'.env');token=next(v for k,v in conf.items() if k.lower()=='elevenlabs_api_key')
 endpoint='music' if k=='score' else 'sound-generation'
 body=dict(model_id='music_v2',prompt=score,music_length_ms=16000,force_instrumental=True) if k=='score' else dict(model_id='eleven_text_to_sound_v3',text=effects[k][1],duration_seconds=effects[k][0],prompt_influence=.65)
 r=requests.post('https://api.elevenlabs.io/v1/'+endpoint,headers={'xi-api-key':token},json=body,timeout=200)
 if r.status_code!=200:raise RuntimeError(f'{k}: ElevenLabs HTTP {r.status_code}; {r.text[:250]}')
 dst.write_bytes(r.content)
 (A/(k+'.json')).write_text(json.dumps(dict(provider='ElevenLabs',endpoint=endpoint,body=body,request_id=r.headers.get('request-id'),sha256=hashlib.sha256(r.content).hexdigest()),indent=2))
 print(k,'generated',len(r.content),'bytes',flush=True)
def signal(k):
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(A/(k+'.mp3')),'-f','f32le','-ac','2','-ar','48000','-'])
 a=np.frombuffer(raw,np.float32).reshape(-1,2).copy();return a/max(.001,float(abs(a).max()))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(fetch,['score',*effects]))
 sr=48000;mix=np.zeros((16*sr,2));cues=[]
 def put(k,start,dur,gain,pan=0):
  snd=signal(k);a=round(start*sr);n=min(len(snd),round(dur*sr),len(mix)-a);snd=snd[:n]
  u=np.arange(n)/sr;env=np.minimum(1,u/.025)*np.minimum(1,(dur-u)/.09)
  if k=='score':
   env*=np.minimum(1,(16-u)/.45)
   for c in [8.92,10.85,13.5]:env*=1-.55*np.exp(-((u-c)/.5)**2)
  mix[a:a+n]+=snd*env[:,None]*gain*np.array([1-max(0,pan)*.4,1+min(0,pan)*.4])
  cues.append(dict(source=k,start=start,duration=n/sr,gain=gain,pan=pan))
 put('score',0,16,.30)
 put('steel',.35,1.4,.35,-.3);put('put-down',3.45,.8,.3,-.5)
 put('steps',.1,1.5,.2,.5);put('heave',6.05,3,.5,.1)
 put('put-down',11.4,.6,.2,-.4);put('sigh',10.70,1.8,.6,.35)
 put('steps',12.10,2,.3,.6);put('armor',13.7,1.6,.45,-.25)
 peak=float(abs(mix).max());mix*=.89/max(.89,peak)
 wavfile.write(A/'mix.wav',sr,np.int16(np.clip(mix,-1,1)*32767))
 (A/'cues.json').write_text(json.dumps(cues,indent=2))
 (A/'mix-measurements.json').write_text(json.dumps(dict(sample_rate=sr,channels=2,seconds=16,peak=float(abs(mix).max()),rms=[float(np.sqrt((mix[:,i]**2).mean())) for i in range(2)],spoken_lines='None. The physical joke is deliberately wordless.'),indent=2))
 print('AUDIO_MIX_READY',flush=True)
