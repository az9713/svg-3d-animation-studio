# A Chance of Fingers

## Public production edition

The [screening room](https://az9713.github.io/svg-3d-animation-studio/projects/chance-of-fingers/) plays the delivered film and motion proof. The [render archive](https://github.com/az9713/svg-3d-animation-studio/releases/download/five-film-screening/chance-of-fingers-render-archive.zip) holds the frame sequences and intermediate development files. Extract the archive into this project folder to restore its original directory structure.

The production journal below describes the original handoff. Its historical hashes identify the original working files. The [public inventory](https://github.com/az9713/svg-3d-animation-studio/blob/main/projects/chance-of-fingers/artifact-inventory.json) records the SHA-256 of each published production file and release member. The public edition removes workstation file paths and private metadata. The screening film retains its original bytes. Each public source and receipts ZIP includes a member checksum list.

## Production journal

A 16-second silent miniature comedy, 1280 × 720, 24 fps, exactly 384 frames. Original local Blender production for the five-film collection. No Git or Space publication is performed here.

## Story

An alpine weatherman hangs up his brass sun, folds his umbrella, and settles into his striped deck chair. A giant child's finger appears. The hand grasps the glass and gives the globe one left-right shake. The station and its occupant move together; loose snow keeps moving and falls after the globe stops. The brass sun swings on its wire. The finger returns. The man raises **DON’T.** The finger freezes, withdraws, and the man opens his umbrella while still watching the sky.

The jokes are carried by the real placard and the closing action. The movie contains no production notes, explanatory captions, or narration.

## Files

- `film.mp4`: compact H.264/AAC delivery. `film-master.mp4`: higher-quality encode from the same 384 rendered source frames.
- `keyframe-1.png`, `keyframe-2.png`, `keyframe-3.png`: the sun/umbrella setup, the shake, and the placard, extracted from frames 27, 181, and 290 of the same scene.
- `proof.mp4`: a 48-frame, two-second local optical/contact test covering frames 193–240, including the last tilt, the return to the table, and continuing snow motion. An initial 960 × 540 proof was inspected before the full render; the delivered proof is refreshed at 1280 × 720 from the final scene frames.
- `contact-sheet.jpg`: 16 decoded movie frames with time labels outside the movie.
- `scene.blend`: native editable geometry, separate character and hand rigs, camera animation, native SVG lettering curves, procedural materials, and packed soundtrack. No external textures or character images are needed.
- `svg/`: editable outlined placard and station plaque, and actual browser-rendered PNG previews. Each letter remains separately editable in the SVG and in Blender.
- `scripts/`: source creation, scene finalization, rendering, encoding, and verification.
- `qa/`: machine-readable scene, physical, SVG, strict decoding, and browser playback reports. Scratch renders and logs remain local; only relevant reports enter the receipt archive.
- `audio/`: original ElevenLabs stems, sanitized requests and hashes, cue list, and 48 kHz stereo mix.
- `receipts.zip`: portable scene, vectors, scripts, audio, provenance, and QA. Frames and movie encodes are separate to keep the receipt package below 10 MiB.

## Character and material lock

One persistent weatherman model is used throughout: saffron parka with brass zip and patch pockets, ink trousers, black boots, petrol knit cap with ivory rim, pale walrus moustache, rose nose, black pupils, and teal mittens. Head, shoulders, elbows, pelvis, knees, placard, and umbrella have named editable controls. No replacement portrait or generated character image is substituted for a shot.

The child has one continuous fused skin mesh for palm, wrist, index, and curled fingers, plus an articulated continuous thumb and separate nails. The bare-hand version is the delivered design. The initial segmented construction was repaired before the final proof and full render.

The child's wrist now continues into an oatmeal rib-knit cuff and a connected russet winter sleeve extending beyond frame right. The sleeve follows the existing hand rig without changing the grip or timing. Source projections audit all 384 frames; decoded-frame color checks verify the sleeve/cuff reaches the right edge in every frame where the former rounded wrist end would have been visible. The sleeve remains outside the globe and placard silhouettes. See `qa/forearm-continuity.json` and `qa/forearm-continuity-decoded.json`.

The station is a constructed timber chalet, with a pitched standing-seam copper-red roof, separate snow deposits, corner framing, clapboard edges, brass window frames and mullions, lit honey-colored glazing, chimney, cup anemometer, grounded firs, carved mountain shapes, slatted deck, and a supported folding chair. The globe has two concentric connected glass surfaces, a joined bottom rim, a seated gasket, and a turned walnut/brass plinth. It is geometry, not a transparent sphere drawn over a raster plate.

Scale is 25 mm per scene unit: 132 mm globe diameter, 1.875 mm nominal radial glass wall. The glass material uses transmission and IOR 1.46. The film uses local Cycles/OptiX rendering with denoising and eight samples per final frame, with two render threads to share the machine. Designed inspection stills use more samples.

## Physical tests and revisions

The original shell had reversed normals. Those were repaired; coincident poles were welded, and the actual saved shell has zero non-manifold edges and positive signed volume. Broad light reflections were reduced, while a narrow edge reflection preserves the glass silhouette.

The hand's overlapping construction segments were voxel-fused and smoothed. Skin points intruding through the sphere were pushed to the external glass boundary. The measured closest index clearance is about 0.10 mm; thumb clearance is about 0.15 mm. The hand follows the globe during the grasp and remains attached until the base has returned to rest.

The station and man share an anchored stage. The all-frame audit measures their stage-relative transforms, plinth/table clearance, and all 185 snowflake positions. The root tilt occurs once with a damped return. The snow is world-space geometry with fixed world-down gravity, drag, an impulse during the shake, spherical containment, and contacts with the stage and chalet roof. It continues moving after the globe stops. The hanging sun has an independently damped angular swing. See `qa/scene-qa.json` and `qa/physical-tests.json` for measured results rather than inferred physical claims.

A thin felt pad fills the 0.75 mm allowance beneath the wooden plinth and contacts the tabletop at rest. The complete pad and plinth lift together with the grasped glass.

The receipt archive was extracted to a separate folder and its Blender scene reopened with no external WAV present. The packed soundtrack and all 14 SVG letter curves were available. A cap-material edit was saved and reopened in a scratch copy to verify native editability; the delivered character retains the original petrol cap. See `qa/portability-qa.json`.

The sun was moved to the left of the umbrella for a readable suspension. The placard has a slanted pole reaching the raised left glove. The closed umbrella leans to the right so its shaft does not cross the lettering. The grip, sign, and final umbrella were inspected in actual renders.

## Actual tools and sources

- Installed **SVG & 3D Design** plugin, version `0.1.2`: `skills/svg-3d-design/SKILL.md`, `references/svg-construction.md`, `references/physical-design.md`, and its actual `scripts/check_svg_budget.py` helper.
- Local Blender **5.3.0** and its Python API; Cycles with local RTX 3050 OptiX. No cloud video renderer.
- Python, fontTools, Pillow, NumPy, SciPy, Requests, OpenCV; FFmpeg/ffprobe; local Edge controlled by Playwright for exact SVG previews and real MP4/stereo playback.
- Arial Bold was used only to create vector outlines. The delivery lettering is outlined and does not require the font. No external reference photographs, stock models, or generated character art were copied into this scene.
- ElevenLabs `music_v2` and `eleven_text_to_sound_v3`, using the already authorized project `.env` locally. Requests, endpoints, byte sizes, and SHA-256 hashes are recorded beside each stem. Credentials and request headers are never written to receipts. No spoken line is needed for the silent visual punch line.
- The stereo master is normalized to approximately −20 LUFS with a −1.5 dB true-peak ceiling; the exact FFmpeg measurement is in `audio/loudness.json`.
- ElevenLabs endpoint references: [music](https://elevenlabs.io/docs/api-reference/music/compose), [sound effects](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert). The source of each generated sound is its saved JSON request, not a reused library recording.

## Rebuild

Use Blender 5.3, FFmpeg/ffprobe, and Python with the packages above. From this folder, create the geometry with:

```text
python scripts/audio.py
blender --factory-startup -b -t 2 --python scripts/build.py
blender --factory-startup -b scene.blend -t 2 --python scripts/finalize.py
blender --factory-startup -b scene.blend -t 2 --python scripts/polish.py
blender --factory-startup -b scene.blend -t 2 --python scripts/sleeve.py
blender --factory-startup -b scene.blend -t 2 --python scripts/scene_qa.py
blender --factory-startup -b scene.blend -t 2 --python scripts/render.py -- proof
python scripts/deliver.py proof
blender --factory-startup -b scene.blend -t 2 --python scripts/render.py -- full
python scripts/deliver.py final
python scripts/deliver.py proof
python scripts/decoded_forearm_qa.py
python scripts/playback.py
```

The supplied SVGs and cached audio make this rebuild offline. The receipt ZIP carries the MP3 stems and the mix packed in the scene; the first command recreates `audio/mix.wav` from those cached stems without an API call. To redesign the vector props, run `scripts/assets.py` first; it expects Windows Arial Bold or an equivalent font path adjustment. `scripts/svg_check.py` uses the installed plugin's budget helper and local Edge. To regenerate missing sounds, `scripts/audio.py` reads the project key from the enclosing project `.env` or `ELEVENLABS_API_KEY`; existing stems are reused without any request. To render the packed scene elsewhere, only Blender and the delivered scene are needed; the external `audio/mix.wav` is also supplied beside the ZIP for FFmpeg encoding.

The renderer resumes existing PNG frames. Move `frames/` aside before rendering an edited scene.

## Limits

The snow is a deterministic damped particle treatment, not a full Navier–Stokes liquid simulation. Roof and stage contacts are tested; branches, chair fabric, and the moving character are not full collision meshes. The glass has real thickness and Cycles refraction, but there is no fluid volume inside the shell, and no claim of physically calibrated liquid caustics. The hand and person are stylized maquettes. Low-sample denoising can soften tiny reflected details; the readable action and lettering were checked at delivery size. The initial disc-like light reflections are retained as intentional studio reflections rather than eliminated from the glass entirely. Browser playback verification exercises decoded stereo channels; it does not substitute for a human listening review on every playback device.
