# Actor manifest - One More Tap R4 candidate

**UNVERIFIED: independent visual form/style and motion review pending.** These are inventory and builder observations, not rubric scores or asset acceptance.

Native: ../One More Tap.blend. Entrypoint: ../scripts/build.py -> ../scripts/scene_qa.py. 1280 x 720, 24 fps, 384 frames, 16 seconds. Exactly two persistent model hierarchies: ADA MASTER and JO MASTER. Original SVG/native Blender/cached ElevenLabs workflow retained.

References inspected: article-art-direction/pelican.webp (right-hand carved collectible) and museum-gallery.webp. Applied purposeful contours, fitted joined parts, selective detail and coherent materials; did not copy the pelican subject.

## ADA - UNVERIFIED

What it depicts: an Art Deco silver-costumed tap dancer inviting her stagehand partner to share the bow.

Functional parts: shaped chin/jaw/cheek and nose bridge; swept locks and thick cut bob shell; fitted neckline and princess seams; bound hip chevron; fluted skirt, stitched flutes and sewn pearl hem; modeled palm, thumb and four fingers; wrist cuff; shaped shoe upper, heel, stitched vamp and metal tap plate. The same parts persist across cuts.

Geometry-only renders: [working face](actors-r4-final/ada-clay-face.png), [three-quarter](actors-r4-final/ada-clay-three-quarter.png), [bodice joins](actors-r4-final/ada-clay-join-detail.png), [glove/cuff](actors-r4-final/ada-clay-hand-detail.png).

Builder observation for independent assessment: silhouette and garment joins should identify a dressed performer; glove and shoe construction explain gesturing and tapping. A neutral clay override removes color, materials and procedural bump.

## JO - UNVERIFIED

What it depicts: a blue-clad theatre stagehand carrying the same silver-headed ash-handled hammer throughout.

Functional parts: broader shaped jaw and torso; thick rear bob and side locks; contoured cap, band and visor; fitted shirt, collar, bib, buttoned straps, waistband, buckle and patch-pocket lip; fingers/thumb/cuffs; shaped shoe uppers, heels and plates; a modeled belt loop carrying the existing hammer during the climb. The hammer is stowed and retrieved by the same hand before the bow.

Geometry-only renders: [working face](actors-r4-final/jo-clay-face.png), [three-quarter](actors-r4-final/jo-clay-three-quarter.png), [collar/bib/pocket joins](actors-r4-final/jo-clay-join-detail.png), [hammer grip/cuff](actors-r4-final/jo-clay-hand-detail.png).

Builder observation for independent assessment: cap/bib/pocket/straps should distinguish a worker through geometry alone; the close-up must make the hand/hammer attachment legible.

## Actual motion evidence

Fresh film-camera stills in actors-r4-final: frames 154, 254, 280, 299, 318, 326, 338 and 356. Consecutive native proof: [exit-native-cpu-r4-48f.mp4](exit-native-cpu-r4-48f.mp4), every frame 300-347 at 24 fps, exactly 2.000 s, with the matching cached ElevenLabs mix excerpt starting at 12.458333 s. The original [37-frame interim](exit-native-cpu-r4.mp4) is preserved. Reused frames 300-326 have matching canonical evaluated geometry/material/light/camera signatures and exact world matrices; changed frames 327-347 are freshly rendered after the leg repair; see exit-render-state-equivalence-r4.json. Individual frames remain in exit-proof-r4. This partial CPU proof is not the final sixteen-second film.

R4 separates toe withdrawal, lift, insertion, deck clearance, lateral transfer and turn. One or more actual floor/rung/deck support patches exist at every one of 194 sampled half frames (248-344.5). A palm supports the deck transfer. Fingertips lightly brace the ladder with a measured contact band; this is not a claim that the hand wraps around the rail. The torso has separate smooth ascent keys. Jo stays closer to the ladder in depth to shorten the exit step. Shared bow peaks at 356 and returns at 368; pressure squeak remains at 370.

## Mechanical receipts

