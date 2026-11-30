# The Hollow Year — editable production

Open **The Hollow Year.blend** in Blender 5.3 and play the timeline from frame 1. The scene contains the woodland, one animated camera, the robin’s flight rig, and a packed copy of the stereo mix. The adjacent WAV is the editable mix master. The SVG & 3D Design 0.1.2 workflow used the woodland comparison in [OpenAI’s guide](https://learn.chatgpt.com/guides/svg-3d-design) as its visual reference.

## Where to edit

| Asset | What it controls |
| --- | --- |
| `source/botanical-plates.svg` | Five vector outlines for the plants and feathers. The builder reads the SVG vertices into the 3D meshes. |
| `source/build.py`, `life.py`, `understory.py` | Terrain, water, vegetation, stump, and animal geometry and materials. |
| `source/weather.py`, `photography.py` | Camera arc, changing light, precipitation, and the frost advancing across the pool. |
| `source/flight.py` | The robin’s crouch, push-off, wing motion, and trajectory past the oak. |
| `source/sound.py` | Synthesized stereo score, ambience, calls, and wingbeats. |

## Rebuild

Use a fresh working copy of this folder. The build writes the Blender file and WAV in place. The renderer resumes existing frames, so start with an empty frame directory following an edit. The original render used Blender 5.3 with Cycles and OptiX. For a different GPU, choose a supported Cycles device and denoiser. Encoding and checks use Python, NumPy, SciPy, Pillow, FFmpeg, ffprobe, Playwright and Microsoft Edge.

```powershell
New-Item -ItemType Directory -Force proofs
python source/sound.py
blender --factory-startup -b --python-exit-code 1 -P source/assemble.py
blender --factory-startup -b "The Hollow Year.blend" --python-exit-code 1 -P source/check_scene.py
blender --factory-startup -b "The Hollow Year.blend" --python-exit-code 1 -P source/check_flight.py
blender --factory-startup -b "The Hollow Year.blend" --python-exit-code 1 -P source/render.py
python source/finish.py
```

The render produces 384 JPEG frames. The final command encodes the 16-second MP4 with audio, decodes the film for continuity checks, plays it through Edge, and extracts the proof images. For a short four-frame preview, append `-- proof` to the render command.

[Change log](CHANGELOG.md) · [Film verification](verification.json) · [Public native comparison](proofs/native-equivalence.json) · [Publication checks](proofs/publication.json)

The film verification records the original production scene hash. The public native comparison records both original and public hashes because the public Blender file has had a workstation path removed. The archive inventory records the SHA-256 of each distributed file except the inventory itself.
