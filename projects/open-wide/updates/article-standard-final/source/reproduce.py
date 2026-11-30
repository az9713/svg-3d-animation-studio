from pathlib import Path
import argparse,shutil,subprocess,sys,json,hashlib,ctypes,os
from ctypes import wintypes
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--blender',default='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe');a=p.parse_args();D=Path(__file__).resolve().parent;W=a.output.resolve()
if W.exists():raise SystemExit('Use a new output folder; never overwrite the frozen candidate.')
W.mkdir(parents=True)
for folder in ['art','audio','qa','helpers','validation-tools']:(W/folder).mkdir()
for q in D.glob('*.py'):shutil.copy2(q,W/q.name)
for folder,exts in [('audio',{'.wav','.mp3','.json'}),('helpers',{'.py'}),('validation-tools',{'.py'})]:
 for q in (D/folder).iterdir():
  if q.is_file() and q.suffix in exts:shutil.copy2(q,W/folder/q.name)
N=W/'Open Wide, Your Majesty.blend';logs=W/'execution-logs';logs.mkdir();steps=[]
def run(name,cmd):
 with (logs/(name+'.log')).open('w') as out:
  proc=subprocess.Popen(cmd,cwd=W,stdout=out,stderr=subprocess.STDOUT)
  if os.name=='nt':
   k=ctypes.WinDLL('kernel32');k.SetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.c_size_t];k.SetProcessAffinityMask(wintypes.HANDLE(int(proc._handle)),3)
  code=proc.wait()
 steps.append({'step':name,'exit_code':code});(W/'reproduction-receipt.json').write_text(json.dumps({'native_seed_copied':False,'cost_usd':0,'steps':steps,'native_sha256':hashlib.sha256(N.read_bytes()).hexdigest() if N.exists() else None},indent=2));print(name,code,flush=True)
 return code
def blend(script,native=True,args=()):return [a.blender,'--factory-startup','-b']+([str(N)] if native else [])+['-t','2','--python-exit-code','1','--python',str(W/script)]+(['--',*args] if args else [])
for script in ['author.py','physical_tests.py','validate_svg.py']:run(script,[sys.executable,str(W/script)])
if run('build.py',blend('build.py',False)):raise SystemExit('Source build failed. Preserve failure; do not change the frozen edition.')
for script in ['pack_scene.py','check_editable.py']:run(script,blend(script))
control=W/'packed-reopen-control';control.mkdir();copy=control/N.name;shutil.copy2(N,copy);cmd=blend('portable_check.py');cmd[3]=str(copy);run('packed-reopen',cmd)
run('joint767',blend('validation-tools/joint_orientation_audit.py',args=('knight','after')))
run('joint-views',blend('validation-tools/joint_orientation_render.py',args=('knight','after')))
for script in ['final_acceptance_checks.py','temporal_wrap_witness.py','source_native_receipt.py','final_diagnostics.py']:run(script,blend('validation-tools/'+script))
print('Collected. Known temporal failures remain UNAPPROVED; do not replace release automatically.')
