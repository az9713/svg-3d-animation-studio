"""Check exported native editions read-only as their export checkpoints arrive."""
import argparse, json, subprocess, time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('r2',type=Path);p.add_argument('stage',type=Path);p.add_argument('--blender',required=True);a=p.parse_args()
repo=Path(__file__).resolve().parents[1];r2=a.r2.resolve();stage=a.stage.resolve()
cap=json.loads((r2/'FINAL-ITERATION-CAP.json').read_bytes());deadline=time.monotonic()+7200
for item in cap['projects']:
    slug=item['slug'];out=stage/(slug+'-native-equivalence.json')
    while not (stage/(slug+'-export-row.json')).is_file():
        if time.monotonic()>deadline:raise TimeoutError(slug)
        time.sleep(5)
    original=r2/slug/item['native_relative_path'];public=repo/'projects'/slug/'updates/article-standard-final/source/FINAL-SCENE.blend'
    with (stage/(slug+'-native-equivalence.log')).open('w',encoding='utf-8') as log:
        subprocess.run([a.blender,'--factory-startup','--background','--threads','2','--python-exit-code','1','--python',str(repo/'tools/verify_public_blend.py'),'--',str(original),str(public),str(out)],check=True,stdout=log,stderr=subprocess.STDOUT)
    result=json.loads(out.read_bytes());assert result['passed']
    print(slug+': sampled native equivalence PASS',flush=True)
print('ALL_SEVEN_NATIVE_EQUIVALENCE_CHECKS_PASSED',flush=True)
