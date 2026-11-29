# One More Tap

## Public production edition

The [screening room](https://az9713.github.io/svg-3d-animation-studio/projects/one-more-tap/) plays the delivered film and motion proof. The [render archive](https://github.com/az9713/svg-3d-animation-studio/releases/download/five-film-screening/one-more-tap-render-archive.zip) holds the frame sequences and intermediate development files. Extract the archive into this project folder to restore its original directory structure.

The production journal below describes the original handoff. Its historical hashes identify the original working files. The [public inventory](https://github.com/az9713/svg-3d-animation-studio/blob/main/projects/one-more-tap/artifact-inventory.json) records the SHA-256 of each published production file and release member. The public edition removes workstation file paths and private metadata. The screening film retains its original bytes. Each public source and receipts ZIP includes a member checksum list.

## Production journal

A sixteen-second silent theatre comedy, rendered locally in Blender. Ada finishes her dance, hears a tap she did not make, challenges the floor, and puts both feet on a stool. Underneath, Jo is repairing the stage with a hammer. Suspicion becomes a rhythmic partnership. Ada opens the hatch and bows to Jo; Jo gets a first curtain call, hammer still in hand. One planted floorboard gives a final squeak.

## Deliverables

- `film.mp4`: 1280 × 720, 24 fps, exactly 384 decoded frames, 16 seconds, H.264 with stereo AAC. Actual verification and byte count are in `checks/final-playback.json`.
- `master.mp4`: higher-bitrate CRF 14 H.264 master. Original rendered JPEGs and the PCM audio mix remain available locally.
- `keyframe-1.jpg`, `keyframe-2.jpg`, `keyframe-3.jpg`: the stool, underside reveal, and generous bow, taken from the actual film's same models, rigs and rendered frames.
- `proof.mp4`: two-second local contact proof, frames 133–180, with the matching audio excerpt. `checks/proof-sheet.jpg` shows samples inspected before full rendering.
- `One More Tap.blend`: packed editable scene, materials, camera cuts, hierarchy rigs, and all 384 frames of animation keys. No image textures, external character files or downloaded models are needed.
- `svg/theatre.svg`: editable independent SVG ray paths, frame contour, background, and marquee. Actual path elements are parsed into independently named 3D elements in the film. The marquee remains an editable Blender font object.
- `contact-sheet.jpg`, `checks/`, `audio/`, `scripts/`, and portable `receipts.zip`.

## Character lock and acting

Ada uses one silver dress, porcelain face, ink bob, champagne fan feathers, silver headband, black tap shoes and ivory gloves. Jo uses one warm face, pinned bob, blue cap, work overalls, brass buttons, dark shoes and a single silver-headed ash-handled hammer. Each woman has exactly one master object hierarchy, reused across every camera cut. No regenerated character artwork or per-shot substitute models are used. The smile curves emerge when the performers choose the rhythm exchange. Ada's bow turns toward Jo; Jo's subsequent bow faces the audience. Jo turns her wrist outward in the bow so the hammer head remains visible beside her overalls.

The rigs are editable mesh-object hierarchies with keyed joint endpoints and root/head/torso controls, rather than a skinned armature. The three keyframes are final rendered frames, not reference pictures composited over the animation.

## Physical and visibility checks

`audio/contacts.json` is the shared authority for ten shoe strikes and ten hammer strikes. `scripts/proof.py` evaluates the saved scene at those actual frames and measures the selected shoe plate's lowest surface or hammer head's upper surface. The floor top is z=0 m; its underside is z=-0.18 m. The seat top is z=0.99 m. Results are recorded in `checks/contacts-measured.json`, including both shoes on the stool and Jo's final grounded mark.

The under-stage camera is physically behind the front fascia and below the same floor. The floor is neither moved nor removed for the reveal. Jo's face, hammer head, and underside contact are visible together. The hammer grip was moved outward after checking the swing near her face. `checks/scene-qa.json` records actual mesh-surface intersection tests against skull, ears, hair and cap, including half-frame samples near the visible strikes. It also measures the glove/knob centres through the hatch pull. The hatch is a spring-assisted hinge; Ada touches its knob during the first part of the lift. Jo lifts her shoes through the opening before stepping onto the fixed deck.

The stool has four legs and a crossbar. The ladder rails terminate in the lower floor. Fixed planks remain stationary except for one 2 mm elastic pressure deflection at the last squeak. Jo's final shoes stand on the deck beside the opening. The second-angle image also demonstrates a representative silver-to-champagne material edit reopened from the saved scene; that image is a QA edit, not a film frame.

These are constrained, authored movements, not rigid-body or musculoskeletal simulation. Tests establish sampled contacts, visibility and selected surface intersections; they do not certify continuous whole-body collision freedom, anatomically realistic squatting, or a dynamically simulated ladder climb. Lighting uses Eevee ray tracing, with its screen-space reflection limitations. The staging and motion are deliberately compact to fit sixteen seconds.

## Audio and provenance

All score and effect masters were generated through the user's existing ElevenLabs account using the project's existing `.env`. No credentials are included here. `audio/*.json` records provider, endpoint, model, prompt, request ID when returned, and original SHA-256. `audio/cues.json` records the actual mix placements; `audio/contacts.json` records their physical sources. There are no necessary spoken lines.

- Score: ElevenLabs `music_v2`, sparse period clarinet/string miniature, requested without percussion, piano attacks or voices.
- Shoe, hammer, applause and squeak: ElevenLabs `eleven_text_to_sound_v3`.
- The single shoe/hammer effects are onset-trimmed and shortened, then placed exactly at `(contact_frame - 1) / 24` seconds. The decoded peaks occur within 2 ms of each trimmed onset. Early hammer answers are intentionally quieter and originate beneath the still-closed floor. The audience remains off camera.
- `audio/mix.wav` is the 48 kHz stereo rebuild master. The final AAC track is decoded and checked independently for two live channels and stereo difference. Chromium also plays the entire MP4 unmuted through an ended event; see `checks/final-playback.json`.

API references: [Music composition](https://elevenlabs.io/docs/api-reference/music/compose), [sound effects](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert).

## Actual tools and rebuild

The installed SVG & 3D Design plugin skill at `svg-3d-design/0.1.2/skills/svg-3d-design/SKILL.md` and its SVG construction reference were read and applied. Its actual `check_svg_budget.py` validator was run against the current SVG and a fresh Chromium PNG export. An unchanged copy of that validator is bundled in `scripts/`; `checks/plugin-validator.json` records its origin and hash. `checks/svg-budget.json` records 1,743 SVG bytes against an 86,079-byte 1280 × 720 PNG. The SVG has 16 unique editable IDs and no embedded raster art. The finished scene was built and rendered with installed Blender 5.3, Eevee ray tracing at 64 samples and a four-thread limit. FFmpeg encodes and fully decodes the result. Python, Pillow, NumPy, SciPy, Requests, python-dotenv, OpenCV and Playwright perform source generation, mixing, sheets and QA. No cloud video generation was used.

From this folder, with Blender and FFmpeg installed:

```powershell
python -m pip install -r requirements.txt
blender -b -t 4 --python scripts/build.py
blender -b "One More Tap.blend" -t 4 --python scripts/proof.py -- proof
blender -b "One More Tap.blend" -t 4 --python scripts/scene_qa.py
blender -b "One More Tap.blend" -t 4 --python scripts/render.py
python scripts/vector_export.py
python scripts/rebuild_verify.py
python scripts/deliver.py encode
python scripts/deliver.py verify
python scripts/deliver.py package
```

Use the cached `audio/mix.wav` to rebuild without any network access or credentials. Optional regeneration is `python scripts/audio.py`; it reads `.env` at the original project root, never prints its value, and skips already-cached effect files. For relocation, use the cached audio or adjust that environment-file path. `vector_export.py` and browser QA use the Windows Chrome installation path, which can be changed on other operating systems. The bundled validator runs without the plugin installed elsewhere. Animation rendering resumes missing JPEGs; move existing frames aside before rebuilding a changed scene. `build.py` reads the current SVG as its editable master; path, stroke and marquee edits are retained. `rebuild_verify.py` rebuilds in an isolated folder and compares geometry, materials and nine sampled poses against the packed scene.

No Git commit, external message, Space publication or other-film edit is part of this delivery.
