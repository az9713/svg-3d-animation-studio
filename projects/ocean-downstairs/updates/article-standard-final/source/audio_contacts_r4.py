"""Offline-only cache remix. Does not call audio.fetch, read credentials, or use network."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.io import wavfile
import audio
D=Path(__file__).resolve().parent;A=D/'audio';SR=audio.SR
native_sha=hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest();verification={}
for name in ['all-human-support-r4.json','planted-gait-qa.json']:
 path=D/'checks'/name;r=json.loads(path.read_text());assert r.get('native_sha256',r.get('scene_sha256'))==native_sha,(name,'stale native');assert r['passed'],(name,'actual native gate failed');verification[name]=hashlib.sha256(path.read_bytes()).hexdigest()
# Preserve any prior contact remix by its exact content hash. Original mix/stems/cues stay intact.
if(A/'mix-r4.wav').exists():
 import shutil
 version=A/'contact-mix-versions'/hashlib.sha256((A/'mix-r4.wav').read_bytes()).hexdigest();version.mkdir(parents=True,exist_ok=True)
 for basename in ['mix-r4.wav','cues-r4.json','receipt-r4.json']:
  if(A/basename).exists():shutil.copy2(A/basename,version/basename)
assert all((A/(k+'.mp3')).exists() for k in audio.jobs),'Required cached stem absent'
plan=json.loads((D/'checks/planted-gait-plan.json').read_text());last={};landings=[]
for row in sorted(plan,key=lambda r:(r['actor'],r['frame'])):
 for ix,planted in enumerate(row['planted']):
  key=(row['actor'],ix)
  if planted and last.get(key) is False:landings.append({'actor':key[0],'foot':key[1],'native_frame':row['frame'],'seconds':(row['frame']-1)/24})
  last[key]=planted
out=np.zeros((16*SR,2));cues=[]
def put(k,t,gain,maxdur=None,data=None,extra=None):
 a=audio.read(k) if data is None else data.copy();n=min(len(a),len(out)-round(t*SR),round(maxdur*SR) if maxdur else len(a));a=a[:n].copy()
 if k in ('score','room'):
  tt=np.arange(n)/SR;a*=np.minimum(1,tt/.15)[:,None]*np.minimum(1,(n/SR-tt)/.25)[:,None]
 if k not in ('score','room'):
  tt=np.arange(n)/SR;a*=np.minimum(1,tt/.002)[:,None]*np.minimum(1,(n/SR-tt)/.005)[:,None]
 if k=='score':
  tt=np.arange(n)/SR;duck=np.ones(n)
  for st,en in [(1,2.1),(5.3,6.8),(8.2,10.4)]:duck*=1-.7*(1/(1+np.exp(np.clip(-(tt-st)*15,-50,50))))*(1/(1+np.exp(np.clip((tt-en)*15,-50,50))))
  a*=duck[:,None]
 j=round(t*SR);out[j:j+n]+=a*gain;cues.append(dict(stem=k,start=t,duration=n/SR,gain=gain,**(extra or {})))
for k,t,g,lim in [('score',0,.38,None),('room',0,.065,None),('guide',.95,.52,1.3),('cloth',4.6,.16,1.5),('direct',5.25,.60,1.8),('invite',8.15,.62,2.25),('lock',7.12,.26,.55),('whoosh',12.6,.39,1.5),('whoosh',14.45,.31,1.35)]:put(k,t,g,lim)
# Choose the cached stem's strongest positive short-window energy onset. The
# 140ms excerpt is reused and windowed; its transient is aligned to each landing.
raw=audio.read('footsteps');energy=np.mean(raw**2,axis=1);window=240
rms=np.sqrt(np.convolve(energy,np.ones(window)/window,mode='same'));lag=480
rise=rms[lag:]-rms[:-lag];peak=int(np.argmax(rise))+lag
start=max(0,peak-120);tap=raw[start:start+round(.14*SR)].copy()
tap*=np.minimum(1,np.arange(len(tap))/(.002*SR))[:,None];tap*=np.minimum(1,(len(tap)-np.arange(len(tap)))/(.035*SR))[:,None]
tap/=max(.001,abs(tap).max())
for landing in landings:
 t=landing['seconds'];gain=.070 if t<5 else .060
 put('footsteps',t,gain,data=tap,extra=landing)
out*=min(1,.91/abs(out).max());out[-2400:]*=np.linspace(1,0,2400)[:,None]
wavfile.write(A/'mix-r4.wav',SR,np.int16(out*32767));(A/'cues-r4.json').write_text(json.dumps(cues,indent=2))
receipt={'native_sha256':native_sha,'actual_native_verification_reports_sha256':verification,'onset_excerpt_lead_seconds':(peak-start)/SR,'one_shot_fades_seconds':[.002,.005],'mix':'mix-r4.wav','sha256':hashlib.sha256((A/'mix-r4.wav').read_bytes()).hexdigest(),'seconds':16,'sample_rate':SR,'stereo':True,'peak':float(abs(out).max()),'landing_cues':len(landings),'footstep_cache_excerpt_seconds':[start/SR,(start+len(tap))/SR],'unchanged_cue_stems':['score','room','guide','cloth','direct','invite','lock','whoosh'],'source_cache':{k:hashlib.sha256((A/(k+'.mp3')).read_bytes()).hexdigest() for k in audio.jobs},'scope':'Strictly offline reuse of cached ElevenLabs stems. One windowed footstep transient aligned to each authored first-planted support sample; actual saved-native all-six support and all-surface terrain gates above are required to pass on the same hash before remix. Other body/prop collision and anatomical audit results remain separate and cannot be inferred as passed from an audio remix. Source first-planted event quantization error is at most0.326ms, cached onset lead is recorded. All one-shot edges have2ms attack and5ms release; footsteps additionally35ms tail fade. No Foley perception or lip-sync acceptance claim. Original mix.wav and cues.json retained unchanged.'}
(A/'receipt-r4.json').write_text(json.dumps(receipt,indent=2));print('OFFLINE_AUDIO_R4_DONE',len(landings),flush=True)
