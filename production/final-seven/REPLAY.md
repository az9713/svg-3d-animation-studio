# Reproduce in a fresh copy

A frozen delivery is an exact development record: its source, movie, source frames, assessments and receipts are identified by hashes. Re-running a build or encoder in that same folder can overwrite the evidence, even when the new movie looks identical.

1. Keep the delivered folders and archives intact. Extract or copy the required source edition into a new working directory, preserving its relative folder structure. Raw local archives remain subject to their recorded privacy and licensing limits.
2. Follow that edition's source-build instructions in the new copy. For the Fingers v9 edition, `reproduce_final.py` explicitly requires a new output folder outside the frozen edition. The other edition-specific build instructions and dependencies remain in their source packages and changelogs.
3. Direct every render and media-verification configuration to a new output folder. In `media-config.json`, `native` and `audio` identify inputs; `output` names the directory that receives frames, the MP4 and receipts. Copy the configuration before changing `output`. The examples in the historical changelogs describe the recorded original runs; use equivalent paths in the new copy when reproducing them.
4. Keep the new reproduction receipts alongside the new outputs. Compare hashes where byte identity is appropriate, and geometry/image evidence where Blender metadata, encoder versions or compute-device rounding differ. Do not replace the original assessment with a score for a different artifact.

Re-encoding preserved source frames checks the media packaging and playback stage. It does not repeat the SVG-to-native source build, prove every physical constraint, or establish perceptual audio quality. The per-film records distinguish these scopes.

No additional creative revision is authorized by the replay instructions. The one-final-iteration stop still applies to the delivered films.