- contact-audit-r4.json: all 225 actor mesh/curve parts checked against the fixed deck, hinged lid and fixed ladder. Zero unapproved sampled intersections. No hand/rail penetration exemption is permitted. The separate signed-distance rail audit covers the actual brace surfaces. Hammer/head tests include all 40 head descendants, including the new rear bob, across half frames of the film: zero intersections. ADA pearl hem clears the deck by about 0.102 m at deepest crouch.
- motion-r4.json versus motion-r3-known-bad.json: identical 5 m/s shoe discontinuity guard, sampled at 1/48 s. This is a guard, not a biomechanical approval. R3: 17.7281 m/s, fails. R4: 4.6233 m/s = 0.096319 m per half frame. Body-root maximum: 7.0595 -> 2.3348 m/s. R4 inferred leg segments remain 0.600000 m.
- audio-contact-audit-r4.json: all twenty shoe/hammer event times unchanged; maximum evaluated contact error below 0.00000004 m. Existing applause 10.5-15.5 s covers the bow; 15.35 s squeak follows return. No regeneration or cue retiming needed.

## Preserved failures and limits

R3 source/native/evidence snapshot: snapshots/r3-before-motion-r4 with SHA256.json. The native/37-frame interim and former broad grip report are preserved in snapshots/r4-frozen-interim with SHA256.json. R3 tangency failure: scene-qa-r3-contact-tangency-failure.*. R4 failures: contact-audit-r4-first-failure.* through contact-audit-r4-fifth-failure.*.

Authored half-frame surface audit, not a dynamic balance/centre-of-mass simulation or continuous collision proof. Whole-body self-contact, hand/hammer volumetric fit, and finer in-between times remain unverified. The closing crossing step has a separate rear support view and targeted opposite-leg surface audit. It is not a general whole-body self-contact certificate. Actual consecutive frames require independent visual review. No final full-film render has been made from R4.

CPU Cycles evidence uses three threads and low samples. Geometry views use one neutral clay override. Requested generation API calls: zero. Remote-render cost: $0.00. One unrelated installed Blender addon attempted an account-balance GET and logged HTTP 400 in audio-contact-audit-r4.log; subsequent reads use factory-startup to suppress addons. These scripts read no credentials or environment files.

## Explicit brace repair and independent review views

The former center-distance exemption concealed 151 actual surface-intersection pairs and up to 29.035 mm penetration. The same signed-distance method rejects that preserved native in rail-grip-audit-r4-interim-known-bad.json. The repaired native has zero hand/rail surface intersections and zero embedded vertices. During full brace frames 264-296, minimum surface gaps measure 0.792-0.988 mm, within the declared 2 mm contact band. Both rails and rungs remain fixed. These are actual evaluated geometric distances, not glove-center coincidence.

Additional clay evidence: [brace front](actors-r4-final/jo-clay-ladder-brace-front.png), [brace side](actors-r4-final/jo-clay-ladder-brace-side.png), [rear support during turn](actors-r4-final/jo-clay-turn-rear-support.png).

The 48-frame proof has 48 decoded frames, stereo AAC, exact 2.000 s duration and a successful full decode in exit-proof-r4-48f.json. Its contact sheet is exit-native-contact-sheet-r4-48f.jpg. No full-film render is authorized by these receipts; independent form/style and motion review remains pending.

## Closing-step repair

The interim rear view exposed 64 opposite-leg surface-intersection pairs. This is preserved as leg-self-contact-r4-known-bad.json and in snapshots/r4-before-leg-repair. The repaired step carries the moving leg around the planted leg in depth and ends in a staggered stance. leg-self-contact-r4-current.json reports zero opposite-leg thigh/shin/shoe/heel/stitch/plate intersections over 44 half-frame samples, 326-347.5. Two intermediate failed repair receipts are retained. Only the changed 327-347 proof frames are re-rendered; unchanged 300-326 reuse is verified.

The actual hem audit rejects R3 at -0.018000 m below the deck and measures R4 minimum clearance +0.101999968 m over frames 255-262. The main scene_qa.py entrypoint now runs hardware, motion, audio-contact, brace, opposite-leg and hem audits in one read-only pass.
