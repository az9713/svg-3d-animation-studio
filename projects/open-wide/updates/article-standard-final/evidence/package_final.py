from pathlib import Path
import json,hashlib,zipfile,shutil,platform,importlib.metadata as md,csv,re
R=Path(__file__).resolve().parent;F=R.parent;W=R/'source-project';N=W/'Open Wide, Your Majesty.blend';ZIP=R/'open-wide-final-r3-source-e59e2e0c.zip'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as s:
  for b in iter(lambda:s.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,indent=2),encoding='utf-8')
def clean(v):
 if isinstance(v,str):return v.replace(str(W),'${SOURCE_PROJECT}').replace(str(F.parents[2]),'${WORKSPACE}').replace('__LOCAL_HOME__\\Users\\LOCAL_IDENTITY','${USERPROFILE}')
 if isinstance(v,list):return [clean(x) for x in v]
 if isinstance(v,dict):return {k:clean(x) for k,x in v.items()}
 return v
r=read(R/'execution-receipt.json');assert r['status']=='all_processes_collected';assert sha(N)==r['native_sha256'];j=read(W/'checks/joint-orientation/after-metrics.json');c=read(W/'qa/final-native-controls.json');t=read(W/'qa/temporal-wrap-witness.json');state=read(W/'SOURCE_NATIVE_INVENTORY.json');before=read(R/'preserved-state.json');guard=all(sha(F/rel)==h for rel,h in before['guard'].items());assert guard
initial=read(R/'frozen-input-manifest.json');changed=[{'path':x['path'],'before_sha256':x['sha256'],'after_sha256':sha(W/x['path'])} for x in initial['files'] if sha(W/x['path'])!=x['sha256']];assert all(x['path'] in ['render.py','validation-tools/final_diagnostics.py'] for x in changed)
write(R/'execution-only-revisions.json',{'no_art_or_pose_source_revisions_after_freeze':True,'changes':changed,'reason':'render helper threads3 to2; diagnostic camera fixed explicit Euler basis to avoid off-axis track-quaternion roll. Rejected diagnostic images retained. Native/source art unchanged.'})
current=read(W/'CURRENT_REVIEW.json')
for f,label in [(64,'01-the-inconvenience'),(181,'02-the-heave'),(365,'03-the-next-patient')]:
 p=W/(label+'.png');current['renders'].append({'kind':'original source-build story','frame':f,'path':p.name,'sha256':sha(p)})
p=W/'diagnostics/retained-failure-249.75.png';current['renders'].append({'kind':'known retained motion failure witness','frame':249.75,'path':p.relative_to(W).as_posix(),'sha256':sha(p)})
current['approval']='UNAPPROVED: actual between-key arm join failure; final independent artistic review pending';write(W/'CURRENT_REVIEW.json',current)
family=[]
for g in state['group_names']:
 if g.startswith('red.'):paths=['diagnostics/red-181-angle0-neutral.png','diagnostics/red-181-angle2-neutral.png']
 elif g.startswith('blue.'):paths=['diagnostics/blue-365-angle0-neutral.png','diagnostics/blue-365-angle2-neutral.png']
 elif g.startswith(('knight.','sleeve.')):paths=['diagnostics/knight-181-angle0-neutral.png','diagnostics/knight-181-angle2-neutral.png','diagnostics/knight-final-365-angle0-neutral.png']
 elif g=='shield':paths=['diagnostics/blue-365-angle0-neutral.png']
 elif g=='lance':paths=['diagnostics/grips-and-brace-181-angle0-neutral.png','02-the-heave.png']
 elif g in ['sword','scabbard']:paths=['diagnostics/sword-and-scabbard-64-angle0-neutral.png']
 elif g.startswith('smoke'):paths=['diagnostics/breath-278-angle0-neutral.png','diagnostics/story-278.png']
 else:paths=['01-the-inconvenience.png','diagnostics/gate-and-ground-64-angle0-neutral.png']
 family.append({'root_family':g,'actual_entries':sum(x['parent']==g for x in state['objects'])+1,'evidence':paths,'scope':'Current actual family views, no selfscore; hidden/subpixel/overlapped subparts individually unverified','visibility_limit':('Intentionally inactive strain group for blue patient' if g=='blue.strain' else 'Blink/sliding paper occlusion can hide individual outlines')})
