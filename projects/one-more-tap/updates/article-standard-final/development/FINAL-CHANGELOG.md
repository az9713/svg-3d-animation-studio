**Final cycle CLOSED and STOPPED under the one-iteration cap.** Artistic target not met; physical scope FAIL. Earlier source-stage pending statements below are historical; the final parent section is authoritative.

# One More Tap â€” R7 final capped source candidate

**UNAPPROVED. One final source candidate was built and frozen. No additional geometry, pose, acting or creative iteration is authorized after its assessment.** Render, playback, independent review and records may complete against this frozen file. The original released film and the failed canonical/control are not replaced.

## Frozen delivery

- Native: `checks/r7-final/One More Tap-r7-final.blend`.
- Native SHA-256: `19eeb9d2b525814a6791d58e69aef409de6c48139a3bbfdcc57f9c976f2cd08e`.
- Actual full original source route: editable `svg/theatre.svg` â†’ `scripts/build.py --r7-final` â†’ `scripts/reconstruct_r5.py` â†’ frozen `scripts/contact_plan_r6.py` / original R6 leg bake â†’ `scripts/final_candidate_r7.py` â†’ saved native. `checks/r7-final/full-source-build.log` ends in BUILD_OK with 352 objects. This was rebuilt from factory startup, not migrated solely from an old native.
- Saved settings: Blender 5.3.0, BLENDER_EEVEE, 64 samples, ray tracing retained, 1280Ã—720 at 100%, 24 fps, frames 1â€“384 inclusive, 16 seconds, two CPU threads. Saved frame 1. Workbench evidence uses separate in-memory settings and never overwrites this native.
- Cached audio master: `audio/mix.wav`; SHA-256 `0efa7fe0ef0d30513021adcd8b8cf6054ef0b14dd213c8ef8c66ad519f6a09ac`. The original ten shoe and ten hammer cue frames remain in `audio/contacts.json` and the original mix placements in `audio/cues.json`.
- Preferred transfer proof: **frames 305â€“352 inclusive**, exactly 48 frames / 2 seconds. Extract cached audio at `(305âˆ’1)/24 = 12.666666667` seconds, for 2 seconds. Root coordinates full film rendering, this proof, playback and fresh independent judgement.
- Exact source, audio, native, retained earlier evidence and helpers are in `One More Tap-r7-FINAL-SOURCES-LOCAL-ONLY.zip`; SHA-256/CRC/byte inventory and verification are in `checks/r7-final/archive-inventory.json` and `archive-verification.json`. This archive is local only.

## Evidenced earlier stages

The names below describe surviving evidence. They do not invent a count of unseen attempts or imply that a previous verdict applies to R7.

1. The original editable SVG theatre, object-hierarchy characters, local Blender scene, silent comedy story, ten tap/ten hammer exchange and cached ElevenLabs audio are described in the retained README and initial contact, proof, scene, SVG and playback receipts. Older README completion claims are historical, not R7 approval.
2. R3 and R4 snapshots and failed receipts survive under `checks/snapshots/`, `checks/actors-r4-*`, `checks/post-hook-*`, `checks/exit-proof-r4` and the historical `checks/ACTOR_MANIFEST_R4.md`. `REVISION_R4.md` records stance/turn, rail, hem, hanger and closing-step work, its 48-frame proof and the explicit limits of its tests.
3. R5 rebuilt continuous native shoulders/elbows and pelvis/legs, armatures, folded collars, gloves and the hammer head/tenon/wedge, with an independently generated design-only sheet. `REVISION_R5.md`, `checks/r5-frozen-version-index.json` and its resolution addendum pin prior evidence. R5 experiments, solver stops, failed controls and exact sources remain under the existing `checks/r5-*` trees. These are retained failed attempts, not approved anatomy.
4. The immutable failed canonical/control is still `One More Tap.blend`, SHA-256 `f1abf6ef34a50c0de8e54e694eb99de2068207fb1127bc2a90f9fc2393984e9e`; an earlier exact copy and associated source/evidence are in `checks/r5-failed-controls/f1ab-before-physical-reblock/`. This copy also preserves the earlier R5 construction receipt before the R7 full source rebuild regenerated the working construction receipt.
5. R6 is the isolated JO contact-plan trial described in `checks/CONTACT-REBLOCK-R6-HANDOFF.md`. The first failed transfer, with top-rung/rail collisions and sparse-bake error, survives in `checks/r6-contact-first-failed/`. The corrected R6 native `checks/r6-contact-trial/One More Tap-r6-contact.blend` remains SHA-256 `d9ee9cc601131827a9a203a9513fef03347462a6b6f07274ab5eeff46d3201a2`. It passed only its limited 1016-sample leg/sole/footwear instrument and did not approve body skin, arms, grips, dynamics or art.
6. Before R7 edits, the live build/reconstruction/R6 scripts and SVG were copied to `checks/r7-final/source-before/`. Earlier native and evidence directories remain in place. R7 then made one coherent source pass, froze the native above and proceeded only with diagnostics, evidence, source edit control and packaging.

