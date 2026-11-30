from pathlib import Path
import subprocess,sys,json,hashlib,datetime,ctypes,shutil
from ctypes import wintypes
R=Path(__file__).resolve().parent;W=R/'source-project';F=R.parent;B=Path('C:/Program Files/Blender Foundation/Blender 5.3/blender.exe');N=W/'Open Wide, Your Majesty.blend';L=R/'execution-logs';L.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r={'iteration':'FINAL R3; one creative source pass then stop','cost_usd':0,'native_seed_copied':False,'status':'running','approval':'UNAPPROVED pending parent fresh final review','steps':[],'blender_sha256':sha(B)}
def save():(R/'execution-receipt.json').write_text(json.dumps(r,indent=2))
def execute(name,cmd):
 row={'step':name,'command':cmd,'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'log':'execution-logs/'+name+'.log'};r['steps'].append(row);save();print('START_R3',name,flush=True)
 with (L/(name+'.log')).open('w') as out:
  p=subprocess.Popen(cmd,cwd=W,stdout=out,stderr=subprocess.STDOUT);kernel=ctypes.WinDLL('kernel32',use_last_error=True);kernel.SetProcessAffinityMask.argtypes=[wintypes.HANDLE,ctypes.c_size_t];row['affinity_mask3_two_logical_cpus']=bool(kernel.SetProcessAffinityMask(wintypes.HANDLE(int(p._handle)),3));row['exit_code']=p.wait()
 row['ended_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();row['log_sha256']=sha(L/(name+'.log'));save();print('END_R3',name,row['exit_code'],flush=True);return row['exit_code']
def py(name):return [sys.executable,str(W/name)]
def blend(script,native=True,args=()):return [str(B),'--factory-startup','-b']+([str(N)] if native else [])+['-t','2','--python-exit-code','1','--python',str(W/script)]+(['--',*args] if args else [])
for name in ['author.py','physical_tests.py','validate_svg.py']:execute(name,py(name))
if execute('build.py',blend('build.py',False)):
 r['status']='source_build_failed';save();raise SystemExit('Preserve source/build failure; no creative correction under final cap.')
for name in ['pack_scene.py','check_editable.py']:execute(name,blend(name))
execute('joint-767',blend('validation-tools/joint_orientation_audit.py',args=('knight','after')))
execute('joint-views',blend('validation-tools/joint_orientation_render.py',args=('knight','after')))
# A packed native is also reopened from a folder with no external audio/art.
P=R/'packed-reopen-control';P.mkdir(exist_ok=True);copy=P/N.name;shutil.copy2(N,copy);cmd=blend('portable_check.py');cmd[3]=str(copy);execute('packed-reopen',cmd)
if (W/'validation-tools/final_acceptance_checks.py').exists():execute('final-controls',blend('validation-tools/final_acceptance_checks.py'))
if (W/'validation-tools/final_diagnostics.py').exists():execute('family-story-second-angle',blend('validation-tools/final_diagnostics.py'))
r['native_sha256']=sha(N);r['status']='all_processes_collected';r['published_guard_unchanged']=all(sha(F/rel)==h for rel,h in json.loads((R/'preserved-state.json').read_text())['guard'].items());save();print('R3_COLLECTED',r['native_sha256'],flush=True)
