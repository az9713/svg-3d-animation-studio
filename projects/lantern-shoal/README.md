# Lantern Shoal

## Public production edition

The [screening room](https://az9713.github.io/svg-3d-animation-studio/projects/lantern-shoal/) plays the delivered film and motion proof. The [render archive](https://github.com/az9713/svg-3d-animation-studio/releases/download/five-film-screening/lantern-shoal-render-archive.zip) holds the frame sequences and intermediate development files. Extract the archive into this project folder to restore its original directory structure.

The production journal below describes the original handoff. Its historical hashes identify the original working files. The [public inventory](https://github.com/az9713/svg-3d-animation-studio/blob/main/projects/lantern-shoal/artifact-inventory.json) records the SHA-256 of each published production file and release member. The public edition removes workstation file paths and private metadata. The screening film retains its original bytes. Each public source and receipts ZIP includes a member checksum list.

## Production journal

A 16-second illustrated harbor film. A boy recognizes Dad's enormous illuminated red carp kite above the fog. The ferry turns away from the black rock into the safe channel. A mooring loop drops over the pier bollard; the boy runs down the gangplank into Dad's yellow coat. “You saw my fish?” “EVERYBODY saw it!” Six ferry passengers wave behind the embrace.

## Delivery

- `film.mp4`: 1280×720, 24 fps, exactly 384 decoded video frames, H.264 with 48 kHz stereo AAC; delivery size and actual decode in `media-qa.json`.
- `film-master.mp4`: higher quality CRF 17 master; delivery uses CRF 23.
- Three `keyframe-*.png` images and corresponding JPEG previews are exact frames 23, 198 and 365 from the same Blender animation.
- `proof.mp4`: a local 48-frame, two-second steering/rock-clearance proof, frames 169–216, inspected before rendering the full film.
- `contact-sheet.jpg`: 16 samples decoded from the delivered MP4.
- `lantern-shoal.blend`: packed editable 318-object Blender scene, baked transform rigs and animated curve control points. Images are packed; no remote assets or keys needed to open or render it.
- `receipts.zip`: portable source, packed scene, proof, three JPEG keyframes, generated audio, QA and provenance; excludes raw frame sequences, duplicate raster assets, caches, credentials, and the larger master.

## Source and character lock

Original story: `film-atlas/scripts.json`, entry `lantern-shoal`. Design master: `film-atlas/references/lantern-shoal.png`. The approved watercolor carp is used directly as a UV cutout with an editable warm-hue matte. The painted sky, waves and shaped harbor shoreline are cropped UV surfaces from that same master, with a procedural shoreline feather. No remotely generated video, substitute image master, or external stock imagery was used.

Boy: the same red raincoat, blue trousers, dark hair, face and boots in all shots. Dad: the same yellow hooded coat, face, trousers and boots. Each uses one SVG part master per body component; the separate heads, bodies, arms and legs are instanced into recurring rigs. The same ferry hull is used underway and moored. The skipper uses Dad's yellow-coat asset family as a supporting extra, not a separately regenerated design. Six supporting passengers reuse the two asset families.

Actual production tools: installed **SVG & 3D Design 0.1.2** skill, its `svg-construction.md`, `svg-fidelity-rubric.md`, physical-design reference, `check_svg_budget.py` and `review_alpha.py`; Python 3.13, resvg-py, local Blender 5.3 Cycles, FFmpeg/ffprobe, Pillow, NumPy, SciPy and authorized local ElevenLabs HTTP requests. The 17 economical SVGs are editable surfaces/gradients with separate component files, not raster traces or embedded source PNGs. All pass SVG-versus-exported-PNG byte budgets. Dad's face alpha review found no enclosed transparent defects.

## Staging, edits and measurements

The first sample review led to a shaped, feathered shoreline in place of a hard rectangle; a clean warm-hue carp matte; corrected sprite transform origins; a properly connected lamp and drawing; a wake constructed from the ferry's past trajectory; a closer final camera; a two-arm embrace; and larger waving passengers grounded on a railed upper deck.

`scene-qa.json` measures the actual saved scene over every hero frame: maximum cord-to-hand and cord-to-bridle endpoint error are both **0.0** in projected X/Z; taut kite length varies **3.7521–3.8103** illustrative units with wind bob and controlled reel motion. Minimum conservative visible rock-to-hull vertical clearance is **0.69085** units. The pier, rock and painted shore have no animation data. The mooring loop begins at radius **0.98**, clears a **0.784** half-width bollard head by **0.196**, and settles at radius **0.63** around a **0.5225** half-width neck, leaving **0.1075** radial clearance. Gangplank end heights and the boy's running root use the same **1.32/2.05** slope; the planted landing ends on the pier.

The kite cord is straight under load and the bridle stays connected. The mooring loop visibly descends over the head and sits at the neck. Shore vegetation and piers are part of the locked shore layer and never move with the boat. The foreground rope is behind the reunion figures. The gangplank is supported at its two ends, with no vessel motion while the boy crosses.

## Audio provenance

ElevenLabs generated the score, harbor ambience, metal clip, reel/paper snap, thrown rope, boots, and five spoken cues. `audio/*.json` records exact prompts, model IDs, request IDs where supplied and SHA-256 hashes. Boy lines use voice `EXAVITQu4vr4xnSDxMaL`; Dad/skipper use `JBFqnCBsd6RMkjVDRZzb`, `eleven_multilingual_v2`. These are stock synthetic voices, not clones of actual performers. The boy role is performed with a stock higher voice rather than a claimed child recording. `audio/cues.json` records mix timings and bounded speed adjustments. The score ducks under dialogue. All generations are preserved as MP3s, and `mix.wav` is the 48 kHz stereo edit master. The project `.env` was read only by the audio generation script and is excluded from receipts. Final AAC is fully decoded and measured for two non-silent channels and stereo differences. Windows native stereo WAV playback returned successfully; this is not an independent human listening review.

## Rebuild

Open `lantern-shoal.blend` directly and render frames 1–384. For a source rebuild, install Python packages `resvg-py pillow numpy scipy requests`; run `make_assets.py`, then local Blender with `--background --threads 3 --python build_scene.py`. Set environment variable `LANTERN_PASS=final` to render all frames. `render_existing.py` renders an already saved scene; its default is the two-second proof, and `LANTERN_PASS=final` selects the film. `finish.py` creates both encodes, keyframes, contact sheet and media QA after all frames exist. Existing audio MP3s let `audio_build.py` rebuild the mix without a key or network requests. New generations require the original project's authorized `.env`.

From portable receipts, first run Blender on the packed scene with `--python unpack_textures.py`; this extracts original packed bytes, including `reference-design-master.png`, into `textures/`. The scene builder uses that local reference if the original project path is unavailable. Then regenerate SVG exports and rebuild as above. No plugin installation is needed to play the MP4; the plugin's source-validation results are included.

## Limits and honest QA

This is an illustrated **2.5D cut-paper film in Blender**, with textured planes, articulated transform rigs, genuine curve ropes and an orthographic camera. It is not a volumetric character film, a CFD sea, a cloth kite, a rope solver, or a lip-sync performance. The distant sea is painted, so no simulated hull displacement is claimed. The analytical measurements establish staged projected clearance and endpoint/contact consistency; they do not establish real marine safety. The source reference is richer in surface texture than the clean vector people and ferry. The carp matte and cut-paper edges retain small stylized simplifications. Those differences are disclosed rather than graded as a pixel-exact reconstruction.

Visual self-review inspected samples before full render and decoded delivered frames afterward. `svg-validation.json`, `alpha-review.json`, `scene-qa.json`, `media-qa.json`, audio provenance and a clean archive manifest are the review receipts. No Git commit, push, public hosting or Space publication was performed in this child work.