## R7 changes

The fixed 0.54 m JO thigh/shin links and reachable R6 foot path, world stance heading and one-sixteenth-frame transfer bake are unchanged. R7 reweights the adjacent limb/torso/seat volumes of the existing continuous character meshes, bends JO at the waist during the transfer, and keys the head, shirt, bib and upper-body armature consistently with that bend. It solves both JO arms using their actual fixed rest lengths, with no arm scaling; a failed reach is clamped and recorded rather than lengthened. The world hammer strike envelope is rebuilt for the altered R6 root path, so the same ten cached answers again reach the actual stage underside. Rail/deck/grasp target phases replace the old upper-body world assumptions.

The same original face, hair, cap, bob, feathers, clothes, two masters and two native armatures are retained. ADA's reaction, stool, rhythm, hatch, invitation, bow and pressure-squeak keys are preserved; their preservation does not make their old physics correct. Tread sockets, rail feet/anchor caps and shoe tap-plate fixing screws expose functional joining geometry. The stage, floor, ladder and opening remain scenery fixed in world space; only the previously authored hatch/pressure board animate. See `checks/r7-final/FUNCTIONAL-PARTS.md`.

## Actual tests, failures and limits

`physical-measurements.json` reruns the original limited R6 instrument on the actual reopened R7 native: **1016 samples, zero listed failures**; maximum actual leg segment error 0.0000003571 m, ankle-to-plan error 0.00033982 m, stance sole/support gap 0.0000002384 m. These establish only that stated bone/sole/footwear scope.

`wholebody-measurements.json` adds 767 integer/half-frame samples of actual saved pose-bone lengths/scales and modeled JO wrist attachments, the ten actual hammer-head strike surfaces, and 19-frame every-fourth-vertex body/prop queries. It reports **66 segment-length failures**, all in the inherited ADA hatch-reaching arm animation. The worst right forearm is 0.730913 m against a 0.340000 m rest length at frame 254; the right upper arm reaches 0.621300 m against 0.340000 m. This remains a substantial uncorrected anatomical failure.

The same instrument reports **28 body/prop containment rows**, mainly JO leg skin through ladder rungs, with a largest sampled penetration about 40.75 mm. Boolean hand bores were disabled in this broad instrument for performance, so its two glove rows are provisional. The separately enabled-aperture `actual-grip-surfaces.json` provides a narrower glove/prop query at 12 frames and returns four provisional signed-surface failure rows. Its intended body-placement negative control **did not reject**: changing the object matrix did not establish the intended evaluated-vertex placement under the armature. Therefore that narrow instrument is unqualified; its four rows are not certified collisions or contact approval. The failed control is preserved, not silently repaired into a pass. No threshold was relaxed and no failure was hidden.

All ten actual hammer head tops reach z=âˆ’0.18 m within about 0.000000037 m in this sampled check. However, the requested JO grip target at each strike exceeds the actual arm's reach by about 1.69 mm. Those **ten requested-target failures** are explicit in `frozen-candidate.json`; the arm was clamped instead of stretched. Actual wrist-to-hand attachment is measured separately. Surface coincidence of a hammer head does not certify a physically adequate grip or strike.

Actual rejecting controls displace the planted sole upward 30 mm, scale one shin by 10%, and move a hand by 50 mm; all three reject. The additional grip instrument's intended body-vertex placement control fails as stated above and cannot validate that query. These are tests of the instruments, not edits to the frozen native. There is no repeated density/contact/solver loop after this failed diagnostic.

