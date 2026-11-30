from pathlib import Path
import shutil,hashlib,json,datetime
F=Path(__file__).resolve().parent.parent;R=Path(__file__).resolve().parent;S=F/'snapshots/329ab-before-final-r3';W=R/'source-project'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(F/'Open Wide, Your Majesty.blend')=='329abd5f73078b93ec7209aa2efb7ff8a0ce3b6044374c20e626a6206d4a66cf'
assert not W.exists();S.mkdir(parents=True,exist_ok=True);W.mkdir()
protected=[p for p in F.iterdir() if p.is_file() and p.suffix.lower() in ['.py','.blend','.mp4','.png','.jpg','.md','.json']]+[p for folder in ['art','audio','qa','checks/joint-orientation/current-review'] for p in (F/folder).rglob('*') if p.is_file() and p.suffix.lower() in ['.svg','.json','.py','.wav','.mp3','.png','.jpg','.md','.csv']]
rows=[]
for p in protected:
 rel=p.relative_to(F);dest=S/rel
 if p.suffix!='.mp4':dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
 rows.append({'original_relative':rel.as_posix(),'sha256':sha(p),'bytes':p.stat().st_size,'snapshot_relative':(rel.as_posix() if p.suffix!='.mp4' else None),'unchanged_movie_origin':p.suffix=='.mp4'})
(S/'frozen-version-map.json').write_text(json.dumps({'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'edition':'329ab preserved before final R3','files':rows},indent=2))
for p in F.glob('*.py'):
 if p.name not in ['audio_build.py','package.py']:shutil.copy2(p,W/p.name)
for d in ['art','audio','qa','helpers','validation-tools']:(W/d).mkdir()
for p in (F/'audio').iterdir():
 if p.suffix in ['.mp3','.wav','.json']:shutil.copy2(p,W/'audio'/p.name)
H=Path.home()/'.codex/plugins/cache/openai-curated-remote/svg-3d-design/0.1.2/skills/svg-3d-design/scripts/check_svg_budget.py';shutil.copy2(H,W/'helpers/check_svg_budget.py')
for n in ['joint_orientation_audit.py','joint_orientation_render.py']:
 shutil.copy2(F/'checks/joint-orientation/rebuild-control/attempt-01'/n,W/'validation-tools'/n)
(R/'preserved-state.json').write_text(json.dumps({'previous_native_sha256':sha(F/'Open Wide, Your Majesty.blend'),'snapshot_map':'../snapshots/329ab-before-final-r3/frozen-version-map.json','guard':{x['original_relative']:x['sha256'] for x in rows},'helper_sha256':sha(H),'native_seed_copied':False,'cost_usd':0,'text_or_environment_inputs_read':False},indent=2))
print('PRESERVED',len(rows),'NO_NATIVE_SEED',W)
