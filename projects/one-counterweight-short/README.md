# One Counterweight Short

The captain wants to ring the harbor bell. It is one head too high. Three small penguins march away from the pivot until the captain rings it with the top of its head.

| Time | Action and sound |
| --- | --- |
| 0–2 s | The captain raises a flipper toward the bell. It cannot reach. |
| 2–7 s | Three chicks take turns moving toward the left tip of the plank. Each set of footsteps has eight landings. The first two chicks cannot lift the captain alone. |
| 7–9 s | The third chick supplies enough leverage. The plank creaks as the captain rises and hits the clapper at frame 204. |
| 9–12 s | The bell rings. The captain blinks and all four spread their flippers. |

## Building the picture

The penguins are painted wooden figures. The SVG supplies the shape of the cream apron, the scarf, the collar and the chest star. Blender tessellates the SVG contours and bends the resulting relief over each convex belly. The three chicks retain their distinct scarf colors and the same mesh hierarchies throughout. The sky, mountains, inlet, timber and signal mast are independent geometry.

The first proofs exposed paint intersecting the captain's belly and a bell cue about a second late. The next pass conformed the badge to the rounded body, added an upward glance and reach, and moved the bell cue to contact. A half-frame check caught an interval between steps when both feet were clear of the board. The last gait includes a short interval with both feet planted.

## Why the seesaw moves

Each chick has one relative mass unit and the captain has 3.02. The model sums mass times distance from the axle, integrates angular acceleration with damping in eight substeps per frame, and stops the plank at 9.65 degrees in either direction. The deck parents every planted foot. motion.json records the angle across all 288 frames and the bell-contact cue. The closing bell oscillation is authored.

## Rebuild or inspect

Extract the complete ZIP and keep the tools and one-counterweight-short folders side by side. Open scene.blend directly in Blender 5.3. Compare the reach at frame 39, the third chick at frame 162 and the ring at frame 204. The audio folder holds the original ElevenLabs comic score, wooden footfalls, creak, bell, generation prompts and stereo mix. tools/REBUILD.md explains offline rendering.

## Verification

scene-checks.json measures foot support and board angle at 575 integer and half-frame samples, and crown-to-clapper separation at the ring. playback.json records full decoding, source-frame comparison and unmuted browser playback. second-angle.jpg shows the same assembly from a second camera position.

## Downloads

- [Editable scene, SVG, audio stems, scripts and proof iterations](downloads/one-counterweight-short-source.zip)
- [All 288 original Blender frames and SHA-256 manifest](downloads/one-counterweight-short-render-archive.zip)
- [Playback and source verification](delivery.json)
