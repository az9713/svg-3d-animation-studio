# Rebuilding either short

Use the film folder name as SLUG in the commands below. Run them from the parent folder containing tools and the film. Blender 5.3, FFmpeg and ffprobe must be on PATH. The editable Blender file and the cached mix are sufficient for offline rendering and encoding.

Use the tested `--factory-startup -b` order below to rebuild with clean startup settings. Two CPU threads keep local verification bounded while other films are being worked on.

1. Render the saved scene.

       blender --factory-startup -b SLUG/scene.blend -t 2 -o //frames/frame- -F JPEG -a

2. Install the Python dependencies used for the build and verification.

       python -m pip install pillow numpy scipy requests python-dotenv playwright svgpathtools zstandard

3. Encode the MP4 using the saved stereo mix and test its playback. Browser checks use an installed Chrome.

       python tools/finish.py SLUG encode inspect

4. To rebuild the geometry from vectors, export the design and refresh the curve handles. After editing design.svg, the following command reads that exact file and preserves the edit. Omit --from-svg only to regenerate the original drawn sheet.

       python tools/vectors.py tools/check_svg_budget.py SLUG --from-svg
       blender --factory-startup -b -t 2 --python-exit-code 1 --python tools/build.py -- SLUG

5. Reopen the scene to check selected physical constraints, exercise a material edit and render a second angle.

       blender --factory-startup -b SLUG/scene.blend -t 2 --python-exit-code 1 --python tools/check_scene.py
       blender --factory-startup -b SLUG/scene.blend -t 2 --python-exit-code 1 --python tools/second_angle.py

The score and foley stems are cached. To remix them, use the mix function in tools/sound.py with the single film slug. Generating uncached stems requires an authorized ElevenLabs credential. The archive contains no credential.

## Tools and source references

- The OpenAI SVG & 3D Design skill guided construction, editable geometry, second-angle review and vector size checks. Its budget validator is included. [Official guide](https://learn.chatgpt.com/guides/svg-3d-design)
- Blender 5.3 EEVEE renders the 3D geometry and camera. [Blender documentation](https://docs.blender.org/manual/en/latest/)
- ElevenLabs generated the film-specific instrumental music and sound effects. [Music](https://elevenlabs.io/docs/api-reference/music/compose) and [sound effects](https://elevenlabs.io/docs/api-reference/text-to-sound-effects/convert)
- FFmpeg encodes H.264 and stereo AAC and independently decodes both. [FFmpeg documentation](https://ffmpeg.org/documentation.html)
- Playwright drives Chrome for the SVG raster exports and end-to-end playback. [Playwright for Python](https://playwright.dev/python/)
