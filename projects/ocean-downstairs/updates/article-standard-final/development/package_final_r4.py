"""Package the capped native, exact consumed sources, inputs, reports and limits.
Never changes the native, model sources, gate results or published original.
"""
from pathlib import Path
import hashlib,json,shutil,zipfile
D=Path(__file__).resolve().parent
NATIVE_SHA='ec79a61dd8b8ad0fa9b21d28f40ffba944c1ab5d22114ea9579a5d3dd101d542'
def sha(path):
 h=hashlib.sha256()
 with path.open('rb')as stream:
  for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
assert sha(D/'An Ocean Downstairs.blend')==NATIVE_SHA
model=json.loads((D/'checks/source-frozen-r4.json').read_text())
qa=json.loads((D/'checks/qa-frozen-r4.json').read_text())
for name,digest in {**model,**qa}.items():assert sha(D/name)==digest,('source changed',name)
reports=['physical.json','planted-gait-qa.json','all-human-support-r4.json','anatomy-r4.json','bone-lengths-r4.json','joint-contacts-r4.json','shoulder-union-r4.json','shoulder-union-direct-witness-ec79.json','arm-self-r4.json','own-props-r4.json','actor-contact-r4.json','grasp-solids-r4.json','seated-contacts-r4.json','quarter-motion-r4.json','native-motion-r4.json','final-native-inventory-ec79.json']
results={}
for name in reports:
 path=D/'checks'/name;r=json.loads(path.read_text());digest=r.get('native_sha256',r.get('scene_sha256',r.get('sha256')));assert digest==NATIVE_SHA,('stale full report',name,digest)
 passed=r.get('passed')
 if name=='anatomy-r4.json':passed=r['knees_passed']and r['elbow_signed_hinge_passed']and r['fixed_elbow_geometry_passed']
 if name=='bone-lengths-r4.json':passed=r['leg_gate_passed']and r['arm_length_preservation_passed']
 if name=='physical.json':passed=r['all_384_direct_center_paths_blocked']and r['all_217_post_reveal_paths_inside_and_clear']
 if name=='shoulder-union-direct-witness-ec79.json':passed=r['direct_world_geometry_passed']
 results[name]={'native_sha256':digest,'report_sha256':sha(path),'sample_times':r.get('sample_times',r.get('evaluated_times',r.get('frames_checked'))),'raw_report_predicate':passed,'scope':r.get('scope')}
status={'native_sha256':NATIVE_SHA,'user_iteration_cap':'Final ec79 model frozen; no more modeling even below5. Parent renders once and performs one fresh final review.','results':results,'known_physical_failure':{'actors':['Guide','Child 1'],'actual_contact_events':32,'intervals':[[355.125,357.125],[380.5,381.875]],'worst_frame':381.25,'worst_triangle_pairs':376,'model_fix_after_cap':False},'retained_raw_cache_guard_failure':'shoulder-union-r4.json:218 cached relative-matrix guard failures, threshold unchanged. Exact failed rows directly remeasured on WORLD geometry; all218 actual cap disks enclosed with minimum7.807529mm margin.','not_anatomical_acceptance':'Level swing shoes and ankle proxy75.80846deg remain an explicit plausibility limit. Correct bend signs/lengths/support do not certify all clinical joints.','not_artistic_acceptance':'No self-score or all5 claim. Parent movie/audio/five-axis review pending.','single_full_render_proofs':{'stair':[205,252],'turnback':[144,191],'floor_launch':[286,333],'ending':[337,384]},'actual_audio_review':'Encoded correlation and audible review are performed by parent after its single full render; helper provided.','full_render_launched_by_worker':False,'parent_final_media_settings':{'engine':'CYCLES','samples':20,'device':'OPTIX','resolution':[1280,720],'fps':24,'frames':384,'device_only_override':True,'legacy_probe_and_cpu_wrapper_samples':12,'authoritative_plan':'final-r4/media-config.json'},'diagnostic_outputs':{name:{'manifest':'checks/'+name+'/manifest.json','manifest_sha256':sha(D/'checks'/name/'manifest.json'),'native_sha256':json.loads((D/'checks'/name/'manifest.json').read_text()).get('native_sha256',json.loads((D/'checks'/name/'manifest.json').read_text()).get('scene_sha256')),'render_count':len(json.loads((D/'checks'/name/'manifest.json').read_text())['renders'])}for name in ['anatomy-views-ec79','seated-chain-ec79','grasp-views-ec79','evidence-ec79']if(D/'checks'/name/'manifest.json').exists()}}
(D/'checks/FINAL-CHECKS-ec79.json').write_text(json.dumps(status,indent=2))
inv=json.loads((D/'checks/final-native-inventory-ec79.json').read_text())
descriptions={
 'Guide':('Capped museum guide with blue pennant','Actual hollow closed mitten surrounds the vertical staff; fixed arm links and native two-link leg support; free arm joins flight.','A museum guide pauses, turns back and joins the lower-floor viewing group.'),
 'Child 1':('Blue-coated child','Fixed-length modeled knee/elbow chains and independent actual shoe supports; returns from middle steps.','A blue-coated child comes down to join the girl and imitates the ray.'),
 'Child 2':('Ochre-coated child','Fixed-length modeled knee/elbow chains and independent actual shoe supports; returns from lower/middle steps.','An ochre-coated child joins the same mirror view and spreads flying arms.'),
 'Child 3':('Sage-coated child','Same persistent identity with a north-side final approach/endmark; actual clearance predicates are reported separately.','A sage-coated child joins the group without crowding the wheelchair.'),
 'Girl red coat':('Curly-haired girl in a red coat, bundled with her wheelchair','Actual seated hip/femur/knee/calf chain, thigh/seat and shoe/footplate support; wheel/axle/caster parts remain grounded.','The girl discovers/directs the mirror so everyone can share the ray view from downstairs.'),
 'Cleaner':('White-coated museum cleaner','Fixed arm links, actual closed knob cup/stem opening, wiping palm contact and actual floor-supported soles.','A cleaner adjusts and secures the real bronze-framed mirror.')}
