# One More Tap — r5 working reconstruction

This revision is an editable native character reconstruction, pending independent Form review. It is not a newly rendered full film and carries no self-assigned Form score.

The original `scripts/build.py` entrypoint still parses `svg/theatre.svg` and builds the same 384-frame / 16-second local Blender scene. It now executes the included `scripts/reconstruct_r5.py`. That local module constructs continuous shoulder/elbow and pelvis/seat/crotch/leg meshes, native articulated armatures, folded collars with edge thickness, fitted palms/thumb webs/finger roots, and a handle-eye/tenon/wedge inside the unchanged hammer strike envelope. The verified belt bridge, rivets, link and tool ring remain in use.

The pinned design-only sheet is `references/r5/character-design-reference.png` (SHA-256 `08ee2c12357ec1d63d7b436ea76c845236824729d5ea79f5d503615f8e839610`). The exact prompt and purpose remain in `REFERENCE-RECEIPT.md`. It is not footage, an approved keyframe or an anatomical certificate.

Native bone Y runs proximal to distal, X is the flexion normal and Z = X cross Y. Forearms and shins are connected to their upper bones. Knees use the actual shoe's toe direction as their anterior pole; elbows use an actor-local anterior/outward/down pole rather than a fixed world-axis bend. The all-384-frame and half-frame audit reads actual native bone landmarks/axes and selected evaluated skin surfaces. Palm and shaft/rail roll are separate from elbow flexion. Remaining failures are recorded without relaxed thresholds in the current audit receipts.

ADA's stool and floor-crouch poses move the pelvis behind fixed foot contacts; two native skirt shapes accommodate the seated knees/seat and floor crouch, with a real open underside and following sewn hem. JO's ladder exit uses a readable sequence of support rungs, deck placement and free-shoe clearance within the original 384-frame duration. The original ten shoe and ten hammer strikes, their exact contact frames and cached ElevenLabs mix remain the authority.

Frozen r4 evidence and its original claims resolve through `checks/r5-frozen-version-index.json` and `checks/r5-frozen-resolution-addendum.md`; historical manifests are unchanged. Failed r5 controls remain separately under `checks/r5-failed-controls/`. Current render receipts bind the actual working native and source hashes; stale diagnostic renders have been moved out of the current evidence directory.

Rebuild locally (no network or new generation):

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' --factory-startup -b -t 3 --python-exit-code 1 --python scripts/build.py
python scripts/rebuild_verify.py
```

Use `audio/mix.wav` unchanged for proofs. Full-film rendering/publication remains deferred pending independent review. These are authored deforming poses rather than musculoskeletal or rigid-body simulation; a successful hinge/pole audit is not a certificate of anatomical proportions, dynamic balance or continuous whole-body contact.