Actual texture-free Workbench family, shoulder/pelvis, transfer front/true-side/rear, ladder join and story renders are bound to the frozen hash in `render-receipt.json` and supplemental receipts. A second matching full-body front/side/rear family set uses a wider scale so the feather/cap is uncropped. Full film, cached-sound transfer playback and fresh five-axis independent scores are root-owned follow-through records; no self-score is assigned here. The root will attach their exact receipts and verdict. R7 remains UNAPPROVED regardless of a narrower numerical pass.

Direct image inspection also exposes a narrative failure: `full-story-original-camera-154.png` shows JO's back at the underside reveal, because the R6 root heading Ï€ is retained while the original camera stays fixed. The intended face/hammer/ceiling reveal is therefore not established in this candidate. Transfer views show a pronounced almost-horizontal waist bend and visible pelvis/knee sculpt/deformation defects. These are observations of actual final geometry, not proposed repairs. No camera, head, acting or geometry repair follows this final assessment.

The fresh SVG PNG export is 1280Ã—720, 91,681 bytes; the editable SVG is 1,669 bytes. The bundled actual plugin validator passes the size/dimension check and the structural check retains 16 unique IDs and zero embedded rasters. `svg-edit-rebuild-check.json` records an isolated actual width edit to silver-ray-00 followed by the complete same source build and reopening of both scenes. **This control passes:** both scenes have 352 objects, the radius doubles exactly, inventory/local mesh coordinates and five sampled world poses show zero unrelated differences, and saved settings match. The original native hash remains unchanged. The edited SVG is retained in `checks/r7-final/control-inputs/theatre-width-control.svg`. The isolated edited output is an editability/rejecting control, never a second creative candidate.

Sampling does not prove continuous collision freedom, edge-only crossings, self-collision freedom, anatomically correct skinning, a dynamic center of mass/support polygon, musculoskeletal validity, cloth simulation, all grip contacts or artistic acceptance. Visible sculpt/deformation and posture defects are not excused by passing leg measurements. The final cap means the failed candidate is documented and stopped.

## References, rights, provenance and dependencies

Applied workflow: the installed SVG & 3D Design skill and its SVG-construction guide; local Blender for connected geometry, second-angle inspection, representative saved-source edit and reopening; the 3d-asset-quality functional-parts, thickness, bevel and texture-free geometry standard. The parent applies asset-judge-loop with a fresh independent reviewer under the user's bounded final-cycle override. No paid service, FAL, Higgsfield, new image/audio asset, API request or environment-file read was used for R7.

`references/r5/character-design-reference.png` is the already cached design-only generated sheet, SHA-256 `08ee2c12357ec1d63d7b436ea76c845236824729d5ea79f5d503615f8e839610`. `REFERENCE-RECEIPT.md` and `provenance.json` retain its exact prompt and native-frame inputs. The tool did not expose a model version. It is not film footage or a measured anatomy reference. Theatre SVG, actors, props and animation are original procedural project sources; no external character meshes or raster textures are required. No new blanket licensing grant is asserted by this delivery.

The pre-existing ElevenLabs music_v2 / eleven_text_to_sound_v3 score and effects remain cached with prompts, original hashes and provider records in `audio/*.json`; `audio/provenance.json` pins the mix. Provider/account rights are governed by the original account and provider terms; the local receipts do not establish a newly researched transfer license. Audio regeneration is unnecessary and must not be run for this reproduction.

Dependencies: installed Blender 5.3.0 with native bpy/mathutils, Python 3, the retained requirements file (Pillow/NumPy/SciPy/Requests/dotenv/OpenCV/Playwright as used by historical tooling), Chrome for original SVG raster export, and FFmpeg/ffprobe for parent encoding/playback checks. The final build and mesh diagnostics are local Blender/Python with cached files; no credentials are required. Historical scripts that optionally regenerate audio remain archived for provenance, not as required execution steps.

## Reproduction and stop

