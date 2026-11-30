"""Consolidate verified final capped-cycle records without changing any film."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
cap=json.loads((R/'FINAL-ITERATION-CAP.json').read_text());scoreboard=json.loads((R/'checks/current-scoreboard.json').read_text())
audit=json.loads((R/'checks/final-delivery-audit.json').read_text())
assert len(cap['projects'])==7 and all(p['final_cycle_closed'] for p in cap['projects'])
assert audit['cap_stop_condition_satisfied'] and audit['verified_final_cycles']==7
by={p['slug']:p for p in scoreboard['rows']}
rows=[]
for p in cap['projects']:
    slug=p['slug'];Q=(R/p['closure_receipt']).parent;close=json.loads((Q/'final-cycle-closure.json').read_text());s=by[slug]
    assert s['scores']==p['final_scores']
    physical=close.get('physical_status','FAIL' if slug=='one-counterweight-short' else 'BOUNDED ONLY')
    rows.append({'film':s['film'],'slug':slug,'final_version':p['final_cycle'],'scores':p['final_scores'],'extra_creative_cycle':'1 / 1','recorded_art_assessments':s['recorded_art_assessments_including_baseline'],'physical_scope':physical,'movie_sha256':close['film_sha256'],'native_sha256':close['native_sha256'],'closure':p['closure_receipt'],'changelog':slug+'/FINAL-CHANGELOG.md'})
table='| Film | Identity | Form | Composition | Surface/light | Choreography | Final extra cycle | Recorded art assessments |\n|---|---:|---:|---:|---:|---:|---:|---:|\n'
table+='\n'.join('| '+' | '.join([r['film'],*map(str,r['scores']),r['extra_creative_cycle'],str(r['recorded_art_assessments'])])+' |' for r in rows)
count=sum(p['target_met'] for p in cap['projects'])
text=f'''# Seven films — final capped assessment and stop

All seven films received their final authorized creative iteration and are now stopped. The exact final movies, source packages, revisions, tests, independent assessments, before/after comparisons and remaining gaps are preserved. **{count}/7 meet5 in every artistic dimension.** Capped-cycle completion is not a claim that the original all-five goal was achieved.

{table}

Scores are out of5 and remain five independent judgments; no overall average is computed.4 matches the strongest comparable article example;5 requires demonstrated exceedance. Before/after tables in the per-film records compare different exact artifacts and independent assessments, not controlled causal A/B effects. Recorded art assessments count the baseline plus distinct independent reports, including component reviews; they exclude internal physical/debug attempts. Revision names such asR6/R7/v9 are not total iteration counts. Each film's final extra creative cycle was capped at one. Execution and packaging retries are separately recorded and did not authorize another creative revision.

## Per-film development records

'''
for r in rows:text+=f"- [{r['film']} — complete changelog]({r['changelog']}) · [{r['final_version']} closure receipt]({r['closure']}) · physical scope: **{r['physical_scope']}**.\n"
text+='''
## Remaining gaps, retained without further changes

- Lantern: shallow projected contact and illustrated-card scope do not certify complete3D anatomy/forces; the hand contour and rail/bearing distinction remain recorded limits.
- Ocean:32 Guide/Child1 contact events, unresolved level-foot swing and fast Guide motion; raw precision-related guard failures remain separate from direct geometric witnesses.
- Open Wide: quarter-frame arm separation remains despite passing integer/half-frame tests; the exact fractional witnesses are preserved.
- Tap: inherited ADA arm stretching, JO skin/rung contacts and unreachable grip targets; a failed diagnostic negative control is explicitly unqualified. The worker's hidden face limits that acting opportunity.
- Fingers:13 prop-contact rows, seated support gap, partial chair-foot coverage and unverified thumb/hidden-anatomy scope. Full-source arm bounds differ from the bounded preview and are documented.
- Lamp: the final reviewer found less resolved face/root/mantle contour, broad material treatment and a held ending without a clear reciprocal lamp response; sampled physical checks retain their limited scope.
- Counterweight:514 sampled deck/cushion stop-bound intersection cases, polar-stage and bird contour/material limitations; bounded sole/head checks do not override them.

The reports contain specific frame/reference locations and future improvement suggestions. Those suggestions are discussion items only; no repair is queued after this stop.

## Actual workflow and verification

SVG/design inputs and procedural native geometry feed local Blender scenes and keyframed rigs. The final films are native Blender renders, using each film's existing medium and saved sample settings; not every3D surface is an SVG extrusion. Cached ElevenLabs stems/mixes provide the sound. Ocean's offline remix aligns existing cues; no new paid image/video/audio generation occurred in this final batch.

Codex coordinated source work, controls, rendering, packaging and documentation. Fresh independent agents scored the actual films and current diagnostic views without creator narratives, previous grades, source or test claims. FFmpeg encoded the source frames and checked decoding/audio correspondence; Chrome/Playwright verified complete technical playback and a nonzero audio signal. The independent art reviews are frame-based and do not claim normal-speed perceptual playback/listening, continuous-time physics or clinical anatomy certification.

Runtime-only changes, including GPU denoising with the same algorithm/quality and native animation execution, have their exact configuration/benchmark receipts. Source/native/movie/frame hashes identify the actual reviewed revision. All seven original movie files still match their pre-rebuild hashes. The final delivery audit checks source archives, output snapshots, exact movies/frames/audio, independent-review bindings, confirmed Space uploads and original preservation.

## Files, replay and publication scope

The existing Space contains each movie, exact two-second proof, timeline evidence, portable review, current changelog, technical receipt and closure. Local source archives and indexed output folders preserve raw development evidence. Some raw archives/records contain workstation paths; they are local development records rather than approved public exports. The released originals were not replaced and no new Git publication was performed in this capped batch.

Use [the change index](FINAL-CHANGELOG-INDEX.md), [delivery audit](checks/final-delivery-audit.json), [original preservation receipt](checks/original-movie-preservation.json) and [replay guide](REPLAY.md). Reproduce in a fresh copy/output directory so the frozen evidence stays intact.

## References

The artistic reference is the [OpenAI SVG &3D Design guide](https://learn.chatgpt.com/guides/svg-3d-design), including the actual static illustration/sculpture and timed weather/volcano examples. The [Blender5.3 performance manual](https://docs.blender.org/manual/en/5.3/render/cycles/render_settings/performance.html) supports the render-data cache execution setting. Pinned reference assets, dependencies and audio/source rights are identified in the individual source/changelog records; no new ownership or redistribution grant is asserted. Personal text files were not sources for this assessment.

The user's one-final-iteration stop condition is satisfied. Further creative changes are stopped. The original all-five target remains unmet wherever the scores above show a shortfall.
'''
(R/'FINAL-ASSESSMENT.md').write_text(text,encoding='utf-8')
report={'utc':datetime.now(timezone.utc).isoformat(),'cap_stop_condition_satisfied':True,'original_all_five_target_met':audit['original_all_five_goal_met'],'all_five_target_count':count,'rows':rows,'independent_audio_scope':'No perceptual listening acceptance; technical signal/playback verified.','reference_article':'https://learn.chatgpt.com/guides/svg-3d-design','next_creative_actions':[],'goal_status_action':'Apply user-requested conditional pause after final records and Space readback are saved.'}
(R/'checks/final-stop-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(table)
