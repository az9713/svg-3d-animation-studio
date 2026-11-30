The final Forecaster iteration is frozen at v9. It is a separate, unapproved candidate. The published native remains `9435a03fb9b634d6f3877ad6ef3e41da3d9d3060d806ffa31e9f65517b87c2e6`; its source files and published movies are preserved. The user capped further work at one final iteration, even below the artistic target. No further geometry or pose correction follows a failed test.

The complete original source pipeline produced candidate `eebc674ca9de3b6ec3ddb744fb8e4a216f69490d823faf9214039517d3926b9e` in `checks/joint-orientation/rebuild-control/source-rebuild-final-v9-attempt-01/scene.blend`. Build, finalize, polish, sleeve and the original scene QA all exited successfully. Additional physical audits are recorded separately; success of the original scene QA does not certify all Forecaster surfaces.

Changes made during this human-joint cycle:

- Connected hip, knee and planted-ankle controls to the actual thigh/shin geometry. The hidden upper thigh was trimmed to its coherent control length; bones are not stretched. Positive knee flex follows the actor's rest frame and its anterior pole.
- Replaced arbitrary arm rotations with a humerus frame, one signed elbow hinge and a separate forearm axial node. The actual forearm end is the wrist. A fixed palm longitudinal segment provides separate wrist flexion/deviation measurements.
- Replaced opaque ellipsoid mittens with one connected, closed C-grasp mesh per hand. Palm/cuff, opposing thumb and four-finger compartments remain editable. Hand opening, approach, closure and release are authored; no live prop Boolean erases collisions.
- Added whole-motion branch selection so phase changes and the raised placard do not cause the previous shoulder/forearm pole flips. Reach and segment lengths remain hard constraints; held contact frames follow the actual native props.
- Moved the umbrella by a constant actor-local `(0.05, -0.05, 0.04)` and the placard by `(0, -0.10, 0)`. Their original handle, shaft, SVG and Sun meshes remain intact. Existing soft safety-cord endpoint transforms follow the updated prop/body transforms.
- Extended the existing wood porch visibly. Its top is `1.16`, its bottom rests at the actual snow top `1.105`, and its outer corner is clipped to radius `1.74` inside the glass. This is a static full-use deck, not a hidden foot patch.
- Recentered/widened the chair to `0.70`, moved it backward by `0.14`, mitered its feet at the porch top, and gave the canvas actual underside thickness `0.003`.
- Added an authored seated coat-hem fold, with its zipper/pockets/hem details following the same cloth field. Added a constant trouser pelvis/seat volume with radii `(0.21, 0.15, 0.1125)` and solved the seated support with fixed leg lengths.
- Added actual-native hinge/length/side/continuity, complete body/rigid-prop contact, support, inner-glass-facet and real grasp-patch measurements. The contact instrument has separated, penetrating, containment, edge-only, identical-solid, nonconvex-channel and cloth-sheet controls. Collision epsilon remains `0.000001` scene units.

Raw side `-1` is anatomical RIGHT; raw side `+1` is anatomical LEFT. This follows actual rest forward `-Y`, up `+Z`, and right = forward cross up = `-X`. Historical source names are retained and mapped explicitly.

Known bounded-test residuals, retained under the final cap:

- At frame `42`, the anatomical RIGHT mitten intersects the placard handle by a sampled `0.00205558` scene units, approximately `0.05139 mm` at the miniature scale. Full rebuilt-native results take precedence when collected.
- At frame `88`, exact projected triangle support shows a remaining pelvis-seat/canvas gap of `0.00223752` scene units, approximately `0.05594 mm`. The feet and thighs provide their separately measured support. This gap is not relabeled as contact.

Final full-frame results and any additional failures belong to `source-rebuild-final-v9-attempt-01/execution-receipt.json` and its actual-native audit folders. They are not grounds for another correction cycle.

Modeled scope is recorded in `checks/joint-orientation/rebuild-control/modeled-joint-coverage-template.json`. Individual phalanges, thumb CMC opposition, individual spine/neck bones, clinical forearm neutral calibration and force/tension simulation are not certified. The native empty historically named `BODY middle MCP` is a rigid palm longitudinal datum, not a separately articulated anatomical MCP joint. Continuous garment joins are reported as construction unions; raw internal cone disjointness and an all-skin certificate are not claimed. The giant CHILD R4/R5 hand remains a separate scope, with thumb opposition unverified.

Provenance and reproduction:

- `source-rebuild-final-v9-attempt-01/dependency-allowlist.json` records cached SVG/audio and frozen source inputs. No native seed was copied into the original-source rebuild. No `.env` or text inputs, new services or paid generation were used.
- `source-rebuild-final-v9-attempt-01/validation-tools-manifest.json` freezes the actual validation tools.
- `source-rebuild-final-v9-attempt-01/published-file-guard-before.json` and the final execution receipt guard the published native, sources and movies.
- Historical failed editions remain under `checks/joint-orientation/editions/`, with exact frozen version maps. Experimental source/control revisions remain under `rebuild-control/`; `instrument-revision-history.json` identifies rejected detector controls and their limits.
- Full CSV/JSONL metrics may be gzip-compressed. They retain all sampled pair rows; summaries identify the corresponding native and tool hashes.

The parent owns the one final full-film render and review. A render or an artistic score does not override a failed physical audit, and the candidate does not replace the published film automatically.


Authoritative final rebuilt-native result: `checks/joint-orientation/rebuild-control/source-rebuild-final-v9-attempt-01/FINAL_RESULTS.json`. All planned processes were collected. There are 13 remote/prop failure rows; 0 grasp-patch witness failures; 0 hand topology/landmark failures; 0 shoulder detachments; zero joint/temporal and inner-wall violations. The exact seated pelvis/canvas support gap remains. The final candidate remains UNAPPROVED, and no further correction iteration is authorized.

The final full audit also retains moustache/Sun-ray collisions at sampled frames 189..194.5, with maximum sampled depth `0.00479746284` scene units (about `0.11994 mm`). All individual poses/witnesses are in the full failure JSON. Chair support is partial actual-foot witness contact; a few bevel/plank-edge vertices remain above support by up to `0.00306558609` units (about `0.07664 mm`), so full sole-area contact is not claimed.

The full original-source arm solve uses all 767 poses, whereas the preliminary bounded solve used 91 poses. The global branch path therefore differs: maximum same-frame elbow difference `14.4168 degrees` and wrist total-bend difference `26.8085 degrees`. The final source gate passes, but its arm numeric bounds are not identical to the bounded preview. `source-rebuild-retention.json` records this difference; no hidden source overwrite or identical-pose assertion is made.
