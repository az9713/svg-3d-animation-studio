The Knight's recorded technical edition remains `329abd5f73078b93ec7209aa2efb7ff8a0ce3b6044374c20e626a6206d4a66cf`. No additional geometry or pose iteration is being started under the user's final-iteration cap.

Changes made during the human-joint cycle:

- Corrected the far leg's two-link IK branch so both profile knees flex in the same anatomical direction. The face and both actual boot heel-to-toe vectors point toward profile anterior `+X`.
- Baked integer and half frames, all `767` samples, to retain the fixed limb lengths and exact prop/brace contacts between the original integer keys.
- Raised the far boot artwork layer from `28` to `28.2`. Its underlying geometry already faced forward; the old far greave hid its toe and made the visible silhouette read backward. No boot-axis flip was applied.

Recorded final technical measurements include knee flex `14.50083..110.34747` degrees, `57 px` leg segments within approximately `0.00005 px`, hand/lance alignment within `0.00006824 px`, actual mesh heel-to-toe anterior dot `+1`, and zero measured near-toe/brace error. Signed flexion is used; knee-apex position alone is not a valid reversal test when the ankle rises above the hip.

The isolated original author/SVG/build/pack/contact/editability pipeline completed in `checks/joint-orientation/rebuild-control/attempt-01/` without copying a native seed. Its rebuilt native has SHA `8432ae3f1d8a412849743ff72ecc361fee962ea65a5359860be49f2a46384e29`; all `17` compared native control matrices matched the recorded edition exactly. Execution and dependency receipts remain under `checks/joint-orientation/rebuild-control/`.

The rejected toe-occlusion edition `51181` remains in `checks/joint-orientation/rejected-boot-occlusion-51181/`, with its native/source/render path resolution. Historical failed evidence has not been overwritten.

This is a planar illustrated rig. Hidden 3D elbow, palm, wrist, digit and clinical skeletal anatomy are not certified. The knee-direction/contact result is separate from five-axis artistic acceptance. The parent owns the one final full-film render/review and preservation of the published movie.
