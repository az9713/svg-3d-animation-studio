"""ElevenLabs score/foley, cached with sanitized provenance; 16 s stereo mix."""
from pathlib import Path
import os,json,hashlib,subprocess,concurrent.futures,requests
import numpy as np
from scipy.io import wavfile
D=Path(__file__).resolve().parents[1];A=D/'audio';SR=48000
requests_to_make={
 'score':('music',dict(model_id='music_v2',music_length_ms=16000,force_instrumental=True,prompt='Sixteen second miniature stop-motion comedy in an alpine snow globe. Soft playful chamber music: pizzicato bass, very sparse celesta and bass clarinet. First four seconds self-satisfied sunny weather. A tiny musical gasp at six seconds. Brief comic swirling flurry seven to nine seconds. Pause expectantly ten to thirteen seconds. Dry little questioning woodwind note and tender plucked final chord at fifteen seconds. Intimate warm acoustic sound, no singing, no speech, no big drums.')),
 'shake':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='A small heavy glass snow globe is gripped gently by a child, tilted and shaken once, soft liquid sloshing and faint glass squeak. Close Foley, one short left-right shake, no smashing, no voice, isolated.',duration_seconds=2.5)),
 'umbrella':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='Small umbrella opens with one dry mechanical click followed by taut soft fabric unfurling. Close-up isolated foley. No rain or ambience.',duration_seconds=1.2)),
 'chair':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='One person settles in a tiny wood and canvas folding deck chair. Gentle wooden creak with soft cloth rustle, isolated intimate foley.',duration_seconds=1.3)),
 'brass':('sound-generation',dict(model_id='eleven_text_to_sound_v3',text='A tiny brass ornament is hung on a small metal hook, delicate tink followed by two light brass swaying chimes. Close miniature foley, no music.',duration_seconds=1.5))}
def fetch(name):
    out=A/(name+'.mp3')
    if out.exists():return
    key=os.environ.get('ELEVENLABS_API_KEY')
    if not key:
        key=next(l.split('=',1)[1].strip().strip('"').strip("'") for l in (D.parents[2]/'.env').read_text(encoding='utf-8-sig').splitlines() if l.lower().startswith('elevenlabs_api_key='))
    endpoint,body=requests_to_make[name]
    r=requests.post('https://api.elevenlabs.io/v1/'+endpoint,json=body,headers={'xi-api-key':key},timeout=240)
    if not r.ok:raise RuntimeError(f'{name}: HTTP {r.status_code}; {r.text[:160]}')
    out.write_bytes(r.content);(A/(name+'.json')).write_text(json.dumps({'provider':'ElevenLabs','endpoint':endpoint,'request':body,'sha256':hashlib.sha256(r.content).hexdigest(),'bytes':len(r.content)},indent=2))
    print(name,'received',len(r.content),flush=True)
def read(name):
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(A/(name+'.mp3')),'-f','f32le','-ac','2','-ar',str(SR),'-']),dtype=np.float32).reshape(-1,2)
    return a/max(1e-6,np.abs(a).max())
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(fetch,requests_to_make))
    out=np.zeros((16*SR,2));cues=[]
    def add(n,t,amp,duration=None):
        a=read(n);a=a[:int(duration*SR)] if duration else a
        count=min(len(a),len(out)-int(t*SR));a=a[:count].copy();fade=min(int(.04*SR),count//2)
        a[:fade]*=np.linspace(0,1,fade)[:,None];a[-fade:]*=np.linspace(1,0,fade)[:,None]
        out[int(t*SR):int(t*SR)+count]+=a*amp;cues.append({'stem':n,'start':t,'duration':count/SR,'amplitude':amp})
    add('score',0,.29,16);add('brass',.60,.33,1.0);add('umbrella',1.65,.24,.8);add('chair',2.65,.34,1.2);add('shake',6.35,.62,2.5);add('brass',8.60,.23,1.5);add('umbrella',14.12,.55,1.4)
    out[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None];out*=.89/max(.89,np.abs(out).max())
    wavfile.write(A/'mix-premaster.wav',SR,np.int16(np.clip(out,-1,1)*32767));(A/'cues.json').write_text(json.dumps(cues,indent=2))
    r=subprocess.run(['ffmpeg','-hide_banner','-y','-i',str(A/'mix-premaster.wav'),'-af','loudnorm=I=-20:TP=-1.5:LRA=9:print_format=json','-ar',str(SR),'-ac','2','-c:a','pcm_s16le',str(A/'mix.wav')],capture_output=True,text=True,check=True)
    report=json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}')+1]);(A/'loudness.json').write_text(json.dumps(report,indent=2));print('MIX_READY',flush=True)
