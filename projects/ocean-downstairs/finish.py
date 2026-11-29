"""Run remaining local frames, encode, decode, play back and package. Resumable."""
from pathlib import Path
import shutil,subprocess,sys,json
D=Path(__file__).resolve().parent
blender=shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
for p in (D/'proof-frames').glob('frame_*.png'):shutil.copy2(p,D/'frames'/p.name)
with (D/'film-render.log').open('w') as log:
 subprocess.run([blender,'--factory-startup','--background',str(D/'An Ocean Downstairs.blend'),'--threads','4','--python',str(D/'render.py'),'--','film'],stdout=log,stderr=subprocess.STDOUT,check=True)
print('ALL_384_FRAMES_RENDERED',flush=True)
import encode;encode.main()
import verify;verify.main()
import package;package.main()
print('FINISHED_FILM_AND_QA',flush=True)
