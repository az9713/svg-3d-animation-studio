# Counterweight R3 â€” final candidate, unapproved

This is the single final source iteration authorized by the operator's stop contract. The goal remains 5 in Identity, Form, Composition, Surface and light, and Choreography. This document does not award scores. After the parent's final render and fresh review, stop even below target; the gaps below are future work, not another authorized cycle.

## Retained history and baseline

The released original film and delivery records were not replaced. Existing r2, r2b and r2c evidence remains in place. The exact r2c native (`9aebf85732e6f683e97cd06938ab4a49af52a5b2460ba64c2f0e30a7cfcf5934`), its source, 21 clay views, four color story frames, 48 native proof frames, proof/audio/playback provenance and independent review were explicitly copied before editing. `snapshots/r2c-before-final-r3/preservation-ledger.json` lists all 164 retained files and hashes. No additional historical round count is inferred.

The prior independent scoped Form scores were Pip/Dot/Kit/Captain 3, seesaw 4, bell 3 and polar stage 2. These were Form-only findings, not a five-axis film score.

## Problems â†’ final changes

| Family | Prior problem | Actual source change |
|---|---|---|
| Polar stage | Repeated triangular ridges, rectangular shelf, weak layer junctions | Six authored asymmetric cliff/saddle/tongue/ledge profiles, continuous thick snow caps, broad thickened face folds, irregular shelf/snow perimeter and seven thick drift plates. No cabin was added. |
| Pip | Oval flippers, line quills, needle tail, wedge bill root and oval feet | Independent shoulder-to-paddle sweep with three edge lobes, broad rump saddle and three-lobed tail fan, bill-root bridge and flat-bottom webbed sole/heel meshes. Original width/head proportions and orange scarf retained. |
| Dot | Same unresolved attachment vocabulary | Same construction treatment on Dot's own master; original narrow body, head proportion and teal scarf retained. |
| Kit | Same unresolved attachment vocabulary | Same construction treatment on Kit's own master; original compact proportions and yellow scarf retained. |
| Captain | Same defects at larger scale; bell contact exposes crown | Same construction treatment on Captain's own master; original 1.49 scale and red scarf retained. Crown/head mesh and ring event retained. |
| Bell | Unexposed crown/hanger and interior suspension | Closed outer/inner wall profile with flared lip/roof annulus; crown eye, two-cheek clevis and transverse pin; internal bearing ears/pivot; retained independent animated stem and clapper. Mast socket and four anchor pins added. |
| Seesaw, retained control | Saddle/strut junctions below target 5 | No geometry revision in this bounded six-family batch. Its known future saddle/strut refinement remains unresolved. |

`source-r3/final_geometry.py` is a private construction hook at the end of the original `tools/ice.py`, before the original `tools/build.py` save. Original SVG consumption, four rigs, planting, single-shot camera, lighting, torque/inertia/damping, masses `[1,1,1,3.02]`, marks, 288 frames/24 fps/12 seconds and frame-204 contact all execute from the original source. This is a complete source rebuild, not a seed-native migration. Constructive overlaps are the named shoulder/body, tail/rump, bill/head, face/head, cap/cliff, mast/socket and mechanism joints; this does not exempt nonadjacent collisions.

## Frozen candidate and binding

- Native `scene.blend`: `f3558616ca236c0cefb2e51a41f875a31672a60559db7306ca46bb119e92a125`.
- Private geometry source: `6d8266a9c75d8e284e225dc141efc881cfa0555ffea3564523cd0cee99418b41`.
- Editable SVG: `7337e2797cdb2d875110f908b3c584886098e7a88ff867dfe4428747bac8c423`.
- Cached packed stereo mix: `3805f4a9fd075d534f6d30a34f837e5569832e71947bae69f6f2666a7c663f9a`.

`checks/final-r3/native-binding.json` reads these bindings from the reopened native. Its apron mesh has 651 vertices. The original candidate is frozen; subsequent diagnostic camera corrections only changed evidence framing. The source archive, CRC receipt and complete source/helper ledger are in `final-r3/`. A separately sanitized public-native copy may have a different byte hash; its packaging receipt explains that transformation. It does not replace the frozen working native or its render binding.

## Verification, including failures

