# Rebuild the current moth through the original local workflow

Blender5.3.0, 288 frames, 24 fps, 1280×720. No external generation service is required. The ElevenLabs mix is the existing cached audio/mix.wav and is packed in the native file.

1. Edit the cubic paths in r5_design.py, or edit the generated SVG paths in design.svg and parse their handles into curves.json using the same conversion. r5_design.py is the economical design definition, with source curves in wing-local metres. Running it generates design.svg, parses those exact SVG paths into curves.json and exports the actual960×640 design.png through Chrome. Python requires svgpathtools, Pillow and Playwright with Chrome available.
2. Run `python the-last-desk-lamp/r5_design.py` from the article-standard-r2 source root when changing the authored design definition.
3. Run Blender with `--factory-startup -b --python-exit-code 1 -t 2 --python tools/build.py -- the-last-desk-lamp`. The unchanged shared entrypoint tools/lamp.py executes film-local r3_model.py, which loads r5_model.py. Scene geometry, original room/lamp/book, acting, camera and packed audio are rebuilt together, then scene.blend is saved.
4. Native anatomy and fixed-length IK are edited in r5_model.py. r5_flat_ink.py supplies editable analytic flat printed rules directly on the real right-leaf material and decorates the original paper-shading step; it adds no raised ink geometry. Its silhouette, pigment and portrait wings consume curves.json parsed from the same SVG. The printable diagram has its traditional simplified engraved body; native torso/face/legs are fully modeled separately.
5. Run the supplied qa/r5/physical.py, then qa/r5/diagnose.py against the saved native for scoped575-time geometry checks and actual neutral-clay/source-camera diagnostics. Tests confer no artistic score. The original tools/check_scene.py remains supported and checks the retained packed mix, lamp mechanism, page anchors and sampled wing/shade separation.

qa/r5/source-edit-rebuild contains a separate concrete source recolor→SVG→curves→original build→native reopen test. It changes no production files. source-hashes.json records exact source/native bytes and snapshots.

The older top-level film.mp4 is r2d and is not the current moth. The current opening proof is qa/r5/opening-proof.mp4. Independent visual review remains required.
