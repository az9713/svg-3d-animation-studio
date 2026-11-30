Rebuild into a new folder with `python reproduce_final.py NEW_FOLDER --blender PATH_TO_BLENDER`. This never copies a native seed. The frozen edition must not be overwritten.

From the new folder, use `BLENDER --factory-startup -b scene.blend -t 2 --python-exit-code 1 --python validation-tools/SCRIPT.py -- --full` for each script in this order:

1. `body_actual_joint_audit.py`
2. `body_support_audit.py`
3. `body_actual_glass_audit.py`
4. `body_complete_contacts.py`

Run the same Blender invocation without `-- --full` for `actual_grasp_controls.py`, `body_contact_controls_v2.py`, and `sheet_contact_controls.py`. Every process must be collected. Numerical quality findings are in JSON summaries even when a script exits zero; zero exit does not imply physical approval. The full CSV and JSONL files are gzip compressed.

The main source bake and finite 767-pose audits are distinct. Fixed limb lengths, signed joint planes and real mesh contacts are tested separately. Clinical neutral calibration, individual fingers/thumb CMC, continuous time, force/tension and hidden unmodeled anatomy are outside this certificate. Continuous coat construction joins are explicit, not blanket adjacency exemptions.

The current edition is FINAL and UNAPPROVED. Do not correct its remaining quality failures as part of this capped iteration. The source, actual native, all metrics, diagnostic views and exact failure witnesses are retained for future work.
