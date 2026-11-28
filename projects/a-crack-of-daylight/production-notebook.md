# A Crack of Daylight · finished film

[A Crack of Daylight — 15-second film with sound](daylight-film/A-Crack-of-Daylight.mp4)

15 seconds · 1280 × 720 · 24 fps · stereo. Play with sound. The score leaves room for the same little glass note to land twice.

![Twelve frames from the finished film](daylight-film/Film-contact-sheet.jpg)

## Picture and sound

The camera holds on the first collision, moves through an eight-degree arc while the inkcaps lift the rim, and settles before the beetle crawls out. Both flights use the same patch of glass. The ending gives the beetle a pause to fold its wings and walk away.

The beech leaf comes from an editable SVG. The beetle, mushrooms, glass and soil bank are Blender geometry. GPT Image supplied forest artwork. ElevenLabs supplied the instrumental score and the recordings used for the glass, wings, footsteps and woodland ambience. The mix adds friction squeaks and a short pop.

## Sources and production receipts

[Final Blender project with packed picture assets and score](daylight-film/Daylight-Blender.zip)

[Build materials with standalone SVG regeneration and audio stems](daylight-film/Daylight-build-materials.zip)

[Development record, audio cues and verification receipts](daylight-film/Daylight-production-receipts.zip)

The first mesh check found foot clipping and a drop at the leaf tip. The revised shot uses planted feet, more clearance during takeoff and a soil bank beneath the leaf. Half-frame tests checked 90 beetle meshes against ten scene meshes and found zero intersections. These are sampled checks of keyframed motion.

The delivered MP4 decoded all 360 frames and completed an unmuted Chrome playback with zero dropped frames. The glass transients peak within 6 milliseconds of their target picture frames. An independent extraction rebuilt the SVG outline, reproduced the stereo master byte for byte, and rendered three test frames.

## Approved visual development

Two proposed keyframes from the 15-second comedy. The same patch of glass plays both parts. It is the door the beetle crawls under and the wall it flies into.

![Both keyframes side by side](daylight-keyframes/keyframe-pair.jpg)

# The way out

![The beetle emerges under the raised glass](daylight-keyframes/01-the-gap.png)

**Around 8 seconds.** Three ivory inkcaps wedge up the lip of the jar. The beetle flattens its emerald wing cases and crawls right, reaching the red leaf with its front feet while its back is still under the rim. Hold long enough to see daylight beneath the glass.

# The second bonk

![The beetle hits the same jar from outside](daylight-keyframes/02-the-second-bonk.png)

**Around 12 seconds.** The beetle has turned on the leaf and launched back to the left. Its face meets the outside wall. The open wings and legs keep going for a beat. Use the same glass note as the opening collision inside the jar.

**The cut owes us one more beat.** The beetle drops upright onto the leaf. Hold in silence. It folds its wings with great care and walks right, out of frame. The walk gets the last laugh.

**Continuity for the film.** Keep the camera at moss height, the jar on the left and the V-notched leaf on the right. Keep the beetle’s gold-edged green wing cases and thin amber flight wings. The light comes from the upper right.

# Physics and continuity checks for production

The two illustrations establish the look and the joke. The motion will be built in one scaled Blender scene using one beetle rig, one hollow jar and a fixed camera. These are proposed acceptance checks for the animation. Physical validation starts with the 3D blocking pass.

**Jar and escape.** Model the inner glass, outer glass and rounded rim at their actual thickness. The beetle starts inside. Its only exit is the opening below the rim. Check the swept volume of its folded body, head, legs and antennae through the entire crawl. The ground, leaf and glass can support or deflect a body part at contact.

**Weight and support.** Choose a jar mass, ground supports, an actual pivot and an opening that clears the beetle. Calculate the gravitational turning moment about that pivot and the force needed at the mushroom caps. The stills establish neither the load nor the caps’ capacity. If that mechanism cannot be supported, the proposed alternative is to rest the jar on a stone and have the growing caps lift a leaf that blocks the gap. That staging change needs review.

**Takeoff and impacts.** Pin each supporting foot to its contact point while planted. Show the turn on the leaf and the takeoff back toward the jar. Find the first time of contact of each relevant moving part, allowing a flexible antenna to bend before the hard head meets the wall. At the opening impact the beetle stays inside. At the second it stays outside. Synchronize each glass note to hard contact. Carry the motion through recoil, gravity, landing and folding the wings.

**Continuous motion.** Preserve position and orientation across contact and when switching between authored motion and simulation. An impact can change velocity sharply. Keep time running forward, with continuous acceleration into and out of the overnight time-lapse. Bake the approved motion and render each numbered frame from that single timeline.

**Pass or fail.** Test the final posed surfaces, including moving wing covers and thin appendages. Use swept collision tests or bounds on relative travel and rotation to clear the intervals between output frames. Subdivide or flag unresolved intervals. Calibrate contact tolerance against model scale, actual glass thickness and a pixel in the closest shot. Record maximum penetration, offending parts and time, planted-foot slip, wall side at each impact and unintended pose jumps. Inspect the contact shots in an unblurred side view and the finished camera view. Verify 360 ordered frames for a 15-second film at 24 fps and review the encoded film with sound. A failed or unresolved check holds the shot for correction.

Blender exposes substeps, solver iterations and simulation baking. Those improve stability and repeatability. The geometry and continuity checks above supply the separate acceptance test. [Blender rigid-body world](https://docs.blender.org/manual/en/latest/physics/rigid_body/world.html) · [Baking physics simulations](https://docs.blender.org/manual/en/latest/physics/baking.html)
