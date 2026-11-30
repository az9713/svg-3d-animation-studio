# Final R6 changelog — The Last Desk Lamp

This is the film's final authorized iteration. Native SHA-256: `c75fb6105cfdc09e8c19caefc756d177e861eb5f3032808b1c77901183220ef5`. The parent owns the final render, inventory and independent review. Review remains pending; no builder artistic score or complete-film acceptance is asserted. After that review, stop even if any score is below5. No further shape or pose edits belong to this delivery.

## Geometry and shared design

1. **Wing and thorax connections:** broad tapered organic saddles now continue the thorax into each membrane beneath low tegular laps. All six veins per wing follow curved, graduated routes with tapered terminals. Their lower sections actually cross into the membrane; attachment is not inferred from proximity alone. A truncated inherited straight vein route was corrected before the final c75 rebuild.
2. **Thorax and mantle:** directional mantle shells have buried roots, thinner rims and pointed terminals. Shorter flank coverage exposes native graduated abdomen furrows over the dorsal and ventral surfaces. A detached flank tuft and an inverted shell section found during source inspection were corrected before the frozen final build.
3. **Six support chains:** six shaped coxae, femora, tibiae and closing condyles preserve the original fixed-length IK, anatomical poles and page anchors. Each actual mesh tarsus has a four-lobe flexion rhythm and paired curved gripping tips at the retained small scale. Dedicated macros expose all six feet.
4. **Face and sensory organs:** the mask now differentiates brow, cheek and chin; eye bases are recessed; paired palps taper from integrated roots; organic scape collars meet the retained curved graduated antennal combs.
5. **Wing membranes:** edited SVG handles strengthen the shoulder/trailing sweeps and graduated fan scallops while retaining narrow waists, thin native thickness and camber. Forewing paths changed from6 to7 cubic segments; fan paths from8 to11. Both printed and living wings consume the same SVG parseback and green/ivory/gold crescent motif.

The original 12s/288f/24fps story, camera, lamp timing, cached packed ElevenLabs mix and flat analytic page ink remain. The scene is actual native geometry, not image planes or substituted raster frames. The generated moth image remains secondary construction direction, not footage, an approved keyframe or dimensional anatomy.

## Workflow, QA fixes and reproduction

The unchanged shared `tools/build.py` → `tools/lamp.py` workflow calls film-local `r3_model.py` → `r6_model.py`. `r6_design.py` exports an actual960×640 PNG, writes editable SVG and parses those exact handles into `curves.json`. The isolated representative source recolor/full rebuild/native reopen passed; its receipt is `qa/r6/source-edit-rebuild/result.json`. `qa/r6/contour-consumption.json` separately verifies both real membrane boundaries within2.49e-6 of the edited SVG samples and exact printed cubic handles. These are provenance checks, not quality scores.

The original custom `--cycles` QA flag collided with Blender5.3's Cycles parser before rendering. The launcher, `diagnose.py` and `macro_views.py` now use `--moth-diagnostic-cpu`; the public PowerShell `-Cycles` switch remains. Actual factory-startup Blender flag smoke testing passed without rendering. Prior script bytes, failed log and package are retained in `qa/r6/flag-fix/`.

The dormant `prepare_evidence.py` bootstrap was subsequently corrected to emit the same unambiguous flag. A sandbox regeneration compiled all generated scripts and exercised both CPU/clay and Workbench branches using synthetic legacy templates. It accessed no production R5 source, launched no Blender render and changed neither currently executing diagnostic script. Prior bootstrap/package bytes and validation details are in `qa/r6/bootstrap-flag-fix/`.

From the R2 root, full source reproduction:

```powershell
python the-last-desk-lamp/r6_design.py
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --factory-startup -b --python-exit-code 1 -t 2 --python tools/build.py -- the-last-desk-lamp
```

From the film folder, independently reproducible checks and existing parent render command:

```powershell
python qa/r6/representative_edit.py
& ./qa/r6/run-gates.ps1
& ./qa/r6/run-diagnostics.ps1 -Cycles
```

These commands document reproduction; the bootstrap repair did not rerun them or alter the frozen native. The parent’s active render remains valid because `diagnose.py`, `macro_views.py`, launcher and native bytes are unchanged by that repair. No new film workflow, generation service, paid call or audio generation was introduced.

## Outputs and completed checks

- `scene.blend`, `design.svg`, `curves.json`, `design.png` and `editable-source-r6.zip` are the native/editable delivery. `qa/r6/source-hashes.json` retains43 source rows; snapshots and ZIP source entries are verified against those hashes. This changelog and QA repair receipts are additional documented ZIP evidence.
- Six matched Workbench views and ten small-part macros were generated and opened. Their hashes and locating-only scope are in `qa/r6/workbench-hashes.json`. Parent acceptance output paths are `clay-*.png`, `clay-macro-*.png` and ten `textured-*.png` frames under `qa/r6/`; their final collection and review remain parent-owned.
- Fresh575-time geometry checks found segment-length variation≤1.617e-7, actual six-tarsus contact gap≤3.04e-8, planted vertex drift0, membrane/page clearance.23317 and conservative shade/membrane clearance.19856. No membrane/body triangle crossings appeared outside the declared adjacent root box.
- The1149-time quarter-frame/extrema joint test found closure error≤2.764e-6 and minimum consecutive hinge-plane normal dot.9999941. Actual24 distal foot/ankle/grip meshes had no non-support intersections against196 static and28 animated obstacles; animated obstacles were queried at575 times.
- All12 veins had zero outline escapes, actual membrane crossings and no unseated native sections. Historical bad-length, broken-joint, unhosted-vein and raised-ink controls were rejected. In-memory raised-vein and actual raised-mesh-foot controls were also rejected. The private original-scene adapter preserves the original camera, packed-audio, lamp and contact checks while reading real mesh sole sections.
- The prior complete freeze verification recorded344 unchanged R5 files/artifacts. The bootstrap-only repair preserved that verification receipt, the native and all13 physics reports byte-for-byte and did not access the production `qa/r5` tree. R5 remains unaccepted historical evidence.

## Limits and final stop

Geometric instruments do not confer artistic points. Sampling is not continuous-time proof, biomechanics or exhaustive fine-fiber/remote-leg self-collision certification. Adjacent organic construction unions have explicit scope; props and remote contacts are not exempted. Workbench images are locating diagnostics. R6 native motion-proof/full-film review and the fresh independent five-axis judgment remain parent-owned and pending here. Earlier top-level film/proof files are historical outputs, not a new R6 film claim.

The primary visual bar remains the article moth and RIGHT woodland/pelican examples. Both wings and all six support chains require equal scrutiny. Any remaining shortcomings are reported by the final independent judge and retained as caveats; they do not trigger another moth art iteration under the user's final stop instruction.