From this film folder in PowerShell:

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
python scripts/contact_plan_r6.py
& $blender --factory-startup -b -t 2 --python-exit-code 1 --python scripts/build.py -- --r7-final
& $blender --factory-startup -b 'checks/r7-final/One More Tap-r7-final.blend' -t 2 --python-exit-code 1 --python scripts/final_evidence_r7.py
& $blender --factory-startup -b 'checks/r7-final/One More Tap-r7-final.blend' -t 2 --python-exit-code 1 --python scripts/contact_fit_r7.py
& $blender --factory-startup -b 'checks/r7-final/One More Tap-r7-final.blend' -t 2 --python-exit-code 1 --python scripts/family_full_r7.py
& $blender --factory-startup -b 'checks/r7-final/One More Tap-r7-final.blend' -t 2 --python-exit-code 1 --python scripts/inventory_r7.py
python scripts/vector_export.py
python scripts/svg_edit_control_r7.py
python scripts/finalize_records_r7.py
python scripts/package_final_r7.py
```

The evidence scripts never save the native. A reproducible rebuild can differ in binary .blend hash due to Blender metadata; the retained original frozen file is the review authority. Use its exact hash for rendering. Do not run the historical default build without the R7 flag over the failed canonical. Stop after the root's final render/review/documentation, even when scores remain below target.

**Privacy:** the archive includes historical raw private local paths and original provider receipts. It is explicitly **LOCAL ONLY**. No original-public-scene sanitation or anonymous public access verification has been performed for this archive. Do not publish it.


## Final parent media, independent assessment and stop

Same native EEVEE64,384frames,720p/24fps and cached ten-hit mix. Initial15 per-still draft frames/logs were retained before uniform native animation rendering with4threads; no geometry, poses, camera or sample-count change. Exact305â€“352 proof uses the final source frames and cached sound at12.666666667s.

Final movie SHA-256 `1ce4b6d59ed95e7d70c6b59b8a769ad27b3c91c5162bbfb7d5569e3656b0b9ea`; native `19eeb9d2b525814a6791d58e69aef409de6c48139a3bbfdcc57f9c976f2cd08e`. `full-film-provenance.json` binds the exact frame set, cached soundtrack, pixel correspondence, full strict decode and completed Chrome playback. It reports 384 video frames, 0 drops and a nonzero audio analyser signal. This proves technical signal/playback, not perceptual listening or soundtrack aesthetics.

| Axis | Last completed film review | Final capped film |
|---|---:|---:|
| Identity | 3 | 4 |
| Form | 2 | 3 |
| Composition | 2 | 4 |
| Surface and light | 3 | 3 |
| Choreography | 3 | 4 |

The preceding scored version was `baseline`. These are independent assessments of different exact artifacts, not a controlled causal A/B study; no earlier score is inherited by the new source. The actual final review and its image/temporal evidence are `final-r7/independent-review/verdict.md` and `.json`. The portable copy preserves raw review bytes separately and changes only path/punctuation presentation.

58 current texture-free Workbench views include uncropped actor and original-camera context. Passing bounded R6 leg/sole and SVG-edit controls do not override arm scaling, skin/prop, grip reach or narrative failures.

**Retained physical/source/visual limits:** 66 inherited ADA arm-length failures include forearm0.730913m against0.340000m.28 sampled body/prop penetrations and10 clamped unreachable JO grip targets remain. The narrower grip instrument's negative control failed, so its four provisional rows are unqualified evidence. JO faces away in the underside reveal around154; story readability is a separate retained defect.

Any frame-based/playback/listening limits in the independent report remain explicit. Technical checks, counts and finite geometry tests do not substitute for artistic evidence or certify unmodeled anatomy, dynamics or unsampled time. Future-improvement suggestions in the review are discussion items only. **No further creative revision is authorized.**

Original verified source archive: `One More Tap-r7-FINAL-SOURCES-LOCAL-ONLY.zip`, SHA-256 `e19e9edaf3512e4a07951e156ad0945941d18b21256f31a04db24d93014e70d5`; CRC checked again at final closure. The exact current source, per-film histories, original released movie and test/control receipts remain preserved. Raw local records/packages may contain workstation paths; the source archive and indexed output files are not blanket public-distribution clearance. The Space receives the movie, stripped timeline image, technical receipt, portable review and current changelog. Existing reference/audio rights apply; no new provider request or generation occurred. Article quality reference: https://learn.chatgpt.com/guides/svg-3d-design.

Recreate media with the recorded native render settings/commands and the exact retained execution helpers, followed from the R2 root by:

```powershell
python checks/final_cycle_media.py one-more-tap/final-r7/media-config.json
```

Blender5.3, FFmpeg/ffprobe, NumPy, Pillow and Playwright/Chrome are the media dependencies. Original source-build dependencies and licenses remain in the source-stage records above.