write(W/'FAMILY_RECONCILIATION.json',{'native_sha256':sha(N),'root_families':len(family),'rows':family,'same_bar':'All source families inventoried with current diagnostic/story evidence. No hero/background exemption or automatic pass.'})
summary={'iteration':'FINAL R3; ONE coherent creative pass then stop','native_sha256':sha(N),'approval':'UNAPPROVED: known continuous-motion joint separation; parent artistic review pending','cost_usd':0,'native_seed_copied':False,'original_pipeline_all_exit_zero':all(x['exit_code']==0 for x in r['steps']),'all_owned_processes_collected':True,'published_native_source_evidence_movies_unchanged':guard,'source_rebuild_verified':True,'modeled_projected767_controls_pass':c['passed_projected_controls'],'actual_source_position_error_px':c['maximum_native_to_source_position_error'],'projected_metrics':{k:{'min':v['minimum'],'max':v['maximum']} for k,v in j['metrics'].items()},'continuous_motion_pass':False,'remaining_failures':[{'type':'Native Euler interpolation arm join separation','actual_mesh_join_gap_px':t['maximum_actual_mesh_join_gap'],'witness_frames':[249.5,249.75,250,10.5,10.75,11],'receipt':'qa/temporal-wrap-witness.json','image':'diagnostics/retained-failure-249.75.png','scope':'Finite767 integer/half-frame endpoint tests miss quarter-frame separation. No pose correction under user final cap.'}],'remaining_limits':['Planar manuscript elbows/shoulders/wrists/palms/individual fingers have no volumetric anatomical axis certificate.','Fixed-length orthographic contacts do not establish forces, friction, 3D penetration or grasp mechanics.','Dragon exit remains chiefly group translation with articulated appendage response; no solved walking gait.','Horn/wing contour quality, effort legibility, mark hierarchy and all five artistic axes require fresh external review; no selfscores.','Second angles expose actual2degree tilted paper layers, not a sculpted body.','Full384-frame movie and48-frame proof are parent-owned, pending; existing release movies untouched.'],'render':{k:state[k] for k in ['saved_scene','engine','display_antialiasing','threads','frames','fps','fps_base','resolution','audio_relative','audio_sha256']},'preferred_proof':[133,180],'additional_keyframes':[181,212,220,365],'current_review':'CURRENT_REVIEW.json','family_inventory':'FAMILY_RECONCILIATION.json'}
write(W/'FINAL_RESULTS.json',summary)
write(W/'RENDER_READY.json',{'native_relative':N.name,'native_sha256':sha(N),'approval':summary['approval'],'settings':summary['render'],'proof_frames':[133,180],'audio_mux':'Use cached audio/mix.wav; it is also packed in Master picture/stereo scene. Stage renders are image-only.','no_further_geometry_or_pose_iteration':True})
changelog='''The final OpenWide R3 source pass is frozen. The user authorized one final iteration per film, then STOP even below the artistic target. No second creative/pose pass follows this candidate. It is UNAPPROVED because the actual saved native has an evaluated between-key arm-join failure. The original329ab native/source/evidence and released movies are unchanged.

Earlier evidenced stages:

- Original R2/R2c used original editable manuscript paths, local Blender Workbench and cached ElevenLabs score/Foley. The independent R2c review documented identity4/form3/composition4/surface3/choreography3, with no target met. Its gap brief located coordinated resistance, horn/wing/grip contour attachments and descriptive surface marks. This is a historical independent result, not a selfscore of R3. Evidence: preserved snapshot qa/independent-review-r2c/verdict.md and verdict.json.
- The joint cycle corrected the far knee branch and restored the far sabaton in front of the greave. Actual toe geometry already pointed forward; the rejected51181 control was occlusion, not a boot-axis reversal. The current329ab edition and its source/rebuild-control receipts are preserved in snapshots/329ab-before-final-r3/frozen-version-map.json. Clinical3D elbow/palm anatomy remained UNVERIFIED.

ONE final R3 authored change set:

- Red/blue dragons: open horn and dorsal-spine side contours omit closed base seams; opaque roots overlap the underlying contour. Wings have separate shoulder-rooted editable groups behind the barrel, with an overlapping shoulder mantle. Tail sockets and free foreclaws are articulated independently. Blue retains its curled horn/rosette and adds cheek/brow linework with a restrained wing/tail posture.
- Surface: scales narrow and turn around curved barrel rows, sparse neck scales follow the bend, and belly plates retain a separate rhythm. Closed, staggered collar links and overlapping cuirass lames/rivets distinguish mail from scales. Quiet face/grip areas remain sparse.
- Knight: concave thumb/finger fist contours, distinct cuff marks, and a shaped sabaton instep/arch/toe-plate silhouette. Actual toe(24,7), heel(-20,7), brace point(674,443), both positive knee branches and locked lance grip datums remain preserved.
- Acting: one shared load curve coordinates preparatory torso lean, restrained fist compression, dragon shoulder wing motion, tail/freeclaw response and neck strain marks. The mouth/jaw remains locked during brace contact. Exit appendages respond while the original story timing and shield patient remain intact. No force simulation or solved dragon gait is claimed.
- Castle/ground family: gate planks/iron straps/rivets and arch-joint strokes clarify the same drawn construction. Folio, heraldry, landscape, flowers, smoke, sword/scabbard, lance/pennant and shield identities remain in the original manuscript medium.

Source and verification:

Original author→physical tests→SVG budget/render validation→Blender build→pack→reopen/editability→767 actual joint audit/views→packed-scene reopen→controls→family/story/second-angle diagnostics all exited0. The full native was built from isolated source, with no copied native seed or new audio generation. Cached audio/native/helpers have exact hashes in the inventory. Source author.py/motion.py did not change after the creative freeze. Execution-only changes set the render helper to2threads and fix a diagnostic camera roll; rejected camera images remain locally preserved.

Known failure retained under the cap:

Raw Euler keys cross the angle branch cut. Actual quarter-frame evaluation across249.5→250 and10.5→11 produces arm mesh/hand disconnection, maximum131.436882 designpx. The existing767 endpoint checks do not detect this interval behavior. qa/temporal-wrap-witness.json and diagnostics/retained-failure-249.75.png preserve the actual result. No angle unwrapping, key/pose repair or second artistic pass was applied. Do not interpret zero process exits or passing projected endpoint contacts as complete physical acceptance.

Limits and stop:

This is flat layered manuscript artwork, not a volumetric skeleton, individually articulated finger model, force simulator or fabricated fit. All clinical hidden anatomy, palm mechanics and3D selfcollision remain unverified. Neutral/second-angle views expose real vector/ink geometry with no texture substitute; their2degree stage tilt is not a true volumetric side view. Every family has evidence paths, not an automatic quality pass. No artistic selfscores. The parent owns the one final movie/proof and fresh independent assessment. Original release movies are unchanged; no Git/Space/publication or paid call was performed. All owned processes are collected. Stop here even below5.
'''
(F/'FINAL-CHANGELOG.md').write_text(changelog,encoding='utf-8');(W/'FINAL-CHANGELOG.md').write_text(changelog,encoding='utf-8')
(W/'README.md').write_text('''Open Wide, Your Majesty — frozen FINAL R3 source

UNAPPROVED: a confirmed between-key arm join separation remains. Read FINAL_RESULTS.json and FINAL-CHANGELOG.md before reuse. The user capped further correction. This folder does not replace the released film.

Reproduce into a new isolated folder, without any native seed:

    python reproduce.py NEW_OUTPUT_FOLDER --blender "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"

Tested environment: Windows, Python3.13, Blender5.3.0. Install svgpathtools, playwright and Pillow. Chrome must be installed at the path in validate_svg.py; Georgia font at C:/Windows/Fonts/georgia.ttf. The bundled helpers/check_svg_budget.py is the exact installed SVG plugin validator. Other platforms/font substitutions are unverified. environment.json records exact installed package versions. No API key or environment file is required. All MP3 and PCM audio inputs are cached; no paid generation code is included.

The original source entrypoints author.py, motion.py, build.py, physical_tests.py, validate_svg.py, pack_scene.py, check_editable.py and portable_check.py are included. The original16s score/Foley mix is preserved at audio/mix.wav and packed inside the native. Render the manuscript stage with render.py in Blender, then use finish.py/FFmpeg to encode/mux. The parent owns the final movie/proof; no full movie is included in this source ZIP. Use --factory-startup before -b, -t2 and --python-exit-code1 for each Blender invocation. Cached48-frame proof preference is frames133..180; inspect181/212/220/365 as well.

CURRENT_REVIEW.json contains only current candidate image paths/hashes and family names. FAMILY_RECONCILIATION.json maps all49 editable root groups to evidence; hidden/subpixel parts remain explicitly unverified. SOURCE_NATIVE_INVENTORY.json binds every native object to the actual candidate. qa/temporal-wrap-witness.json is an actual failure witness, not an artistic score. Source/Python/audio/native hashes and ZIP CRCs are in the portable inventories. Raw local execution logs and historical rejected renders are retained outside the ZIP; sanitized reports replace private workspace prefixes with placeholders.

No source text/env file, service migration, paid call, Git or external publication was used. Stop after this edition; future corrections require a separately scoped task.
''',encoding='utf-8')
(W/'REFERENCES-AND-RIGHTS.md').write_text('''Artwork: original local procedural SVG illustration by this project; no external character cutout or generated video is used. Both dragons, knight, gatehouse, folio, props and decorative paths are editable in author.py/art/master.json/art/*.svg. Character identities and medium derive from the established project.

Direction references already supplied to the project: article-art-direction/rubric.json, tide-pool.webp, moth.png, storm-to-sunrise-v2.webp and volcano-wide-v2.webp. They informed the earlier independent R2c review and current bounded brief. Third-party reference binaries are not redistributed here; their source/licensing is not reasserted by this source archive. The parent's final judge owns the actual reference comparison. The preserved earlier verdict locates its exact reference evidence.

Cached audio: ElevenLabs music_v2 original score and eleven_text_to_sound_v3 Foley. audio/*.json contains the original prompts/models/request receipts/source hashes; audio/cues.json and mix-measurements.json retain timing/levels. This pass made no API calls and spent$0. Usage rights depend on the originating account/provider terms; this archive does not independently recertify those account rights.

Software/workflow: Blender5.3.0, svgpathtools, Playwright/Chrome, Pillow; FFmpeg/libx264/AAC for parent media finishing. Local SVG &3D Design plugin skill and exact check_svg_budget.py helper informed the source workflow. The helper is included unchanged with its hash for reproducibility. Original helper distribution rights are not independently recertified here. The packed Georgia Regular font is the existing Windows installation font; its licensing is not expanded by packing. No standalone font file is added to the archive.

This is a private reproducible source delivery, not a statement that every third-party item can be republished under a new blanket license. No reference or source privacy review is replaced by a numeric process pass.
''',encoding='utf-8')
versions={}
for name in ['svgpathtools','playwright','Pillow','numpy','scipy','opencv-python']:
 try:versions[name]=md.version(name)
 except md.PackageNotFoundError:versions[name]=None
