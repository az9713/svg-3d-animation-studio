# Final Ocean commands and runtime

Working directory: `__WORKSPACE__/film-atlas/article-standard-r2/ocean-downstairs`.

Final capped native SHA256: `ec79a61dd8b8ad0fa9b21d28f40ffba944c1ab5d22114ea9579a5d3dd101d542`. No new model/pose/film-camera/timing iteration is authorized. Parent owns one full render and one fresh final review, even if below5.

Blender5.3.0 build02f0899d78e3 is verified. Its bundled QA interpreter is Python3.13.13/NumPy2.3.4 (`checks/blender-runtime-ec79.log`). External audio/annotation/packaging uses Python3.13.5,NumPy2.2.6,SciPy1.16.0,Pillow11.0.0 and FFmpeg7.1.1. Rebuild requires the source's Windows Georgia font path; the supplied native packs its assets.

## Source reconstruction and checks

Only in an isolated copy, run `./rebuild-r4.ps1`. It executes build -> refine -> polish -> ray_pose -> final_pose -> bank_fix sequentially with factory startup before background loading,2 threads and Python exit-code1. The final candidate itself stays frozen. Source reconstruction is recorded; byte-identical Blender serialization is not promised, and a new rebuild hash requires fresh checks.

Read-only gate command pattern:

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --factory-startup -b 'An Ocean Downstairs.blend' -t 2 --python-exit-code 1 --python physical.py
```

The bounded final sequences are:

- physical.py -> all_human_support_r4.py -> joint_contacts_r4.py -> joint_unions_r4.py
- anatomy_audit_r4.py -> bone_lengths_r4.py -> arm_self_contacts_r4.py -> quarter_motion_r4.py -> motion_manifest.py
- own_props_r4.py -> contact_audit.py -> grasp_solids_r4.py -> seated_contacts_r4.py

Logs: `checks/<script>-ec79-full.log`. A process exit0 does not itself mean its JSON predicate passed. The raw shoulder-union predicate FAIL is retained, alongside a direct WORLD-mesh remeasurement of its exact218 failed cache-guard rows. All current source/report/native hashes are in the final receipts.

Cached remix: `python audio_contacts_r4.py`. Do not run `audio.py` main/fetch: that is the legacy generation entry point. The offline remix requires exact-native full foot-support/terrain passes, not an invented overall physical/artistic acceptance. It preserves original mix/cues and9MP3s.

## Actual final media settings

Parent's authoritative plan is `final-r4/media-config.json`: saved native CYCLES,20 samples,1280x720,24fps,384 frames, OPTIX device-only override. No native/model/camera/pose/resolution/timing/sample change is made for performance. The successful26s parent GPU preflight used12 samples and is separately labeled. The existing `render_r4_cpu.py` also explicitly forces12 samples; it is a legacy draft/repro driver, NOT quality-identical to the saved20-sample final render.

A portable CPU fallback that retains the saved native20-sample quality and changes only device/output is:

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --factory-startup -b 'An Ocean Downstairs.blend' -t 2 --python-exit-code 1 --python-expr "import bpy; bpy.context.scene.cycles.device='CPU'" -o '//final-r4/cpu-frames/frame_####' -F PNG -s 1 -e 384 -a
```

This command is provided for reproducibility; this worker did not launch a full film. Parent's actual full-render command/device/frame hashes are recorded by its final media workflow. Never overwrite a published original. Source/native provenance and actual render settings are separate receipts.

After all384 CPU-fallback frames exist, the corresponding matching final movie command is:

```powershell
ffmpeg -y -framerate 24 -start_number 1 -i final-r4/cpu-frames/frame_%04d.png -i audio/mix-r4.wav -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart 'An Ocean Downstairs-r4.mp4'
```

Use the actual parent frame pattern when its OPTIX render is used instead. The parent frame ledger is authoritative for those output names.

## Excerpts from the single full render

Do not render four independent proof animations. Extract these48-frame/2s excerpts from the same full-film raw frames/movie:

| Proof | Inclusive native frames | Audio extent seconds | Measured event |
|---|---:|---:|---|
| Stair/floor |205-252|8.5-10.5|Child3L229.75 surface4.414215m/s|
| Turnback |144-191|5.958333333-7.958333333|GuideR168.75 surface6.088231m/s|
| Fast floor launch |286-333|11.875-13.875|GuideL310 surface8.261991m/s|
| Ending |337-384|14-16|Actual native movie-camera group/payoff|

Example using those same CPU-fallback frames, with no rerender:

```powershell
ffmpeg -y -framerate 24 -start_number 205 -i final-r4/cpu-frames/frame_%04d.png -ss 8.5 -t 2 -i audio/mix-r4.wav -frames:v 48 -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart 'checks/stair-proof-ec79.mp4'
python verify_encoded_audio_r4.py 'checks/stair-proof-ec79.mp4' --start-frame 205 --end-frame 252 --label stair
```

The helper records actual decoded stereo/rate/levels, source correlation/lag, frame extent and included cue stems. Correlation does not invent an audible review. A real listener's note can be recorded with `--audible-note`; default audible status is incomplete. Full movie verification uses the helper defaults1-384.

## Diagnostic stills and terminal source package

Existing anatomy and grasp views are genuine native front/side/rear captures with marker bindings cleared in unsaved copies. Measured overlays preserve raw PNGs. Workbench has no true reflection; it does not replace the parent's Cycles optical review.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --factory-startup -b 'An Ocean Downstairs.blend' -t 2 --python-exit-code 1 --python evidence_r4.py -- --stills-only
python package_final_r4.py
```

The stills-only flag creates current-camera/contact/family stills and deferred excerpt metadata, never the four separate animations. The terminal packager verifies frozen sources/current report/native hashes and retains raw FAIL predicates. It creates `checks/final-ec79-source/` and `Ocean-final-ec79-repro-source.zip` without invoking a renderer or changing the native. The portable package reproduces this final candidate; historical failure binaries stay indexed in the original local checks folders.

External dependencies are listed in requirements-external-r4.txt, including installed requests2.32.3. Its import reports a local optional-dependency compatibility warning; the offline cached remix still completed. No request/fetch is used for this revision, and no clean-environment installation claim is made.
