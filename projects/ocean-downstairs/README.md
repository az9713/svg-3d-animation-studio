# An Ocean Downstairs

## Public production edition

The [screening room](https://az9713.github.io/svg-3d-animation-studio/projects/ocean-downstairs/) plays the delivered film and motion proof. The [render archive](https://github.com/az9713/svg-3d-animation-studio/releases/download/five-film-screening/ocean-downstairs-render-archive.zip) holds the frame sequences and intermediate development files. Extract the archive into this project folder to restore its original directory structure.

The production journal below describes the original handoff. Its historical hashes identify the original working files. The [public inventory](https://github.com/az9713/svg-3d-animation-studio/blob/main/projects/ocean-downstairs/artifact-inventory.json) records the SHA-256 of each published production file and release member. The public edition removes workstation file paths and private metadata. The screening film retains its original bytes. Each public source and receipts ZIP includes a member checksum list.

## Production journal

A 16-second original animated short, 1280 × 720, 24 fps, exactly 384 frames.

The tour leaves a girl in a wheelchair facing the inaccessible gallery's wall. She notices a streak in the cleaner's bronze mirror, directs its tilt — “Back a bit. Stop!” — and finds the ray at seated height. She invites the others downstairs, spreads her arms, and leads their flight. The guide puts his blue pennant under his chin so he can follow her too.

`film.mp4` is the Space-sized delivery. `master.mp4` preserves a higher bitrate encode. The three root `keyframe-*.png` files come from the actual film's persistent models and rigs. `proof.mp4` is the local two-second mirror reveal test. `contact-sheet.jpg` is decoded from the finished MP4. `receipts.zip` carries portable editable source and evidence, without credentials.

## Character and design lock

Design master: the supplied `film-atlas/references/ocean-downstairs.png`, copied here as `reference.png`. The actual painting appears in the film as a framed museum exhibition print and is packed in the Blender scene. Approved story: the `ocean-downstairs` entry of `film-atlas/scripts.json`; the portable copy is `story.json`.

One persistent model and rig per recurring character: chestnut curls, vermilion coat, ivory stockings, navy shoes and bronze/leather wheelchair; cleaner in cream, navy trousers, suspenders and peaked cap; guide with blue pennant; three children in blue, ochre and sage. The manta is one articulated animal in the high tank. The mirror reflects that animal through Cycles glossy rays. It contains no substitute ray image or duplicate animal.

This is a sculpted miniature adaptation of the artwork, with simpler architecture and surface detail. It preserves the defining palette, costume, wheelchair, bronze mechanism and story relationship; it does not reproduce the painting's brush texture or exact architectural ornament.

## Editable sources and actual tools

- Installed SVG & 3D Design plugin, version 0.1.2: its `SKILL.md`, SVG construction/fidelity references, physical design guidance and bundled `check_svg_budget.py` were used.
- Local Blender 5.3, Cycles, NVIDIA OptiX when available, fixed four CPU render threads. No remote video generation.
- `An Ocean Downstairs.blend`: packed image textures and fonts; separate model parts, named arm/head/wing controls, 384-frame animation and three motivated cameras. Opens and renders with factory startup; no add-on required.
- Separate editable SVG wave paths on the museum banner and wheelchair back; the latter remain three independently editable Blender curves. `svg/wheelchair-inlay.svg` is exported from those exact saved curve handles. Source SVGs are grouped paths, not traced pixels. Each SVG is smaller than its actual PNG export.
- ElevenLabs Music v2, Text to Sound v3 and multilingual speech v2. Generated locally through the ElevenLabs API using the project's existing environment file. Requests, provider request IDs where supplied, hashes and cue times are in `audio/*.json`. The API key is never copied into any artifact.
- FFmpeg/libx264 and AAC for delivery; OpenCV, Pillow, NumPy and Chrome/Playwright for decoded-output QA.

The completed first three shots retain 12-sample OIDN denoising. A controlled same-frame comparison selected 48-sample OptiX denoising for the final camera shot (frames 289–384). This preserved the clean bronze, faces and contact shadows while avoiding CPU denoising contention. The default CPU fallback uses OIDN. The comparison images are retained locally in `benchmark/`; timings and appearance measurements are in `checks/denoiser-benchmark.json`.

## Physical checks and inspection

`checks/physical.json` measures all 384 frames. The opaque parapet blocks the fixed seated eye-to-ray-center line. At the opening mirror angle, the ray center lies outside the active panel. After the girl directs the tilt it lies inside the panel, at approximately 1.8–1.93 m world height, and the reflected path clears the parapet. The final mirror normal is the bisector of the eye and ray directions. Floating point angular residual is below 0.04° across all frames.

The cleaner's right hand endpoint stays on the pivot knob within 0.000001 m. The rendered rear tyres, caster tyres and bronze support feet meet the floor within 0.000001 m. The mirror has actual trunnions, posts, feet and braces. `checks/rear-supports.png` is a second-angle inspection render. These checks cover the stated hard contacts and optical center path; they are not a full collision, stair gait, cloth or biomechanics simulation.

These are authored scene dimensions, with one Blender unit interpreted as one meter. They are design choices for the film, rather than physical dimensions measured from the supplied painting.

Early inspection found the reflected ray clipped against the frame and the cleaner's arms disconnected from the mechanism. The cameras were lowered into the seated reflection cone, the animal was given an actual banked swimming pose, its material was darkened, the pivot grip was solved geometrically, the gallery floor end was aligned with the parapet, and the followers were spread behind the girl. The girl turns back to grin at her followers in the final shot. The fixed set never changes dimensions during the film.

## Rebuild

The packed scene is the simplest rebuild route. From this folder, with `blender` and `ffmpeg` on PATH:

```text
blender --factory-startup --background "An Ocean Downstairs.blend" --threads 4 --python render.py -- proof
python encode.py --proof
blender --factory-startup --background "An Ocean Downstairs.blend" --threads 4 --python render.py -- film
python encode.py
python verify.py
```

`render.py` skips existing frames. Move any obsolete frames before rerendering an edited scene. All rendered PNG frames are retained outside the receipts ZIP.

To reconstruct geometry from scripts, use `python art.py`, then run Blender `build.py`; reopen its result and run `refine.py`, `polish.py`, `ray_pose.py`, `final_pose.py`, `bank_fix.py` in that order. These are ordered construction passes, not repeated patch operations. The geometry rebuild uses Georgia from the Windows fonts directory; rendering the packed delivery does not require that external font. Supply `reference.png` here before building. `source_check.py` checks packed dependencies, exports the inlay SVG and renders the rear inspection. `physical.py` reruns the geometry checks.

Audio is already provided, so no API call is needed to rebuild the film. To regenerate missing stems, set `ELEVENLABS_API_KEY` in the process environment or point `OCEAN_ENV_FILE` to a private environment file, then run `python audio.py`. Existing stems and their receipts are reused. Never put that private file in this folder or the ZIP.

The receipts exclude raw frame directories, development previews, the master movie, caches and Blender backups. `checks/final-qa.json` records actual decoded-frame counts, stereo sample measurements, and unmuted browser playback to the end. Programmatic audio playback is distinguished from human listening. No Git or ChatGPT Space publication was performed in this child project.

Inside the portable ZIP, the source painting is stored once, packed in the native scene. Run Blender with that scene and `--python extract_reference.py` to recover `reference.png` before a geometry rebuild. The archive contains the original audio MP3 stems; `python audio.py` rebuilds the omitted WAV mix from those cached stems without contacting the API.

`verify_rebuild.py` recovered the packed source painting and rebuilt the cached stereo WAV with networking disabled. Both matched the existing production files byte-for-byte. The actual finished MP4 decoded as 384 distinct frames and played unmuted to 16 seconds in Chrome with zero dropped frames.

The mirror also changes apparent handedness. The final ray bank is checked in projected screen coordinates against the girl's hands at both turn peaks, rather than by comparing raw rotation signs. `checks/bank-direction.json` records the before/after measurements.
