"""Sequential bounded diagnostics/control orchestration, no native edits."""
from pathlib import Path
import subprocess,json
D=Path(__file__).resolve().parents[1];OUT=D/'checks/r7-final';blender='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe';native=str(OUT/'One More Tap-r7-final.blend');runs=[]
for name in ('contact_fit_r7.py','inventory_r7.py','family_full_r7.py'):
 with (OUT/(name+'.log')).open('w') as log:r=subprocess.run([blender,'--factory-startup','-b',native,'-t','2','--python-exit-code','1','--python',str(D/'scripts'/name)],stdout=log,stderr=subprocess.STDOUT)
 runs.append({'script':name,'exit_code':r.returncode});print('R7_FINISH_STEP',name,r.returncode,flush=True)
with (OUT/'svg-edit-control.log').open('w') as log:r=subprocess.run(['python',str(D/'scripts/svg_edit_control_r7.py')],stdout=log,stderr=subprocess.STDOUT)
runs.append({'script':'svg_edit_control_r7.py','exit_code':r.returncode});print('R7_FINISH_STEP','svg_edit_control_r7.py',r.returncode,flush=True)
(OUT/'bounded-followthrough-runs.json').write_text(json.dumps({'runs':runs,'no_creative_iteration':True},indent=2))
