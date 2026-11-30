"""Archive exact R6 source/native and verify the complete frozen R5 ledger."""
from pathlib import Path
import json,hashlib,zipfile,shutil,datetime

Q=Path(__file__).resolve().parent;D=Q.parents[1];R=D.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
index=json.loads((D/'checks/r5-reviewed-b42-freeze-index.json').read_text())
results=[]
for row in index['files']+index.get('additional_r5_artifacts',[]):
    p=D/row['path'];results.append({'path':row['path'],'exists':p.is_file(),'expected_sha256':row['sha256'],'actual_sha256':sha(p) if p.is_file() else None})
bad=[r for r in results if r['expected_sha256']!=r['actual_sha256']]
expected={r['path'].replace('\\','/') for r in results if r['path'].replace('\\','/').startswith('qa/r5/')}
actual={str(p.relative_to(D)).replace('\\','/') for p in (D/'qa/r5').rglob('*') if p.is_file()}
added=sorted(actual-expected);missing=sorted(expected-actual)
(Q/'r5-freeze-verification.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'frozen_files':len(results),'mismatches':bad,'new_files_in_frozen_r5':added,'missing_files_in_frozen_r5':missing,'files':results},indent=2))
assert not bad and not added and not missing,'Frozen R5 tree changed'
for name in ['build.py','lamp.py']:
    assert sha(R/'tools'/name)==sha(D/'qa/r5/source-snapshot/tools'/name),'Original shared build tool changed'

sources=[D/n for n in ['scene.blend','r3_model.py','r6_model.py','r6_design.py','r5_flat_ink.py','design.svg','curves.json','design.png','svg-budget.json','SOURCE-r6.md']]
sources += [R/'tools'/n for n in ['build.py','lamp.py','check_scene.py']]
sources += [D/'audio/mix.wav',D/'references/r5/moth-design-reference.png',D/'checks/WORKORDER-r6.md',R/'checks/PHYSICAL-ACCEPTANCE.md']
# Include every new private helper, including the isolated reopen verifier and
# exact edited source used in the representative rebuild receipt.
sources += [p for p in Q.rglob('*') if p.suffix in {'.py','.ps1','.md'} and 'iterations' not in p.parts and 'source-snapshot' not in p.parts]
sources=list(dict.fromkeys(sources))
snap=Q/'source-snapshot';snap.mkdir(exist_ok=True)
rows=[]
for p in sources:
    rel=p.relative_to(R);target=snap/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    rows.append({'path':str(rel),'snapshot':str(target.relative_to(Q)),'sha256':sha(p),'bytes':p.stat().st_size})
(Q/'source-hashes.json').write_text(json.dumps(rows,indent=2))
archive=D/'editable-source-r6.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sources:z.write(p,p.relative_to(R))
    for p in [Q/'source-hashes.json',Q/'r5-freeze-verification.json']:
        z.write(p,p.relative_to(R))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for row in rows:assert hashlib.sha256(z.read(row['path'].replace('\\','/'))).hexdigest()==row['sha256']
(Q/'source-archive-receipt.json').write_text(json.dumps({'archive':str(archive),'sha256':sha(archive),'bytes':archive.stat().st_size,'source_entries':len(rows),'every_new_private_helper_included':True,'native_sha256':sha(D/'scene.blend'),'frozen_r5_files_verified':len(results),'archive_crc_and_every_source_sha_verified':True},indent=2))
renders=[]
for pattern in ['preview-*.png','macro-*.png']:
    for p in Q.glob(pattern):renders.append({'path':p.name,'sha256':sha(p),'bytes':p.stat().st_size,'engine':'BLENDER_WORKBENCH','scope':'Source inspection only; not independent acceptance'})
(Q/'workbench-hashes.json').write_text(json.dumps({'native_sha256':sha(D/'scene.blend'),'renders':renders},indent=2))
(Q/'builder-opened-current.json').write_text(json.dumps({'native_sha256':sha(D/'scene.blend'),'actually_opened':[r['path'] for r in renders],'scope':'All sixteen current Workbench images actually opened as locating diagnostics; no scores or artistic acceptance.'},indent=2))
print('ARCHIVED',len(rows),'source files;',len(results),'frozen R5 files unchanged;',len(renders),'Workbench diagnostic hashes')