- Original `check_scene.py`: all 575 integer/half-frame historical support, angle and selected crown checks complete. Its marker checks are retained as historical controls, not promoted to surface proof.
- `source-r3/physical_checks.py`: actual evaluated webbed sole vertices raycast to the actual deck across all 575 samples. Maximum nearest planted-sole gap `2.3508154356477462e-7`; minimum sole gap `-2.3841504059873841e-7`. Travel stays at 9.6500003 degrees; camera and authored scenery stay fixed.
- Actual frame-204 head/clapper mesh gap is `0.0001770762464730069`. Minimum sampled head/shell surface gap is `0.1592082977294922`, with no head/shell triangle crossings. These lengths are in original model units, not physical fabrication measurements.
- Rejection controls: a sole raised 0.03 fails support; a sole lowered 0.03 fails penetration; shell lowered 0.40 intersects the head and is rejected. All three controls reject. `current-stop-control.json` and `previous-known-bad-stop-control.json` find the same 12 deck/cushion boundary crossings at the relevant end stop in native frames 1/204/288. This is an edge-crossing case with no cushion vertices inside the deck, showing why vertex-containment alone would miss it.
- **Overall physical result: FAIL.** The retained seesaw deck intersects a fixed cushion through many stop-bound half frames. The original source-marker check did not detect this. No threshold was loosened and no geometry was changed after assessment.
- `source_edit_control.py`: changed the actual SVG apron in an isolated exact-source copy, ran the original full rebuild, reopened the result, and measured a changed native apron mesh digest. The frozen original native hash stayed unchanged. See `checks/final-r3/source-edit-control.json` and the retained control native/source.
- 24 actual texture-free Workbench renders cover front/oblique/rear-support/underside for all six changed families; four further current-native views expose the retained seesaw. Four additional 1280Ã—720 original-camera clay story frames cover 39/162/204/235. Manifest: `checks/final-r3/diagnostic-manifest.json`. These are diagnostic renders, not independent acceptance or a five-axis verdict.
- Full 181â€“228 proof, long final movie, listening/playback verification, parent-generated inventory and fresh independent five-axis review are **pending parent work**. Do not reuse old footage as final evidence. Final movies must be written under `final-r3/`, preserving old movies.

## Visual and technical gaps retained for future work

The first diagnostic assessment shows dark wedges at snow-cap/fold junctions in the story view, angular shoulder transitions, blunt foot/heel volumes and a still strongly disk-like face vocabulary. The new tail fan is visible in rear views but remains overlap construction rather than a continuous sculpted rump. Correcting only the diagnostic framing exposed the bell's hollow shell, stem/ball and internal pivot/eye; the mechanism's full swing clearances remain untested. These are observed limitations, not scores.

The seesaw still needs a compact deck-to-axle saddle, deliberate strut endings and corrected cushion/deck geometry at both limits. This final batch does not silently pass it. General whole-body/prop collision testing, continuous-time contact, all flipper/body clearances, clapper-to-inner-wall clearance throughout its swing and anatomical deformation are not established by these bounded checks. Rendered original art remains the final arbiter; counts, hashes and checks do not add artistic points.

The inherited coherent procedural fields for cedar, copper, snow and enamel remain at the original declared coordinates/scales. New ice profiles use the original color/material language. A full authored/baked albedo-normal-roughness-AO-height texture set for every field has not been supplied; no PBR-map completeness claim is made. Geometry owns the new silhouettes; no image planes or live collision-erasing Booleans were introduced.

Cached original footstep timing is retained, including the original eight-hit rhythm per small actor; a new per-contact foley alignment audit has not been completed. The bell cue remains at `(204-1)/24 = 8.4583333333` seconds. No new service generation, API calls or spend occurred.

## Reproduction and parent handoff

Run from a directory containing `tools/` and `one-counterweight-short/`. Tested with Blender 5.3.0, ordinary Python plus `svgpathtools`; FFmpeg/ffprobe are needed for final encoding, NumPy/SciPy for mix inspection and Playwright with installed Chrome for existing playback checks. The native carries the cached stereo mix, with audio-only VSE and `render.use_sequencer=False` so the camera renders remain 3D.

```powershell
python one-counterweight-short/source-r3/rebuild.py --blender 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
blender --factory-startup -b one-counterweight-short/scene.blend --python-exit-code 1 -t 2 --python one-counterweight-short/source-r3/physical_checks.py
blender --factory-startup -b one-counterweight-short/scene.blend --python-exit-code 1 -t 2 --python one-counterweight-short/source-r3/diagnostic_views.py
```

For the parent's single final full render, create `one-counterweight-short/final-r3/frames/`, then use the original EEVEE scene settings. No custom `--cycles` switch is used.

```powershell
blender --factory-startup -b one-counterweight-short/scene.blend --python-exit-code 1 -t 2 -o //final-r3/frames/frame- -F JPEG -s 1 -e 288 -a
ffmpeg -y -framerate 24 -start_number 1 -i one-counterweight-short/final-r3/frames/frame-%04d.jpg -i one-counterweight-short/audio/mix.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -t 12 one-counterweight-short/final-r3/film.mp4
ffmpeg -y -ss 7.5 -i one-counterweight-short/final-r3/film.mp4 -t 2 -c:v libx264 -crf 17 -c:a aac one-counterweight-short/final-r3/proof-181-228.mp4
```

