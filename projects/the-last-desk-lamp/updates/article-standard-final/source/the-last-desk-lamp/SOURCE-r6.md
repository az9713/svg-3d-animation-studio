# R6 editable source and handoff

The shared original workflow remains `tools/build.py` → `tools/lamp.py` → film-local `r3_model.py` → `r6_model.py`. Rebuilding recreates the complete room, lamp, book, moth, original locked camera, 288-frame/24-fps acting and packed cached `audio/mix.wav`. The shared tools are unchanged. No external generation, raster frame substitution, image-plane anatomy or paid service is involved.

`r6_design.py` owns editable cubic wing outlines and the shared green/ivory/gold crescent motif. Running `python the-last-desk-lamp/r6_design.py` from the R2 root exports the real 960×640 `design.png`, writes economical `design.svg`, then parses those actual SVG handles back to `curves.json`. Both the living cambered membranes and the printed portrait consume that parsed definition. Editing the authored paths changes their actual outlines. `r5_flat_ink.py` is intentionally retained: seven editable analytic rules are pigment on the actual right leaf, with no floating printed bars.

Local dependencies are Blender5.3, Python with svgpathtools/Pillow/Playwright, and installed Chrome for the actual SVG raster export. The cached WAV is included in the source package and packed in the native; no account credentials are required.

From the R2 root, full source rebuild:

```powershell
python the-last-desk-lamp/r6_design.py
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --factory-startup -b --python-exit-code 1 -t 2 --python tools/build.py -- the-last-desk-lamp
```

From the film folder, the completed source edit reproduction can be rerun with `python qa/r6/representative_edit.py`. It changes the forewing green only in an isolated source copy, runs the SVG compiler and the full original build, reopens the resulting native, and checks both membrane materials, original duration, packed cached audio and absence of raised ink bars. Its receipt is `qa/r6/source-edit-rebuild/result.json`.

The physical instruments and rejecting controls are available in `qa/r6/run-gates.ps1`. The original scene-check adaptation is film-private: it replaces only Curve-specific tarsal access with twelve-vertex sections of the actual native mesh soles. The same adapter has an in-memory raised-mesh-foot rejecting control. Native tests are geometric instruments, not artistic approval or a continuous-time proof.

Cheap locating diagnostics: `qa/r6/run-diagnostics.ps1`. Parent-owned matched neutral Cycles views and original story renders: `qa/r6/run-diagnostics.ps1 -Cycles`. This renders original root/front/oblique/low/rear/underside views, ten original story frames, and separate actual small-part macros. Workbench output is explicitly source inspection and receives no acceptance claim. The parent owns longer proof/full-film rendering and commissions a fresh independent judge.

`qa/r5`, every descendant, `SOURCE-r5.md` and `editable-source-r5.zip` remain historical read-only evidence. Their frozen b42 native is an unaccepted R5 candidate. The old top-level film/proof is not the R6 film. R6 motion proof, story review and all artistic scores remain pending until separately collected and judged.
