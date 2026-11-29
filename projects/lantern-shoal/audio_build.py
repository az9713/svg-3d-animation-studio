"""Authorized local ElevenLabs requests. Never logs or saves credentials."""
from pathlib import Path
import requests, json, hashlib, subprocess, concurrent.futures, numpy as np
from scipy.io import wavfile
R=Path(__file__).resolve().parent;A=R/'audio';SR=48000
voices={'boy':'EXAVITQu4vr4xnSDxMaL','dad':'JBFqnCBsd6RMkjVDRZzb'}
calls={
 'score':('music',dict(model_id='music_v2',music_length_ms=16000,force_instrumental=True,prompt='Sixteen second original cinematic Japanese harbor miniature, beautiful intimate solo cello and shakuhachi with soft plucked koto. Cold misty dangerous opening, a red lantern fish rises at four seconds, warm soaring hopeful phrase from six to ten seconds, tender reunion at twelve seconds, smiling luminous final cadence. Instrumental only, no voices, no ocean foley. Leave space for dialogue.')),
 'harbor':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=16,text='Cold foggy Japanese fishing harbor, wind softly blowing and low sea waves washing against a stone pier, quiet small ferry diesel rumble, atmospheric continuous stereo ambience, no music and no voices.',prompt_influence=.7)),
 'clip':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=1,text='One metal spring clip snaps closed on a lantern handle, close dry foley, single crisp click.',prompt_influence=.8)),
 'reel':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=2,text='Small wooden kite reel spinning and ratcheting under tension, taut cord with a brief crisp paper kite snap in wind, intimate foley, no music.',prompt_influence=.8)),
 'rope':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=1.3,text='A thick coiled marine rope thrown onto a wooden pier bollard, gentle whirling swish then soft heavy rope thump, one action isolated.',prompt_influence=.8)),
 'boots':('sound-generation',dict(model_id='eleven_text_to_sound_v3',duration_seconds=1.5,text='Small child running briskly in rubber boots down a wooden gangplank, six quick hollow drumming footsteps, close dry foley.',prompt_influence=.8)),
}
for name,who,line in [('dad-pier','boy','Dad’s on the pier!'),('hold','dad','Hold on!'),('there','boy','There!'),('fish','dad','You saw my fish?'),('everybody','boy','EVERYBODY saw it!')]:
 calls[name]=('text-to-speech/'+voices[who],dict(text=line,model_id='eleven_multilingual_v2',voice_settings={'stability':.35,'similarity_boost':.70,'style':.65,'speed':1.12}))
def fetch(k):
 p=A/(k+'.mp3')
 if p.exists():return
 token=next(l.split('=',1)[1].strip().strip(chr(34)).strip(chr(39)) for l in (R.parents[2]/'.env').read_text(encoding='utf-8-sig').splitlines() if l.lower().startswith('elevenlabs_api_key='))
 ep,body=calls[k];resp=requests.post('https://api.elevenlabs.io/v1/'+ep,json=body,headers={'xi-api-key':token},timeout=240)
 if not resp.ok:raise RuntimeError(f'{k}: HTTP {resp.status_code}: {resp.text[:180]}')
 p.write_bytes(resp.content);(A/(k+'.json')).write_text(json.dumps(dict(provider='ElevenLabs',endpoint=ep,request=body,request_id=resp.headers.get('request-id'),sha256=hashlib.sha256(resp.content).hexdigest()),indent=2));print(k,'received',flush=True)
def signal(k):
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(A/(k+'.mp3')),'-f','f32le','-ac','2','-ar',str(SR),'-']);a=np.frombuffer(raw,np.float32).reshape(-1,2).copy()
 if k in ['dad-pier','hold','there','fish','everybody','clip']:
  level=np.max(abs(a),axis=1);ii=np.where(level>max(.003,level.max()*.02))[0]
  if len(ii):a=a[max(0,ii[0]-240):min(len(a),ii[-1]+2400)]
 return a/(np.max(abs(a))+1e-9)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(fetch,calls))
 out=np.zeros((16*SR,2));cues=[]
 def put(k,start,dur,amp):
  a=signal(k);speed=max(1,len(a)/SR/dur)
  if speed>1:
   idx=np.arange(int(len(a)/speed))*speed;a=np.stack([np.interp(idx,np.arange(len(a)),a[:,j]) for j in (0,1)],axis=1)
  n=min(len(a),int(dur*SR),len(out)-round(start*SR));a=a[:n];tt=np.arange(n)/SR;env=np.minimum(1,tt/.015)*np.minimum(1,(n/SR-tt)/.05)
  if k=='score':
   for c in [.2,1.7,6.1,13.0,14.35]:env*=1-.82*np.exp(-((tt-c)/.68)**4)
  out[round(start*SR):round(start*SR)+n]+=a*env[:,None]*amp;cues.append(dict(source=k,start=start,duration=n/SR,speed_adjustment=speed))
 put('score',0,16,.32);put('harbor',0,16,.18)
 for args in [('dad-pier',.12,1.25,.70),('hold',1.7,.85,.63),('clip',3.9,.35,.5),('reel',4.12,1.5,.3),('there',6.12,.6,.73),('rope',10.55,1.05,.52),('boots',11.8,1.25,.48),('fish',13.06,1.05,.75),('everybody',14.30,1.35,.85)]:put(*args)
 peak=np.max(abs(out));out*=.92/max(.92,peak);wavfile.write(A/'mix.wav',SR,(out*32767).astype('int16'));(A/'cues.json').write_text(json.dumps(cues,indent=2));print('MIX_READY',float(peak),flush=True)
