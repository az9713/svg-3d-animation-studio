"""Reproduce frozen v9 in a NEW folder, without copying any native seed.
Usage: python reproduce_final.py NEW_FOLDER --blender PATH_TO_BLENDER
"""
import argparse,subprocess,shutil,json,hashlib,os,sys
from pathlib import Path
parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);parser.add_argument('--blender',default='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe');args=parser.parse_args();source=Path(__file__).resolve().parent;output=args.output.resolve()
if output.exists() or output==source or source in output.parents:raise SystemExit('Use a new folder outside this frozen edition.')
output.mkdir(parents=True)
for folder,suffix in [('scripts','.py'),('svg','.svg'),('audio','.wav'),('validation-tools','.py')]:
 (output/folder).mkdir()
 for p in (source/folder).glob('*'+suffix):shutil.copy2(p,output/folder/p.name)
for folder in ['qa','qa/hand-r4']:(output/folder).mkdir(parents=True,exist_ok=True)
native=output/'scene.blend';steps=[]
for name in ['build.py','finalize.py','polish.py','sleeve.py','scene_qa.py']:
 command=[args.blender,'--factory-startup','-b']+([] if name=='build.py' else [str(native)])+['-t','2','--python-exit-code','1','--python',str(output/'scripts'/name)];row={'name':name,'command':command};steps.append(row)
 with (output/(name+'.log')).open('w') as log:
  proc=subprocess.Popen(command,cwd=output,stdout=log,stderr=subprocess.STDOUT)
  if os.name=='nt':
   import ctypes
   from ctypes import wintypes
   kernel=ctypes.WinDLL('kernel32',use_last_error=True);kernel.SetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.c_size_t];kernel.SetProcessAffinityMask(wintypes.HANDLE(int(proc._handle)),3)
  row['exit_code']=proc.wait()
 (output/'reproduction-receipt.json').write_text(json.dumps({'native_seed_copied':False,'steps':steps,'native_sha256':hashlib.sha256(native.read_bytes()).hexdigest() if native.exists() else None},indent=2))
 if row['exit_code'] and name in ['build.py','finalize.py','polish.py']:raise SystemExit('Source build failed; preserve the log and do not change this frozen edition.')
print('Native:',native)
print('SHA256:',hashlib.sha256(native.read_bytes()).hexdigest())
print('Run the frozen validation-tools with --full; an existing QA PASS is not a complete body/skin approval.')
