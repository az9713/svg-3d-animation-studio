# Tap r6 bounded contact reblock — production handoff

This is an isolated JO leg/contact trial, not an accepted film and not an artistic score.
The immutable failed canonical/control remains SHA-256
`f1abf6ef34a50c0de8e54e694eb99de2068207fb1127bc2a90f9fc2393984e9e`.

## Source and contact construction

- `scripts/contact_plan_r6.py` is the executable frame/contact authority: anatomical RIGHT is raw−1 and LEFT raw+1. Eight alternating 0.30m rung advances run260–316; LEFT lands on the deck316–330; RIGHT follows330–344; three separately lifted turning steps run344–378. Stance retains both world position and heading. The initial actor/ladder arrangement is coherent and fixed, rather than preserving the old impossible exit markers.
- `scripts/contact_trial_r6.py` applies that plan to the actual preserved native actor meshes and armature. Femur and tibia are each0.54m; it does not resize either segment to reach a target. The r6 ladder uses real closed cylindrical treads at z−2.30 through−0.20m, joined into the existing opposed rails. Scenery remains static through the shot. Shoe and tap-plate world controls are parentless so a body turn cannot slide a planted sole.
- `scripts/build.py` retains the original SVG→Blender→r5 character reconstruction and adds an opt-in `--r6-contact` hook after reconstruction. The normal canonical save is bypassed in this mode. A full expensive original-source reconstruction has **not** been executed in this bounded phase; the trial was migrated from the immutable native using the identical private hook.
- `scripts/contact_evidence_r6.py` measures actual saved pose bones, actual plate support via downward rays against evaluated solid surfaces, and actual leather-upper/heel/plate vertex containment against individual closed convex supports and rails. It checks integer/half frames plus off-grid samples near actual motion transitions. Geometry-only front/true-side renders use Workbench at960×720, two threads, with textures disabled.

The pinned faces, hair, clothes, native mesh inventory,16s/384f/24fps duration and cached audio files are retained. The changed initial JO pose also moves the existing upper-body acting in world space; original story/audio cues are retained as data but their complete visual correspondence is not certified here.

## Reproduction (from this film directory, PowerShell)

```powershell
$blender='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
python scripts/contact_plan_r6.py
& $blender --factory-startup -b 'checks/r5-failed-controls/f1ab-before-physical-reblock/One More Tap.blend' -t 2 --python-exit-code 1 --python scripts/contact_trial_r6.py
& $blender --factory-startup -b 'checks/r6-contact-trial/One More Tap-r6-contact.blend' -t 2 --python-exit-code 1 --python scripts/contact_evidence_r6.py
```

Full original-source route for a later phase (not yet run):

```powershell
& $blender --factory-startup -b -t 2 --python-exit-code 1 --python scripts/build.py -- --r6-contact
```

## Evidence and retained failures

Corrected trial native SHA-256: `d9ee9cc601131827a9a203a9513fef03347462a6b6f07274ab5eeff46d3201a2`.
The bounded instrument reports zero failures in1016samples: maximum actual JO leg-segment length error0.0000003571m, maximum pose-scale error0, maximum actual ankle-to-plan discrepancy0.00033982m, and maximum actual stance sole/support gap0.0000002384m. These numbers certify only the instrument's stated limited scope; they do not establish whole-body or dynamic plausibility.

Current isolated outputs live in `checks/r6-contact-trial/`: native, `contact-plan.json`, `physical-measurements.json`, `render-receipt.json`, and matching `transfer-*-front.png` / `transfer-*-side.png` views. The receipts bind exact native/source/render hashes.

`checks/r6-contact-first-failed/` retains the first native, exact numerical failure report and its available views. That control kept actual segment lengths, but failed the top-rung/rail shoe clearance test16times and had a maximum14.51mm off-grid ankle/plan discrepancy from sparse rotational baking. The corrected candidate withdraws, lifts clear, traverses, then settles; the fast interval is baked at1/16frame. Prior r5 controls and solver-stop evidence are untouched. No old solver was restarted.

## Remaining gates — explicit next-phase work

1. This phase does not approve the arms, hand/rail or hand/tool grip, skin/clothing deformation, remote limb intersections, or dynamically sufficient weight support. The actual JO knees/garment and unchanged arms require a fresh physical reconstruction pass using these fixed leg lengths and reachable contacts. The actual front/side views expose that work rather than hiding it.
2. The footwear test includes evaluated vertices inside convex obstacle solids; edge-only surface crossings and reciprocal containment are not certified. The instrument is a bounded diagnostic, not a complete whole-film collision certificate.
3. A fuller off-grid/bone/sole/garment test, a real two-second transfer proof with cached sound, cue correspondence, and full original-source rebuild equivalence remain required.
4. The parent commissions fresh independent Form/art review after stable evidence. No axis score is assigned here and no whole-film acceptance is claimed.

No new paid calls, FAL/Higgsfield calls, assets, credentials or audio generation were used.
