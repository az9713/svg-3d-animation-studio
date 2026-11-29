# Open Wide, Your Majesty

## Public production edition

The [screening room](https://az9713.github.io/svg-3d-animation-studio/projects/open-wide/) plays the delivered film and motion proof. The [render archive](https://github.com/az9713/svg-3d-animation-studio/releases/download/five-film-screening/open-wide-render-archive.zip) holds the frame sequences and intermediate development files. Extract the archive into this project folder to restore its original directory structure.

The production journal below describes the original handoff. Its historical hashes identify the original working files. The [public inventory](https://github.com/az9713/svg-3d-animation-studio/blob/main/projects/open-wide/artifact-inventory.json) records the SHA-256 of each published production file and release member. The public edition removes workstation file paths and private metadata. The screening film retains its original bytes. Each public source and receipts ZIP includes a member checksum list.

## Production journal

A wordless 16-second illuminated-manuscript comedy. A knight mistakes an approaching dragon for a threat. The dragon's open mouth reveals a red tournament lance, complete with a hanging pennant, caught between its rear teeth. Sword put aside, the knight braces a boot against a lower tooth and pulls with both hands. The relieved dragon works its jaw and sighs a smoke ring. A distinct lapis dragon arrives with a red-and-ivory shield visibly wedged between its jaws. The knight takes off his helmet and gets his sleeves ready for the next patient.

## Delivery

- `film.mp4`: 1280×720, 24fps, exactly 384 decoded frames, stereo AAC. Space copy targeted below 10 MiB.
- `film-master.mp4`: higher quality H.264 master, CRF 16.
- `01-the-inconvenience.png`, `02-the-heave.png`, `03-the-next-patient.png`: designed frames 64, 181 and 365, rendered from the same scene and rigs as the film.
- `proof.mp4`: two-second local mechanism proof, frames 181–228, with the corresponding stereo mix excerpt.
- `contact-sheet.jpg`: actual decoded final-film frames, with frame numbers and timestamps.
- `Open Wide, Your Majesty.blend`: editable SVG surfaces, ink contours, keyed rig controls, packed Georgia font and packed stereo audio. Includes a separate “Master • picture and stereo” sequencer scene.
- `art/*.svg`: independently editable vector keyframes. `art/master.json` is the full shared path/rig source, including both dragons and every knight part.
- `receipts.zip`: portable allowlisted source, packed scene, keyframes, proof, audio assets and provenance, and QA reports. No credentials or environment files.

Final delivery measurements: `film.mp4` is 1,180,507 bytes; the preserved higher-quality master is 1,952,573 bytes. The delivery decodes to exactly 384 frames and 16.000 seconds; the proof decodes to 48 frames and 2.000 seconds. End-to-end unmuted Chrome playback reached the end with zero dropped frames and measured signal in both stereo channels. The three delivered Blender keyframes match their decoded film frames at 34.55–34.79 dB PSNR after delivery compression.

## Character lock and staging

The red dragon always has vermilion skin, burgundy wing membranes, a gilt belly and scales, two pointed gold horns, a cream almond eye with vertical pupil, and a short curl-tipped tail. The second dragon is lapis, with blue wing membranes, a curled gold horn, cheek rosette and a separately authored red/ivory/gold shield. Both use a body, head, interior, hinged lower jaw and eyelid rig. They are different customers, not a color change applied mid-shot.

The knight has a lapis surcoat, gilt cross and belt buckle, overlapping silver armor, tan hands, a greathelm with one vermilion plume, and a brown moustache revealed at the end. One set of torso/head/limb shapes is used throughout. Two-link arm and leg solves connect the limbs. The two grips are 60 design pixels apart in the lance's own coordinate system. The boot toe has a fixed lower-tooth contact point. The red lance, its ferrule and hanging pennant share a single rigid control throughout extraction.

The castle, dragon feet, supporting boot, laid sword and extracted lance all meet a drawn support plane. Foreground folio masks crop the entering and departing dragons at the illuminated picture window. No explanatory production labels appear inside the film; the title and manuscript colophon are the only lettering.

## Timing

| Time | Action |
|---|---|
| 0–1.7s | Dragon approaches; knight draws sword; mouth opens. |
| 1.7–3.7s | Red shaft and pennant are exposed; knight puts the sword down. |
| 3.7–6.1s | Knight approaches, takes both grips and plants his boot against the lower tooth. |
| 6.1–9.3s | Continuous heave along an eight-degree downward-left path; tip clears at frame 212, 8.792s. |
| 9.3–11.7s | Lance is lowered to the ground; dragon exercises its hinged jaw and exhales a smoke ring. |
| 11.85–13.85s | Red dragon backs away; separate blue dragon approaches with the shield in its jaws. |
| 13.7–16s | Helmet comes off; the knight folds the cream cuffs and prepares to work again. |

## Actual tools and source names

The installed **SVG & 3D Design** plugin skill was read from the user's `.codex/plugins/cache/openai-curated-remote/svg-3d-design/0.1.2/skills/svg-3d-design/SKILL.md`. Its SVG construction, reference-design and physical-design guidance informed the build. Its actual `scripts/check_svg_budget.py` validator was run on the final current SVGs and their normal PNG exports. This is a local skill-and-Blender workflow, not a hosted 3D-generation service.

Blender 5.3.0 renders the actual movie locally with the Workbench engine, flat pigment materials and a fixed orthographic camera; render threads are limited to three. Original editable SVG paths are sampled to separate Blender fill meshes and ink curves. `author.py` owns the illustrations; `motion.py` owns the shared kinematics; `build.py` creates the packed editable stage. No raster character cutouts, generative video or substituted keyframe stills are used in the motion.

Original art source names: `author.py` and `art/master.json`; no external character reference or approved character art was supplied for this film. Font source: installed Windows `georgia.ttf`, embedded in the Blender scene. `svgpathtools` samples the authored contours. Chrome/Playwright renders the SVG validation exports. Pillow assembles sheets. FFmpeg/libx264 encodes video and AAC audio; ffprobe, FFmpeg, OpenCV and Web Audio/Chrome check the actual decoded output.

ElevenLabs `music_v2` created the 16-second instrumental lute/recorder/viol score. ElevenLabs `eleven_text_to_sound_v3` created sword draw, sword put-down, wooden extraction strain/pop, smoky sigh, armor/cloth and padded footfall effects. The existing project `.env` supplied authentication only at request time; no token appears in receipts. Each `audio/*.json` records the actual prompt, model, endpoint, request ID where returned and source SHA-256. `audio/cues.json` records the timed mix, and `audio/mix-measurements.json` records its levels. No spoken lines are necessary for the visual joke.

## Measured checks and repairs

`qa/physical-tests.json` measures all 384 rig samples. Hand-to-forearm endpoint error is below 10^-10 design pixels; the boot datum is exactly (674,443) from frames 139–215. All tested ankle endpoints meet the leg endpoints within numerical precision. The lance has a 10px filled shaft in a 12px rear-tooth corridor, giving about 0.951px geometric clearance on each side at the eight-degree angle. These measurements concern filled SVG boundaries before antialiased ink strokes.

Early inspections found contours bleeding through overlapping armor, an overlong folded support leg and a recoil that moved the hip before the boot could release. Layer spacing, limb lengths and recoil timing were repaired. The shaft was then tilted below the helmet while preserving the rear-tooth wedge. The eye received its filled pupil through corrected paint order. The second shield was placed behind the head/teeth and the lower jaw opened around it. Story-frame inspection also caught double-applied pivots on the locally authored sword and smoke: their controls were corrected, and the sword draw was staged out of its scabbard before rotation. The incomplete first full render was stopped and its generated intermediates replaced. The revised two-second proof and sample images were inspected before the final full sequence render.

`qa/svg-validation.json` reports current SVG/PNG byte sizes, dimensions, unique IDs and absence of embedded rasters. `qa/editability.json` reports reopening the actual packed scene, checking its keyed controls and a reversible lance move/recolor. `qa/video-verification.json` records a strict full-file decode, actual 384-frame count, stereo signal statistics, keyframe correspondence and end-to-end unmuted Chrome playback with both Web Audio channels measured.

## Rebuild

Unzip the portable source into one folder. Cached generated MP3 sound assets and the packed Blender stereo mix are provided, so rebuilding requires no API key or new generation charges. `audio_build.py` reconstructs the external `audio/mix.wav` from the cached MP3s. The ZIP avoids duplicating that PCM mix, which is already inside the packed scene. Install Python packages `svgpathtools pillow numpy scipy requests python-dotenv opencv-python playwright`; use an installed Chrome and FFmpeg. Blender 5.3 is the tested local version. Update the two Windows font/Chrome paths if rebuilding on a different system.

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
python audio_build.py
python author.py
python physical_tests.py
python validate_svg.py
& $blender --factory-startup -b -t 3 --python build.py
& $blender --factory-startup -b 'Open Wide, Your Majesty.blend' -t 3 --python render.py -- proof
python finish.py proof
# Inspect the proof before continuing.
& $blender --factory-startup -b 'Open Wide, Your Majesty.blend' -t 3 --python render.py -- final --reuse
& $blender --factory-startup -b 'Open Wide, Your Majesty.blend' -t 3 --python pack_scene.py
& $blender --factory-startup -b 'Open Wide, Your Majesty.blend' -t 3 --python check_editable.py
python finish.py
python qa_video.py
python package.py
```

To regenerate or remix the audio, `python audio_build.py` reuses the cached MP3s; only missing assets trigger ElevenLabs requests, using a project `.env` above the film tree. Do not distribute that file.

## Material limitations

This is an intentionally flat, layered manuscript illustration animated in a real editable Blender scene. It is not a volumetric character sculpture or a rigid-body/material-force simulation. Contact tests are exact in the orthographic picture plane and do not establish a manufactured fit. Gold is illustrated pigment with designed gilt highlights, not physically simulated metal leaf. Smoke is a drawn expanding ring rather than a fluid simulation. The final cuff gesture is a brief stylized illustration; the armor is not fully disassembled. Stereo decoding and browser playback are measured; subjective sound balance still benefits from a human screening on the intended speakers. No Git, Space or other publication was performed in this child chat.
