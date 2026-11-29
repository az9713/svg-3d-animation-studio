"""Verify portable source recovery and cached audio rebuild with networking disabled."""
from pathlib import Path
import subprocess,shutil,hashlib,json
D=Path(__file__).resolve().parent
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
art_before=digest(D/'reference.png');mix_before=digest(D/'audio/mix.wav')
blender=shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
subprocess.run([blender,'--factory-startup','--background',str(D/'An Ocean Downstairs.blend'),'--python-exit-code','1','--python',str(D/'extract_reference.py')],check=True)
art_after=digest(D/'reference.png');assert art_before is None or art_before==art_after
import audio
assert all((D/'audio'/f'{name}.mp3').exists() and (D/'audio'/f'{name}.json').exists() for name in audio.jobs)
def no_network(*a,**k):raise RuntimeError('Network request forbidden during portable rebuild check')
audio.requests.post=no_network;audio.main();mix_after=digest(D/'audio/mix.wav');assert mix_before is None or mix_before==mix_after
result={'packed_reference_recovered':True,'reference_sha256':art_after,'reference_bytes_unchanged':art_before==art_after if art_before else None,'cached_audio_rebuilt_with_network_disabled':True,'audio_mix_sha256':mix_after,'audio_bytes_unchanged':mix_before==mix_after if mix_before else None}
(D/'checks/rebuild.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
