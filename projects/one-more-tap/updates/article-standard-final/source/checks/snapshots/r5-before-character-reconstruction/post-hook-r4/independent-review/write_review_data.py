import json,csv,pathlib,re,collections
b=pathlib.Path(r'__WORKSPACE__/film-atlas/article-standard-r2/one-more-tap/checks/post-hook-r4')
o=b/'independent-review'; m=json.loads((b/'review-manifest.json').read_text()); inv=json.loads((b/'root-inventory.json').read_text())
rows=[]
for e in inv['entries']:
 n=e['name']; typ=e['type']
 if typ in ['CAMERA','LIGHT','EMPTY']:
  cat='control';scope='unscored';evidence='Nonrendered camera/light/transform. Its existence earns no Form credit.';visibility='not a drawable Form asset'
 elif n.startswith('ADA '):
  cat='ADA';scope='scored within ADA assembly';evidence='ada-clay-face.png; ada-clay-three-quarter.png; relevant join/hand close-ups; current film context';visibility='assembly evidenced; individual instance and hidden surface visibility not independently certified'
 elif n.startswith('JO ') or n in ['Ash hammer handle','Silver hammer head']:
  cat='JO';scope='scored within JO assembly including attached tool';evidence='jo-clay-face.png; jo-clay-three-quarter.png; relevant join/hand/hanger/brace/rear close-ups; current proof';visibility='assembly evidenced; individual instance and hidden surface visibility not independently certified'
 elif n.lower().startswith('hatch ') or n.lower().startswith('stool '):
  cat='context_props';scope='unscored support context';evidence='film-154/254/280/299/318/326/338/356.png and JO brace close-ups show portions, not every component';visibility='partial context evidence; per-entry visibility unverified; no hidden pass'
 else:
  cat='stage';scope='unscored';evidence='Floor and rear wall portions visible in context; no complete stage evidence in bounded pack';visibility='unverified as an individual object; no hidden pass'
 rows.append({**e,'category':cat,'review_scope':scope,'evidence_status':visibility,'evidence':evidence})