The proof timing starts at native frame181, whose zero-based time is 7.5 seconds. Full/proof jobs and independent score closure are parent-owned. The builder leaves no live owned Blender jobs at handoff.

## References, authorship and license limits

- The exact generated construction reference `references/r3/construction-design-reference.png`, SHA256 `078afed12d0627d2bf08587b9e0a4967033d7f5de2add09c19ade11d4a4b1d8b`, is design-only. It is neither footage, an approved keyframe nor a physics certificate. Original prompt/provenance are retained locally.
- The actual RIGHT pelican and RIGHT woodland panels in the supplied OpenAI article informed connection/contour design. They were inspected directly; they were not embedded as geometry or claimed as project-owned artwork. Article imagery remains third-party reference; redistribution rights were not established, so these images are not included in the distributable source ZIP.
- The source is authored procedural project code; no new general license grant is invented. Blender, FFmpeg and Python packages retain their respective licenses. Reference and generated-audio usage remains subject to the original provider/account rights; no blanket redistribution clearance is asserted.
- Existing ElevenLabs music/SFX stems, request records, hashes, `audio/cues.json` and exact `audio/mix.wav` are retained. No credential, environment file or private text source belongs in the source archive.

**Status: UNAPPROVED. Physical failure recorded; final independent artistic scores pending. Stop after the parent's final cycle.**


## Final parent render, assessment and mandatory stop

The final native F355 was rendered through the saved original EEVEE128 scene settings as288 native frames at1280×720/24fps. Its12-second `final-r3/film.mp4` SHA-256 is `c6544cfeb9b4f8495a13dc68bf72c2e29fd47e593ae7e41db6e8f0ddd83e4d69`. The exact48-frame181–228 proof derives from those same raw frames and cached audio at7.5s. All frames and the unchanged cached mix are hash-bound in `full-film-provenance.json`; the executed verifier is retained as `media-helper-used.py`. Strict decoding, native-to-MP4 keyframe correspondence and completed Chrome playback with a nonzero audio analyser signal passed. This is technical evidence, not perceptual listening or an artistic/physical pass.

The fresh reviewer verified63 hashes, inspected all288 decoded movieframes, dense181–228,19 full-size keys and all32 neutral images, and reconciled269 objects. Its `independent-review/verdict.md` and `.json` bind the exact source/movie/packet. A failed playback-surface initialization is retained; its assessment is explicitly frame-based and does not claim soundtrack listening. `verdict-public.md` repairs only text encoding and portable paths; raw verdict bytes remain unchanged, with both hashes and repair counts in `public-copy-receipt.json`.

| Axis | Prior completed baseline film | Final R3 film |
|---|---:|---:|
| Identity | 3 | 4 |
| Form | 2 | 3 |
| Composition | 4 | 4 |
| Surface and light | 2 | 3 |
| Choreography | 3 | 4 |

These are independent assessments of different delivered movies, not a controlled causal A/B study. The third recorded art assessment includes the baseline and the earlier scoped construction review; no total source/debug iteration count is invented. Unaided inference identified the cooperative counterweight lift and bell/head gag. The new full-film review retained broad/abrupt flipper and foot transitions, similar chick anatomy and the dark folded/ribbed polar-stage surfaces as visible limitations. The separate geometry-family appendix minimum is2 for the polar stage, birds3, bell/seesaw4; it is not a whole-film average or a cap on other axes.

**Final target unmet. This final creative cycle is CLOSED and STOPPED under the user cap.** No new art/acting/source repair follows these scores. Physical approval remains FAIL: the preserved deck/cushion intersections occur at514 sampled stop-bound instants. Bounded sole, head/clapper and source-edit controls do not certify all bodies, bell swing or unsampled time. Earlier source/review snapshots and the released original movie remain unchanged.

The original verified source ZIP remains `final-r3/editable-source-final-r3.zip`, SHA-256 `71e5d50c5ff7df2791dd80f7e8843a7f0dcbc6768cef43fb26a13e3a0a7c48d7`. Its sanitized export native and exact working F355 native have separately recorded identities; they must not be conflated. The final local development bundle includes the actual working native, this current changelog, original source ZIP, final movie/proof/sourceframes, diagnostic images and review/test/execution records. It is a raw local record, not an approved public export. Credentials and private text sources were not inputs. Existing audio/reference rights remain as stated above; article quality references remain cited at https://learn.chatgpt.com/guides/svg-3d-design.

Recreate the final media with the saved original native render commands above, followed from the R2 root by:

```powershell
python checks/final_cycle_media.py one-counterweight-short/final-r3/media-config.json
```

Use the recorded verifier snapshot for exact historical inspection. No new provider call or paid generation occurred.