families=[]
for name,(identity,function,answer)in descriptions.items():
 families.append({'family':name,'score':None,'review_status':'unscored pending independent final review','identity_description':identity,'functional_parts_description':function,'stranger_answer_target_not_observed_test':answer,'native_objects':inv['family_objects'][name]})
assets={'physical_status':'FAIL:32 actual Guide/Child1 contacts retained; no repair after cap','native_sha256':NATIVE_SHA,'declared_family_count':6,'families':families,'other_assets_explicitly_unscored':inv['unscored_other_objects'],'object_count':inv['object_count'],'geometry_object_count':inv['geometry_object_count'],'source_model_files':model,'source_qa_files':qa,'native_inventory_report':'checks/final-native-inventory-ec79.json','actual_support_parts':inv['foot_meshes_by_actor'],'actual_support_semantics':inv['support_semantics'],'known_limits':'FINAL-LIMITS.md','full_final_movie_parent_owned':True}
(D/'FINAL-ASSET-MANIFEST.json').write_text(json.dumps(assets,indent=2))
package=D/'checks/final-ec79-source';package.mkdir(exist_ok=True)
files=set(model)|set(qa)|{'audio.py','requirements-external-r4.txt','rebuild-r4.ps1','FINAL-CHANGELOG.md','FINAL-COMMANDS.md','FINAL-LIMITS.md','FINAL-ASSET-MANIFEST.json','reference.png','An Ocean Downstairs.blend','shoulder_union_direct_witness_r4.py','native_asset_inventory_r4.py','verify_encoded_audio_r4.py','package_final_r4.py'}
for p in (D/'svg').iterdir():
 if p.is_file():files.add(p.relative_to(D).as_posix())
for p in (D/'audio').iterdir():
 if p.is_file()and p.suffix in {'.mp3','.json','.wav'}:files.add(p.relative_to(D).as_posix())
for name in reports+['FINAL-CHECKS-ec79.json','source-frozen-r4.json','qa-frozen-r4.json','native-source-receipt-r4.json','planted-gait-plan.json','gait-phases-r4.json','native-support-install-r4.json','cleaner-float-control-r4.json','containment-instrument-control-497b.json','shoulder-union-control-95e3.json','preserved-original-media-ec79.json','blender-runtime-ec79.log']:
 if(D/'checks'/name).exists():files.add('checks/'+name)
for name in ['anatomy-views-ec79','seated-chain-ec79','grasp-views-ec79','evidence-ec79']:
 for basename in ['manifest.json','anatomical-overlay-receipt.json']:
  if(D/'checks'/name/basename).exists():files.add('checks/'+name+'/'+basename)
if(D/'final-r4/media-config.json').exists():files.add('final-r4/media-config.json')
for p in (D/'checks').glob('*-ec79-full.log'):files.add(p.relative_to(D).as_posix())
for p in (D/'checks').glob('*py-r4.log'):files.add(p.relative_to(D).as_posix())
for name in sorted(files):
 source=D/name;target=package/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
controls=[]
for p in sorted((D/'checks').glob('control-*')):
 if p.is_dir():
  natives=[{'path':x.relative_to(D).as_posix(),'sha256':sha(x),'bytes':x.stat().st_size}for x in p.glob('*.blend')]
  controls.append({'retained_folder':p.relative_to(D).as_posix(),'natives':natives,'included_in_current_repro_package':False})
(package/'RETAINED-CONTROLS.json').write_text(json.dumps({'scope':'Failure states remain in the original local workspace; this portable package reproduces the final candidate, not every historical native. Selected negative-control receipts are included.','controls':controls},indent=2))
(package/'README-FINAL.md').write_text('Final capped Ocean candidate. Read FINAL-CHANGELOG.md, FINAL-COMMANDS.md, FINAL-LIMITS.md and checks/FINAL-CHECKS-ec79.json. Six families are explicitly unscored. The supplied native is exact ec79. Rebuild only in an isolated copy; do not overwrite published original. Cached audio reconstruction is offline; never invoke legacy audio.py main/fetch. Parent owns single full-film render, exact frame excerpts and final audiovisual/artistic review. Some raw gate predicates remain FAIL and are retained; no self-scoring or overall anatomical acceptance is claimed.\n')
file_inventory=[]
for p in sorted(package.rglob('*')):
 if p.is_file()and p.name!='FILE-INVENTORY.json':file_inventory.append({'path':p.relative_to(package).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
(package/'FILE-INVENTORY.json').write_text(json.dumps({'native_sha256':NATIVE_SHA,'files':file_inventory,'exclusions':['.env and credentials','historical native binaries (retained locally)','full-film render frames/movie (parent-owned)','diagnostic raw/overlay PNGs (retained in named checks folders)']},indent=2))
archive=D/'Ocean-final-ec79-repro-source.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
 for p in sorted(package.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(package))
(D/'checks/final-package-receipt-ec79.json').write_text(json.dumps({'native_sha256':NATIVE_SHA,'package':str(package),'archive':str(archive),'archive_sha256':sha(archive),'archive_bytes':archive.stat().st_size,'file_count':len(file_inventory)+1,'input_source_hashes_verified':True,'raw_gate_results_preserved':True,'model_changed':False,'native_saved':False,'full_render_launched':False},indent=2))
print('FINAL_PACKAGE_DONE',archive,archive.stat().st_size,flush=True)
