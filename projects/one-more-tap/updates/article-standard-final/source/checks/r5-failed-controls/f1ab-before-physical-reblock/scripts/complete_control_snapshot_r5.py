from pathlib import Path
import hashlib,json,shutil
D=Path('.').resolve();out=D/'checks/r5-failed-controls/f1ab-before-physical-reblock';out.mkdir(parents=True,exist_ok=False)
for name in ['One More Tap.blend','scripts','svg','asset-sources']:
 p=D/name;t=out/name
 if p.is_dir():shutil.copytree(p,t)
 else:shutil.copy2(p,t)
shutil.copytree(D/'references/r5',out/'references/r5');(out/'audio').mkdir();shutil.copy2(D/'audio/mix.wav',out/'audio/mix.wav');shutil.copy2(D/'audio/contacts.json',out/'audio/contacts.json')
(out/'checks').mkdir()
for p in (D/'checks').glob('*.json'):
 if any(x in p.name for x in ['r5','joint','segment']):shutil.copy2(p,out/'checks'/p.name)
shutil.copy2(D.parent/'checks/PHYSICAL-ACCEPTANCE.md',out/'PHYSICAL-ACCEPTANCE.md')
files=[{'path':str(p.relative_to(D)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]
external=[{'path':str(p.relative_to(D)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in sorted((D/'checks/r5-experiments').rglob('*')) if p.is_file()]
report={'version':'f1ab-before-physical-reblock','native_sha256':hashlib.sha256((out/'One More Tap.blend').read_bytes()).hexdigest(),'status':'FAILED CONTROL - no physical, artistic or full-film approval','scope':'Complete current native/source/SVG/pinned-reference/local-scaffold/cached-mix/control-receipt snapshot. Experiment artifacts are bound by immutable external path/hash below. Existing older r4/r5 controls remain in their own version folders.','snapshot_root':str(out.relative_to(D)),'files':files,'experiment_artifacts_do_not_overwrite':external,'known_failures':{'joint_orientation_screens':4,'segment_invariance_samples':3049,'maximum_reach_excess_m':.6294577086219235,'new_skin_self_intersections':'unresolved; located-pair receipts retained','new_rail_contacts':'failed; stale transform correction needs new native audit'},'long_job_status':'No live solver/render/audit job at snapshot time. Last coupled SLSQP hit iteration limit; JSON numpy-bool serialization failed. Raw log preserved; serializer corrected and checkpoint saving added; no candidate adopted.'}
(D/'checks/r5-complete-control-index.json').write_text(json.dumps(report,indent=2));(out/'CONTROL-INDEX.json').write_text(json.dumps(report,indent=2));print(report['native_sha256'],len(files),len(external))
