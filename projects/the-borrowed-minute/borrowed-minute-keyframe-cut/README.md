# The Borrowed Minute

A fifteen-second short. A clockwork cuckoo calls the first half of noon. A chick calls it “Mama?” and eventually supplies the missing second note.

## What changed

The previous version rebuilt the characters as separate Blender geometry. It kept the timing but changed the silhouette, the carved feathers, the clock interior and the chick. This cut uses the three approved PNGs directly. A fourth preparatory still provides the unhatched egg and the adult facing the opening. The extra still was made with GPT Image before the local-only animation decision. All moving pictures in this revision were produced on the workstation.

## How the performance is made

The named polygons in puppet-masks.svg outline the adult head in both directions, the carriage, the chick and the shell. OpenCV refines the edges. The upper and lower shell have separate layers. Matching vertices along the jagged edge keep the moving cap in one piece as it turns. The front rim covers the lower body as the chick emerges. The photographed eye from the first approved frame gives the chick an open-eyed expression before the embrace. Local image deformations animate its eyelids, beak, wing and head. The source is 2.5D.

The edit uses a close-up of the hatch across the cuckoo's change of direction. A second cut carries the chick from reaching over the shell to contact with the wooden breast. These editing decisions preserve both approved viewpoints. The film shows the beginning and end of that move. The entire step over the shell and a continuous three-dimensional swivel are elided.

The three approved poses land on frames 131, 199 and 351, counting the first frame as 1. The soundtrack uses the existing stereo master, including the ElevenLabs score, chick dialogue and workshop effects. The two pitched calls, tick accents and mix are inherited from the previous version. The local renderer and FFmpeg produce the exported MP4. The Blender Video Sequence Editor provides the editable picture and sound timeline.

## Open and rebuild

Extract **Keyframe-art.zip** and **Keyframe-edit.zip** into the same empty directory. The art archive creates the art subdirectory. Open **The Borrowed Minute - keyframe cut.blend** with Blender 5.3. The edit bundle includes picture.mp4 and audio/mix.wav for immediate playback. Each named shot has an independent trim. The three one-frame upper strips reference the approved PNGs.

To edit character movement, adjust the SVG outlines and animate.py, articulation.py or closeup.py. To change the audio, replace or remix the 48 kHz stereo master. The original production's audio stems and generation receipts remain with the superseded version in the Space.

Use Python 3.13 with NumPy, opencv-python, SciPy, scikit-image, Pillow and Playwright. Install FFmpeg and ffprobe on PATH. The browser test expects Chrome on Windows or a Playwright Chromium installation. CHROME_PATH can point to another Chrome executable. No generation account is needed.

```powershell
python animate.py
python fidelity.py
python verify.py
```

After regenerating the picture, reopen the supplied Blender timeline. To recreate the timeline, run Blender in background mode with --factory-startup --offline-mode --python-exit-code 1 --python timeline.py. To sample a saved timeline, open its .blend in background mode and pass --python check_timeline.py.

## Receipts

The comparison pairs the approved PNGs with frames decoded from the final H.264. The source PNG digests, grayscale structural similarity and RGB peak signal-to-noise ratio are in fidelity.json. playback-check.json records a complete decode, presentation timestamps, stereo correlation, note frequencies and unmuted browser playback. The contact sheet shows the actual export. These checks verify the anchors, timing and media. Artistic judgment of the transitions remains separate.

