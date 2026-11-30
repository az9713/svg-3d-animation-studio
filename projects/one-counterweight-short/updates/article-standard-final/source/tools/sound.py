"""Generate the two original scores and timed effects. Existing stems are reused."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib, json, os, subprocess
import numpy as np
import requests
from dotenv import dotenv_values
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
LAMP, ICE = 'the-last-desk-lamp', 'one-counterweight-short'
SPECS = {
    LAMP: {
        'score': 'Twelve-second intimate nocturne for felt piano and bowed glass, three curious quiet notes then a tender answering major-sixth chord at nine seconds. Tactile, sparse, warm, no voices or percussion. End with a resolved last note.',
        'rustle': 'One delicate flutter of a small silkmoth opening two soft papery wings, close foley, isolated, no voices or music.',
        'hinge': 'A small vintage brass desk lamp arm gently uncoils and settles on a hinge, quiet brass spring with a felt stop, no music.',
    },
    ICE: {
        'score': 'Twelve-second original comic polar marching miniature. Bass clarinet, plucked double bass, tiny muted trumpet. Hesitant oom pah, three increasingly determined phrases, stop to leave space for a winning bell at ten seconds. No voices, no bells.',
        'step': 'One short comic rubbery penguin flipper-foot pat on a wooden plank, one dry isolated tok, immediate attack, no music.',
        'bell': 'One triumphant bright brass harbor bell ding struck once with a short musical decay, isolated.',
        'creak': 'Single small wooden playground seesaw slowly creaks as its load tips over, no voice no music.',
    },
}
def fetch(item):
    slug, label, prompt = item
    d = ROOT/slug/'audio'
    d.mkdir(exist_ok=True)
    out = d/(label+'.mp3')
    if out.exists(): return
    token = os.environ.get('ELEVENLABS_API_KEY')
    if not token:
        for parent in ROOT.parents:
            env = parent/'.env'
            if env.exists():
                token = {k.lower():v for k,v in dotenv_values(env).items()}.get('elevenlabs_api_key')
                if token: break
    assert token, 'ElevenLabs credential unavailable'
    music = label=='score'
    endpoint = 'music' if music else 'sound-generation'
    body = dict(model_id='music_v2',prompt=prompt,music_length_ms=12000,force_instrumental=True) if music else dict(model_id='eleven_text_to_sound_v3',text=prompt,duration_seconds={'step':0.6,'rustle':1.4,'bell':2.1,'creak':1.7,'hinge':2.0}[label],prompt_influence=.82)
    r = requests.post('https://api.elevenlabs.io/v1/'+endpoint,headers={'xi-api-key':token},json=body,timeout=170)
    r.raise_for_status()
    out.write_bytes(r.content)
    (d/(label+'.json')).write_text(json.dumps(dict(provider='ElevenLabs',endpoint=endpoint,request=body,sha256=hashlib.sha256(r.content).hexdigest()),indent=2))
    print(slug,label,'ready',flush=True)

def mix(slug):
    d=ROOT/slug/'audio'
    sr=48000
    cues=[('score',0,12,.33,0)]
    if slug==LAMP:
        # R3 exact authored frame-to-seconds mapping: t=(frame-1)/24.
        # Approach f22, transfer f83, unfolding f141, answering shade f180.
        cues += [('hinge',(22-1)/24,1.35,.40,-.3),('hinge',(83-1)/24,1.35,.42,0),('rustle',(141-1)/24,1.4,.58,.2),('hinge',(180-1)/24,.85,.14,.1)]
    else:
        for chick,(start,end) in enumerate([(30,72),(82,126),(136,183)]):
            for i in range(1,9):
                landing=start+(end-start)*((i-1)//2+(.44 if i%2 else .94))/4
                cues.append(('step',(landing-1)/24,.14,.31 if i%2 else .43,-.5+chick*.12))
        cues += [('creak',7.1,1.7,.48,-.1),('bell',json.loads((ROOT/ICE/'motion.json').read_text())['contact_seconds'],2,.85,.55)]
    out=np.zeros((12*sr,2))
    for key,t,length,gain,pan in cues:
        data=subprocess.check_output(['ffmpeg','-v','error','-i',str(d/(key+'.mp3')),'-f','f32le','-ar',str(sr),'-ac','2','-'])
        a=np.frombuffer(data,np.float32).reshape(-1,2).copy()
        if key!='score':
            idx=np.flatnonzero(np.max(abs(a),axis=1)>np.max(abs(a))*.09)
            if len(idx):a=a[max(0,idx[0]-100):]
        n=min(round(length*sr),len(a),len(out)-round(t*sr))
        a=a[:n]/max(.001,np.max(abs(a)))*gain
        k=min(n//3,round(sr*(.22 if key=='score' else .035)))
        a[-k:]*=np.linspace(1,0,k)[:,None]
        a[:min(120,k)]*=np.linspace(0,1,min(120,k))[:,None]
        out[round(t*sr):round(t*sr)+n]+=a*np.array([1-.45*max(pan,0),1+.45*min(pan,0)])
    out*=.94/max(.94,np.max(abs(out)))
    wavfile.write(d/'mix.wav',sr,(out*32767).astype('int16'))
    (d/'cues.json').write_text(json.dumps(cues,indent=2))

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(fetch,[(s,k,v) for s,items in SPECS.items() for k,v in items.items()]))
    for slug in SPECS: mix(slug)
