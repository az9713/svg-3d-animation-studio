# Publication and transport record

The seven final films and source editions were frozen before publication. Publication produced separate copies with private workstation paths, account references and raster metadata removed. Each package maps original and public hashes. The exact final MP4s were preserved.

The first 687.54-MiB Git push returned HTTP 408. Its output ended with a misleading `Everything up-to-date`; an independent remote-reference query showed that `main` remained at the earlier commit. Publication was not declared complete from that exit status.

A separate temporary Git index and helper branch transferred 28 bounded batches. Each batch's remote commit was verified and recorded. The helper's final tree matched the original payload tree exactly. The final push of the original payload commit retransmitted the full pack after archive uploads had finished; the helper branch is a checkpoint record, rather than evidence that the final pack was avoided. GitHub then confirmed payload commit `6ccaea06183d1e276189861476852b35e1b919c6` on `main`.

All seven release archives were checked locally by CRC and member hashes, and remotely by GitHub's SHA-256 digests and sizes. The release tag was pinned to the payload commit. After Pages deployed successfully, each complete served MP4 was hashed again and each archive was checked anonymously for a ZIP signature. The temporary remote branch was removed after the payload was verified on `main`; its local history and per-batch commit/tree identifiers are retained.

- [Git transfer checkpoints](../../publication/final-seven-transfer.json)
- [Privacy scan](../../publication/final-seven-privacy.json)
- [Package and source validation](../../publication/final-seven-validation.json)
- [Remote release and served-byte checks](../../publication/final-seven-remote.json)
- [Dependency-alert snapshot](../../publication/final-seven-dependency-alerts.json)
- [Initial failed push log](https://github.com/az9713/svg-3d-animation-studio/blob/main/production/final-seven/transport/initial-push.log)

The publication scripts are run records for this exact payload. Replaying them after `main` advances can fail their revision checks. They are not instructions to rewind the repository.

GitHub also reported dependency alerts while indexing the retained source manifests. The linked snapshot distinguishes manifest alerts from distinct advisories. These are an outstanding dependency-maintenance issue, separate from film grading and private-data checks. The original dependency records were retained; this publication does not certify a vulnerability-free source package.

No new creative iteration, paid media generation or film re-encoding occurred during publication. The original seven-film quality goal remains paused and unmet wherever the saved scores fall below five.