counts=dict(collections.Counter(r['category'] for r in rows))
reconciliation={'native_sha256':inv['native_sha256'],'authoritative_entries':333,'actual_entries':len(rows),'unique_names':len({r['name'] for r in rows}),'category_counts':counts,'reconciled':len(rows)==333 and len({r['name'] for r in rows})==333,'scope':'Only ADA and JO assemblies receive Form scores. All context/stage/control entries remain unscored.','visibility_policy':'Assembly renders are evidence for the assembly, not proof that every named micro-object, hidden side or alternate expression is visible. No unseen object receives an automatic pass.','explicit_unseen_or_unverified':['ADA rear shoulder attachment, rear bodice fastening and hidden hem underside lack a dedicated rear/underside view.','Alternate expression parts, catchlight/pearl/groove duplicate instances cannot all be identified one-to-one from the supplied views.','JO hidden hip and lower-body contacts during early ladder ascent are cropped or occluded.','Stage/proscenium/lighting and all sixteen context-prop entries have no complete independent all-sided asset evidence and remain outside scoring.'],'entries':rows}
(o/'inventory-reconciliation.json').write_text(json.dumps(reconciliation,indent=2))
with (o/'inventory-reconciliation.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=['name','type','parent','category','review_scope','evidence_status','evidence']);w.writeheader();w.writerows({k:r.get(k) for k in w.fieldnames} for r in rows)
notes={
'ada-clay-face.png':'Woman/show performer identifiable. Dress fluting, pearls and head ornament are shaped; shoulders separate and knees taper to pointed contacts.',
'ada-clay-hand-detail.png':'Forearm, swollen cuff/palm and tube digits lack a coherent wrist/palm web and knuckle construction.',
'ada-clay-join-detail.png':'Clear dark shoulder gaps; arms do not show a socket, skin bridge or designed puppet hinge. Neckline and princess seams are raised cords.',
'ada-clay-three-quarter.png':'Primary silhouette coherent but shoulder disconnection and spindle limbs persist in depth. Rear fastening not shown.',
'jo-clay-face.png':'Worker with cap, bib, pocket and hammer reads without color. Limb articulation remains pinched ellipsoid-to-ellipsoid.',
'jo-clay-hand-detail.png':'Hammer shaft is visibly enclosed by a curled tube and palm; grasp mechanism readable, anatomical hand topology and head/handle fastening unresolved.',
'jo-clay-join-detail.png':'Bib, button and pocket edges readable; collar is a pair of round C tubes rather than folded fabric planes.',
'jo-clay-ladder-brace-front.png':'Palm reaches rail but forearm overlaps the grip zone, obscuring finger seating.',
'jo-clay-ladder-brace-side.png':'Curl and thumb imply a brace; rail-side clearance and individual digit wrap are not cleanly legible. This image does not prove pressure/friction.',
'jo-clay-three-quarter.png':'Side profile reveals shallow bib box and waistband over separately attached thighs; no connected seat/crotch or trouser articulation.',
'jo-clay-turn-rear-support.png':'Back straps, rear hair and a shoe/deck contact visible. Crossed lower legs and pinched knees weaken support explanation.',
'jo-tool-hanger-front.png':'Hammer head rests over ring; a long outboard bridge and waist fixing are visibly present. Mount is not missing.',
'jo-tool-hanger-side.png':'Ring under head, shaft through opening, bridge to waist readable; shaft is strongly pointed and bracket stands far from body.',
'jo-tool-hanger-color.png':'Color confirms functional reading but cannot increase clay score. Mounted hammer/leg clearance is shown at only this pose.',
'film-154.png':'JO under stage: overhead hammer held, other hand at ladder; bent arm nearly touches face. Feet and whole support chain cropped.',
'film-254.png':'ADA deep crouch: thigh segments appear in front of the skirt while the skirt retains bell shape; garment/leg accommodation unresolved.',
'film-280.png':'ADA standing and JO just emerging; support detail mostly hidden below frame/hatch.',
'film-299.png':'Pre-excerpt view: JO back and emerging torso consistent with excerpt start. ADA stationary feet visible.',
'film-318.png':'JO back, lifting body; ladder-side hand low, foot/pelvis contact partially hidden. Tool remains by right hand.',
'film-326.png':'JO profile pivot with high leading knee and shoe by deck edge; lower support leg clipped. Wrist and boot occupy tight space.',
'film-338.png':'JO faces audience with crossed shins and nearly stacked soles, making load-bearing foot ambiguous.',
'film-356.png':'After excerpt both characters bow with shoes on deck; this still cannot establish intervening dynamics.'}
assert len(notes)==22
(o/'image-inspection.json').write_text(json.dumps({'clay_first':True,'individual_images_inspected':notes,'references':['pelican.webp RIGHT','museum-gallery.webp'],'sequential_proof_frames_inspected':list(range(300,348)),'selected_decoded_full_frames_inspected':[318,324,330,338,342]},indent=2))
verdict={'review_type':'fresh independent bounded actor Form review','scale':{'0':'broken','1':'generic','2':'developing','3':'resolved below strong reference','4':'comparable','5':'demonstrably exceeds with located evidence'},'target_per_actor':5,'native_sha256':m['native_sha256'],'scores':{'ADA':{'Form':2,'target_met':False,'reason':'Identifiable performer and shaped garment, but detached shoulders, undeveloped hand anatomy and unbuilt joint transitions remain visible in clay.'},'JO':{'Form':2,'target_met':False,'reason':'Worker/tool use reads and hanger has visible support parts, but collar, trouser/hip joins, limb articulation and glove anatomy remain unresolved at close range.'}},'actor_form_minimum':2,'effort_spread':0,'accepted':False,'inventory_reconciled':True,'context_assets_accepted':None,'other_axis_scores':None,'full_film_score':None,'proof_inspection':{'all_48_frames_inspected':True,'native_range':[300,347],'duration_seconds':2,'resolution':[640,360],'continuous_visible_exit_and_turn':True,'whole_self_collision_certified':False,'dynamics_certified':False,'audio_aesthetics_assessed':False},'worst_three':[{'id':'F1','actor':'ADA','issue':'Detached shoulders do not explain attachment','evidence':['ada-clay-join-detail.png shoulder gaps x275-315/y155-285 and x680-725/y155-285','ada-clay-face.png shoulders','ada-clay-three-quarter.png shoulders'],'rebuild':'Choose continuous anatomical shoulder/deltoid-to-bodice structure or explicit inset puppet ball/pin sockets. Carry the same attachment through posed views.'},{'id':'F2','actor':'JO','issue':'Costume and lower-body articulation lack designed construction','evidence':['jo-clay-join-detail.png collar x390-685/y90-270','jo-clay-three-quarter.png waist/hips/thighs','jo-clay-turn-rear-support.png pelvis/knees','film-338.png shins/soles'],'rebuild':'Build folded collar planes with edge thickness and neckline seating; extend bib garment into a connected waist/seat/crotch and shaped trouser knees, or an explicit articulated puppet pelvis with concealed or designed joint sockets.'},{'id':'F3','actor':'ADA and JO','issue':'Hand/tool interfaces resolve as tubes pressed into ovals','evidence':['ada-clay-hand-detail.png cuff/palm/digits x195-680/y190-390','jo-clay-hand-detail.png grip x405-535/y375-515','jo-clay-ladder-brace-side.png palm/thumb/rail interface'],'rebuild':'Rebuild a palm with thumb web, offset digit roots and articulated bends; fit contact surfaces to hammer shaft and ladder rail, preserving visible wrap and opposing thumb clearance.'}],'limits':['No build source content or previous verdict inspected.','No new native edits, renders, spend or publication.','Matching hashes and post-native PNG mtimes are provenance checks, not artistic credit or reproducibility proof.','No full scene/full film or other axis evaluation.']}
(o/'verdict.json').write_text(json.dumps(verdict,indent=2))
print(json.dumps({'counts':counts,'total':len(rows),'scores':verdict['scores'],'accepted':False},indent=2))