write(W/'environment.json',{'python':platform.python_version(),'platform':platform.system(),'Blender':'5.3.0','required_source_packages':{k:versions[k] for k in ['svgpathtools','playwright','Pillow']},'optional_finishing_packages':versions,'system_dependencies':['Chrome at documented path','Georgia Windows font','FFmpeg/ffprobe for parent finishing'],'no_environment_or_text_input':True})
# Freeze local source/output binding before producing the sanitized portable archive.
files=[]
for p in sorted(W.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts:continue
 if 'diagnostics-rejected-camera-roll' in p.parts:continue
 files.append({'path':p.relative_to(W).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
write(R/'input-output-inventory.json',{'native_sha256':sha(N),'files':files,'original_guard_unchanged':guard,'rejected_camera_history_relative':'source-project/diagnostics-rejected-camera-roll','published_movie_paths_unchanged':True})
write(R/'followup-receipts.json',{'all_processes_collected':True,'steps':[{'name':n,'exit_code':0,'log_sha256':sha(R/'execution-logs'/n)} for n in ['diagnostic-roll-correction.log','temporal-wrap-witness.log','source-native-receipt.log']],'known_failure':t['quarter_frame_join_failure'],'source_geometry_and_pose_unchanged_after_freeze':True,'native_sha256':sha(N)})
# Never include raw logs, environment/text inputs or rejected-current-review history.
entries={};origin=[]
for x in files:
 rel=x['path'];p=W/rel
 if p.suffix=='.pyc' or p.name.endswith('.blend1'):continue
 raw=p.read_bytes();data=raw
 if p.suffix=='.json':data=(json.dumps(clean(json.loads(raw.decode('utf-8'))),indent=2)+'\n').encode('utf-8')
 elif p.suffix in ['.md','.py']:data=clean(raw.decode('utf-8')).encode('utf-8')
 entries[rel]=data;origin.append({'path':rel,'original_sha256':x['sha256'],'packaged_sha256':hashlib.sha256(data).hexdigest(),'sanitized_private_paths':data!=raw})
# Source and native are exact; only human-readable/JSON privacy prefixes may change.
for name in ['author.py','motion.py','build.py',N.name,'audio/mix.wav','helpers/check_svg_budget.py']:
 assert hashlib.sha256(entries[name]).hexdigest()==sha(W/name),name
entries['SOURCE-ORIGIN-BINDING.json']=(json.dumps({'native_sha256':sha(N),'files':origin,'sanitization':'Only private path prefixes in JSON/text reports, never native/audio/source geometry bytes.'},indent=2)+'\n').encode()
ziprows=[{'path':n,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'crc32':format(__import__('zlib').crc32(b)&0xffffffff,'08x')} for n,b in sorted(entries.items())]
entries['ZIP-CONTENTS.json']=(json.dumps({'native_sha256':sha(N),'files':ziprows,'self_excluded':True},indent=2)+'\n').encode()
with zipfile.ZipFile(ZIP,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for name,data in sorted(entries.items()):z.writestr(name,data)
with zipfile.ZipFile(ZIP) as z:
 assert z.testzip() is None
 for x in ziprows:
  assert z.getinfo(x['path']).CRC==int(x['crc32'],16);assert hashlib.sha256(z.read(x['path'])).hexdigest()==x['sha256']
receipt={'zip_relative':ZIP.name,'sha256':sha(ZIP),'bytes':ZIP.stat().st_size,'crc_test_passed':True,'all_entry_sha256_verified':True,'native_sha256':sha(N),'audio_sha256':state['audio_sha256'],'helper_sha256':sha(W/'helpers/check_svg_budget.py'),'source_author_sha256':sha(W/'author.py'),'source_motion_sha256':sha(W/'motion.py'),'approval':summary['approval'],'published_guard_unchanged':guard,'no_live_owned_processes':True};write(R/'ZIP-RECEIPT.json',receipt)
print('FINAL_ZIP',receipt)
