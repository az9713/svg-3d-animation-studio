# A Crack of Daylight

A jewel beetle beats the jar that trapped it, takes a victory flight, and hits the same jar from outside.

[Watch the film with sound](https://az9713.github.io/svg-3d-animation-studio/projects/a-crack-of-daylight/) · [Download the final MP4](daylight-film/A-Crack-of-Daylight.mp4) · [Open the editable Blender project](daylight-film/Daylight-Blender.zip)

![Approved story artwork](daylight-keyframes/02-the-second-bonk.png)

## Read the film against the plan

1. Read the [timed shooting script](concept-script.md). The two impacts are the setup and payoff. Check whether six small footsteps carry the final joke without dialogue.
2. Compare the [two approved keyframes](daylight-keyframes/keyframe-pair.jpg) with the [twelve frames from the film](daylight-film/Film-contact-sheet.jpg). Track the same jar lip, inkcaps and notched red leaf through both views.
3. Scrub frames 40, 196 and 286 in Blender. Compare the first impact, exit and second impact. The eight-degree orbit belongs to the mushroom growth. Holding the camera at both collisions lets the audience recognize the glass.
4. Read the [production notebook](production-notebook.md) and [build notes](daylight-film/README.md). Follow the foot clipping, soil bank, brighter-than-intended night and the pickup that restored the dawn cue. The [draft mesh test](daylight-film/draft-mesh-check.json) and [finished mesh test](daylight-film/mesh-check.json) record the change.

The [leaf SVG](daylight-film/leaf.svg) supplies the outline for the curved walking surface. The [beetle rig](daylight-film/beetle.py) and [motion script](daylight-film/motion.py) control the action. The [audio cue sheet](daylight-film/audio/cues.json) identifies the stems and timing. [Download the build materials and sound stems](daylight-film/Daylight-build-materials.zip).

## Source and evidence

The original [visual brief and image prompt](briefs.json), [concept artwork](references/crack-of-daylight.png), [layered SVG study](vector/crack-of-daylight.svg) and [raster preview](previews/crack-of-daylight.png) show how the design developed before animation. The study began with the [ChatGPT Learn SVG and 3D Design demos](https://learn.chatgpt.com/guides/svg-3d-design).

Open the packed scene in Blender 5.3 to edit the performance. Choose the Master scene for synchronized picture and sound. The film is 15 seconds at 1280 × 720, 24 fps, with 48 kHz stereo. Open a working copy before running the production scripts, which write to the project folders.

[Download production receipts](daylight-film/Daylight-production-receipts.zip) · [Read the playback measurements](daylight-film/playback-check.json) · [Browse the complete inventory](production-inventory.json) · [Download all saved frame sequences, pickups and render logs](https://github.com/az9713/svg-3d-animation-studio/releases/download/daylight-and-borrowed-minute/a-crack-of-daylight-render-archive.zip).

Extract the render archive into this project folder to restore the recorded paths. The inventory lists each production file’s location, size and SHA-256. A second hash identifies the original where a public copy removes a workstation path or private Page link. The historical production receipts describe the original delivery files. The finished MP4 is byte-identical to that delivery.

The [public-copy checks](public-copy-check.json) record the scene-open tests, decoded-frame comparisons and final movie digest. From the repository root, run `python tools/verify_story_films.py` to verify the checked-in production files. Add `--archive-dir PATH_TO_DOWNLOADS` to verify both frame archives and every member.
