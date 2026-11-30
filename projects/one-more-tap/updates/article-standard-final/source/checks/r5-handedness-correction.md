# R5 anatomical handedness correction

Verified from the actual face/nose and shoe toe: actor front = local -Y; up = +Z. Anatomical right = forward cross up = -X. Therefore source rig side -1 is anatomical RIGHT; source side +1 is anatomical LEFT. All raw object names, bone names, coordinates, side signs, angle metrics and thresholds remain unchanged.

Earlier descriptive references to the failed JO side +1 ankle as right were a metadata error: that leading ankle is anatomical LEFT. Historical failed controls/receipts are retained unchanged. This correction does not alter the skeleton, geometry or motion.

The diagnostic camera at local -X is the anatomical RIGHT side view. Front/rear remain based on the verified face/toe axis, not on the camera viewer's left/right.
