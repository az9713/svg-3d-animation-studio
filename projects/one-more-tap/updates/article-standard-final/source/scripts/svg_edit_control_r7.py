"""Isolated actual SVG width edit -> complete original source rebuild -> reopen.
This is a rejecting/editability control, never a second creative candidate.
"""
from pathlib import Path
import shutil,subprocess,json,hashlib
D=Path(__file__).resolve().parents[1];T=D/'checks/r7-svg-edit-control';T.mkdir(parents=True,exist_ok=True)
for rel in ['scripts/build.py','scripts/reconstruct_r5.py','scripts/contact_trial_r6.py','scripts/contact_plan_r6.py','scripts/final_candidate_r7.py','svg/theatre.svg','audio/contacts.json','audio/mix.wav','checks/r5-failed-controls/f1ab-before-physical-reblock/One More Tap.blend','references/r5/character-design-reference.png']:
 p=T/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(D/rel,p)
svg=T/'svg/theatre.svg';s=svg.read_text();original=hashlib.sha256(svg.read_bytes()).hexdigest();s=s.replace('stroke-width="3"','stroke-width="6"',1);svg.write_text(s)
blender='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
with (T/'full-source-edit-build.log').open('w') as log:result=subprocess.run([blender,'--factory-startup','-b','-t','2','--python-exit-code','1','--python',str(T/'scripts/build.py'),'--','--r7-final'],stdout=log,stderr=subprocess.STDOUT)
report={'control':'Only silver-ray-00 stroke width 3 -> 6 in isolated actual SVG; full build.py --r7-final','original_svg_sha256':original,'edited_svg_sha256':hashlib.sha256(svg.read_bytes()).hexdigest(),'build_exit_code':result.returncode,'candidate_unchanged_sha256':hashlib.sha256((D/'checks/r7-final/One More Tap-r7-final.blend').read_bytes()).hexdigest()}
(T/'edit-build-receipt.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if result.returncode:raise SystemExit(result.returncode)
subprocess.run([blender,'--factory-startup','-b','-t','2','--python-exit-code','1','--python',str(D/'scripts/compare_svg_edit_r7.py')],check=True)
