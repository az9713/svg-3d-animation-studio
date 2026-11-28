# The Borrowed Minute

A 15-second clockwork miniature. At noon a wooden cuckoo breaks off its call when a chick hatches beside its carriage. The chick asks “Mama?” The cuckoo looks through the empty hatch, turns back, and draws its wing around the chick. The chick supplies the missing note.

## Play or edit

Play **The-Borrowed-Minute.mp4** with sound. The release uses 1280 × 720 H.264 video at 24 fps and 48 kHz stereo AAC. The production notebook holds the finished film and the three approved visual references.

Open **The Borrowed Minute.blend** in Blender 5.3. Select the **Master - picture and stereo** scene to play the finished shot with the packed soundtrack. The **The Borrowed Minute** scene contains the animated miniature, the camera and timeline markers. Frame 164 is the question, 205 is the look through the hatch, and 326 starts the final note.

## How the shot was made

The outline of each carved flight feather and both clock hands comes from **patterns.svg**. The Blender builder reads those polygons, creates a raised spine on each feather, adds thickness to the hands and assigns the materials. The two birds, hinged wing, clock hands, door, gears, wheeled carriage, brake, egg and nest are animated or modeled Blender objects. The set uses a generated walnut workshop image and a generated cherrywood feather texture. The three approved keyframes established the composition, characters and story. The production model is a stylized interpretation of those references.

ElevenLabs generated the original instrumental score, the word “Mama?”, and separate carriage, shell and wooden-hinge recordings. The local mix places the ticks, brake accent and two pitched bird calls precisely against the picture. The score drops out around the question and the two ticks. The chick sings the lower note after the music falls silent. Codex authored the geometry, staging, sound mix, export and verification scripts.

## Rebuild

Extract the complete source ZIP into a new directory. The packed Blender file opens independently. All generated art and audio stems used by the builder are included. With the supplied stems, the following commands work offline using Blender 5.3, Python 3, FFmpeg and ffprobe on PATH.

```powershell
python sound.py
blender -b --factory-startup --python-exit-code 12 -P build.py
blender -b --factory-startup "The Borrowed Minute.blend" --python-exit-code 12 -P render.py
python encode.py
```

The mix script uses Requests, NumPy and SciPy. The encoder uses Pillow. Rebuild into an empty frames directory after an animation change. The renderer can resume an interrupted run. It uses OptiX when available and can fall back to CPU rendering. Creating new ElevenLabs recordings requires an authorized API key; the distributed source contains the recordings.

## Checks and production notes

The first camera proof buried the chick's reaching wings behind the eggshell. Raising the chick, turning its face toward the lens and changing the wing hinges made the gesture readable. Another pass placed the wooden wing too high across the face. The final version lowers the wing across the body and constrains the adult's bill against an ellipsoid matching the chick's head, leaving room for the down on its crown.

At the exit, the chick crouches, makes a short hop over the broken rim and bends at the ankles on landing. This replaced an early version in which the chick hung in the air while the wing unfolded. The closing move is a gentle camera push toward the two faces.

The carriage passes through a clearance slot under the fixed shelf. The two pieces of shell share the same rocking motion before hatching. The lid lifts, tips, and settles on the shelf. Half-frame triangle tests cover the chick and shell, the two birds, the adult wing and egg, egg and shelf, carriage and shelf, and the separated shell halves. These checks use the meshes listed in **check_contacts.py**. Decorative down, twig contact, every possible self-contact and instants between samples are outside that test.

Run **verify.py** after encoding for a full decode, frame-timestamp check, contact sheet, stereo-master comparison and unmuted Chrome playback. It uses OpenCV, NumPy, SciPy, Pillow and Playwright. Set CHROME_PATH if necessary. Set BM_SPEECH_MODEL to a local faster-whisper model directory for the optional dialogue recognition check.

The verification receipts accompany the film on its Page. **audio/cues.json** records cue timing. The other JSON files in **audio** record generation settings and digests of the stems.

