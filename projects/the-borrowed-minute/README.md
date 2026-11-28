# The Borrowed Minute

A wooden cuckoo stops halfway through its noon call when a newborn calls it “Mama?” Listen for who sings the missing note.

[Watch the film with sound](https://az9713.github.io/svg-3d-animation-studio/projects/the-borrowed-minute/) · [Download the final MP4](borrowed-minute-blender-final/The-Borrowed-Minute.mp4) · [Open the editable Blender project](borrowed-minute-blender-final/Editable-Blender-film.zip)

![Approved story artwork](borrowed-minute-review/03-the-answer.png)

## Read the film against the plan

| Stage | Watch or read | What to judge |
| --- | --- | --- |
| Script and visual target | [Original pitch](concept-script.md), [revised timed script with three approved keyframes](borrowed-minute-review/script.md), [image prompts](borrowed-minute-review/image-prompts.md) | The chick asks a question. Does the glance at the empty hatch register before the wooden wing answers? |
| First Blender reconstruction | [First cut](borrowed-minute-film/The-Borrowed-Minute.mp4) and [construction notes](borrowed-minute-film/README.md) | The action was staged in 3D, but the birds and cabinet drifted from the approved designs. |
| Cut animated from the artwork | [Second cut](borrowed-minute-keyframe-cut/The-Borrowed-Minute.mp4) and [frame comparisons](borrowed-minute-keyframe-cut/Approved-and-delivered.jpg) | Compare the carved feathers and chick’s face directly with the art, then watch the limits of the cutout motion at the shell rim. |
| Approved Blender proof | [Two-second side-by-side](borrowed-minute-blender-proof/Rim-and-wing-review.mp4) and [proof notes](borrowed-minute-blender-proof/Review-notes.md) | Watch the toes cross the broken rim, the landing, and the hinge bringing the wing around the chick. |
| Final performance | [Twelve beats](borrowed-minute-blender-final/Film-contact-sheet.jpg), [breast down comparison](borrowed-minute-blender-final/Breast-down-comparison.jpg), [room-facing dial](borrowed-minute-blender-final/checks/Exterior-dial.png) | At 5.42 s the toe explains the click. Two ticks give the cuckoo time to look back. At 10.46 s the chick is clear of the rim. Its quiet coo completes noon. |

The [production notebook](production-notebook.md) preserves the project reviews. The [production record](borrowed-minute-blender-final/Production-record.md) connects those decisions to the Blender changes. Inspect the [SVG carving](borrowed-minute-blender-proof/carving.svg), [full-film build](borrowed-minute-blender-final/build.py), [down groom](borrowed-minute-blender-final/plumage.py), [audio stems and mix code](borrowed-minute-film/sound.py) and [final cue sheet](borrowed-minute-blender-final/audio/cues.json).

## Source and evidence

The original [visual brief and image prompt](briefs.json), [concept artwork](references/borrowed-minute.png), [layered SVG study](vector/borrowed-minute.svg) and [raster preview](previews/borrowed-minute.png) show how the design developed before animation. The study began with the [ChatGPT Learn SVG and 3D Design demos](https://learn.chatgpt.com/guides/svg-3d-design).

Open the packed scene in Blender 5.3 to edit the performance. Choose the Master scene for synchronized picture and sound. The film is 15 seconds at 1280 × 720, 24 fps, with 48 kHz stereo. Open a working copy before running the production scripts, which write to the project folders.

To recreate the final scene, start Blender with the approved proof loaded, then apply the final build script. From this project folder, with Blender, Python and FFmpeg on your path, run the following in a working copy. The original Cycles render used OptiX. On other hardware, select a supported Cycles device and denoiser in the render script.

```powershell
blender -b "borrowed-minute-blender-proof/Rim and wing.blend" --python-exit-code 1 -P borrowed-minute-blender-final/build.py
blender -b "borrowed-minute-blender-final/The Borrowed Minute.blend" -S "The Borrowed Minute - full performance" --python-exit-code 1 -P borrowed-minute-blender-final/render.py
python borrowed-minute-blender-final/encode.py
```

[Download production receipts](borrowed-minute-blender-final/Film-receipts.zip) · [Read the playback measurements](borrowed-minute-blender-final/playback-check.json) · [Browse the complete inventory](production-inventory.json) · [Download all saved frame sequences, pickups and render logs](https://github.com/az9713/svg-3d-animation-studio/releases/download/daylight-and-borrowed-minute/the-borrowed-minute-render-archive.zip).

Extract the render archive into this project folder to restore the recorded paths. The inventory lists each production file’s location, size and SHA-256. A second hash identifies the original where a public copy removes a workstation path or private Page link. The historical production receipts describe the original delivery files. The finished MP4 is byte-identical to that delivery.

The [public-copy checks](public-copy-check.json) record the scene-open tests, decoded-frame comparisons and final movie digest. From the repository root, run `python tools/verify_story_films.py` to verify the checked-in production files. Add `--archive-dir PATH_TO_DOWNLOADS` to verify both frame archives and every member.
