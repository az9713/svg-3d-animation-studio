# Five-film screening and development record

All five films run for sixteen seconds at 24 frames per second. The early reviews documented in [Screening notes](Screening-notes.md) explain why the camera, the characters’ poses, or the physical contact changed. The `review-images/` directory contains the roughs, the proof sheet, the ocean reveal, the sleeve check, and a five-film programme made from decoded movie frames.

## From a concept painting to a Blender scene

Lantern Shoal and An Ocean Downstairs began with paintings from an earlier five-concept study. Each project’s `concept/` directory preserves its individual art prompt, painting, SVG style study, and raster preview. The `story.json` in each project folder contains the corresponding original script. The scene builder and production journal show how the painting was used in the film. The other three projects developed their art in the production folders. Their SVGs, art or geometry builders, and journals identify the actual inputs.

The plate builder masks subjects on a 768 × 512 study, fills the background beneath the masks, traces colour shapes with VTracer, and emits separate SVG groups. The finishing script simplifies contours and fits local lighting. The concept inventory records the six visual assets’ hashes. [Concept inventory](concept-inventory.json)

## Recreate the review workspace

Start in a cloned repository. Use a new directory outside it so that reviews and renders can write fresh outputs. The assembly script copies the film project folders and places checks in the layout used by the original screening tools. The GitHub Releases frame archives can be extracted into the corresponding working project when a render operation needs intermediate frames. For the two concept studies alone, append `--concept-only` to the first command.

```sh
python production/five-film-screening/assemble_workspace.py ../five-film-review
cd ../five-film-review/film-atlas/five-films
python -m pip install opencv-python numpy pillow playwright
python -m playwright install chromium
python studio_review.py lantern-shoal
python make_posters.py
python screening_room.py
```

The independent review requires FFmpeg and ffprobe on the command path. It fully decodes the movie and its stereo audio, measures duration and dimensions, waits for browser playback to end, and checks the receipts ZIP. Windows installations can use Chrome. On other systems the bundled Playwright Chromium must support H.264/AAC. The contact sheets use installed Windows fonts when available and Pillow’s default font elsewhere.

To locate the three submitted key poses in the 384 decoded frames, invoke `keyframe_review.py` with the film slug followed by its three keyframe filenames in story order. The tool reports one-based frame numbers and mean RGB error at 160 × 90. The error measures similarity after compression. The `make_posters.py` script selects one named frame per film.

To rebuild an editable source ZIP, use `source_edition.py FILM-SLUG "Scene Name.blend"` in that working directory. The required native scene filename is in the film’s production journal. Run `verify_sources.py` after rebuilding all five ZIPs in this public edition. `inspect_scene.py` runs inside Blender and checks packed/external dependencies. `render_sleeve_revision.py` runs inside the revised A Chance of Fingers scene and produces the 238-frame hand-and-sleeve revision. Its output directory is under `screening/chance-of-fingers/`.

The original journaled gallery layout is retained as `screening-room.html.template`; workspace assembly restores it to `index.html`. The shared scripts publish portable paths, select available fonts, and use a workspace-local cache for intermediate concept plates.

## Rebuild the two SVG studies

From the assembled `film-atlas` directory, run the following. The scripts write in the assembled copy. The finished SVGs stay editable by group and path. Tracer and OpenCV versions can change fitted contours.

```sh
python -m pip install opencv-python numpy vtracer
python build_plates.py lantern-shoal ocean-downstairs
python finish_plates.py
```

## Historical evidence

The gallery check records five 1280 × 720 videos with playback controls and 30 working local download links. The historical attachment ledger preserves production SHA-256 digests for the original deliveries. A public source package may have a different digest after privacy edits. Use each project's `artifact-inventory.json` for its published files. [Original gallery check](historical-gallery-check.json) · [Original delivery hashes](historical-delivery-hashes.json)

