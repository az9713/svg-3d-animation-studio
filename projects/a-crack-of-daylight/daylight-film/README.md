# A Crack of Daylight

A jewel beetle gets out from under an overturned jar. Flushed with success, it takes flight and hits the same jar from the outside. One chamber score, one repeated glass note and six footsteps carry the joke through a single 15-second shot.

## Watch and edit

Play `A-Crack-of-Daylight.mp4` with sound. The picture is 1280 × 720 at 24 frames per second. The stereo mix is 48 kHz. The approved keyframes are on the project Page beside the film.

Open `A Crack of Daylight.blend` in Blender 5.3. The scene named **A Crack of Daylight** contains the camera, rig, lights, props and shot markers. Scrub frames 40, 196 and 286 to see the two glass strikes and the escape. Select **Master • picture and stereo mix** to play the picture with its packed soundtrack in the Sequencer. Its output settings are H.264 and AAC. Enable scene audio and allow the viewport to cache on slower hardware.

## How the shot was made

The supplied SVG defines the outline and branching veins of the beech leaf. Its alpha silhouette supplies cross-sections for a curved Blender mesh. GPT Image supplied the forest and soil artwork. Crops of the approved look-development image provided leaf and shell texture detail. The beetle, jar, mushrooms, bank and walking surface are modeled geometry. The camera orbits eight degrees as the mushrooms grow. It holds still for both impacts and the walk-off. Codex authored the scene construction, choreography, checks, mix and assembly. ElevenLabs supplied the instrumental score, buzz, glass, leaf footsteps and forest ambience. The mix adds digitally synthesized squeaks and a short release pop. FFmpeg encodes the delivery copy.

## Rebuild from the companion materials

Extract the build materials into one folder. Prepared images, SVG data, sound stems and the mixed WAV are included. With the stems present, mixing works offline. Blender 5.3 supplies its own Python. The following commands run from the extracted materials folder with Blender, Python and FFmpeg on the executable path.

```powershell
blender -b --factory-startup --python-exit-code 13 -P build.py
blender -b --factory-startup "A Crack of Daylight.blend" --python-exit-code 13 -P render_film.py
python encode.py
```

The rendering script resumes an interrupted render at the first missing frame. Use a new output folder or move the previous frames aside whenever changing picture content. The supplied packed Blender file also opens independently of these scripts. OptiX was used for the published render. On other hardware choose an available Cycles device and denoiser.

To remix, install NumPy, SciPy and Requests, then run `python audio_build.py`. To encode, install Pillow. For the decode and browser test, install NumPy, SciPy, Pillow, opencv-python and Playwright. Set `CHROME_PATH` to a local Chromium or Chrome executable. Run `python verify_film.py` with FFmpeg and ffprobe available.

## Development record

The first lighting pass made the near wall hard to read and placed too much moss around the feet. The next pass softened the reflection and lowered the groundcover. A mesh test then exposed foot contacts and a drop at the leaf tip. The exit gained a soil bank and world-position foot plants. A final adjustment lifted the hind feet during takeoff. The two impact poses use the same jar mesh in a continuous camera shot. The final score ducks at each strike.

During picture review, the golden background stayed bright through the overnight beat. The finished pass lowers the woodland illumination and cools all four lamps on the same cue, then brings back the warm light as the rim rises. Frames 71–162 were rendered again for this change.

`geometry-check.json` records the eighth-frame wall and base-plane test. `mesh-check.json` records half-frame triangle intersections of 90 beetle meshes against the jar, soil, leaf, stem and six mushroom meshes. The tests sample staged motion. Mushroom growth is condensed in time and the jar rotates about a constrained pivot. These tests do not certify biological growth rates, joint self-contact or unsampled instants. `audio/*.json` contains the sound-generation requests, file digests and mix cue sheet.
