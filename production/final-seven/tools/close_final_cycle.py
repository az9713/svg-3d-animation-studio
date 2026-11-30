"""Evidence-bound final documentation and stop; never revise a creative candidate."""
from datetime import datetime,timezone
from pathlib import Path
import argparse,hashlib,json,zipfile
R=Path(__file__).resolve().parents[1];W=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('slug');args=ap.parse_args()
profile=json.loads((R/'checks/final-closure-profiles.json').read_text())[args.slug]
D=R/args.slug;Q=D/profile['output'];config=json.loads((Q/'media-config.json').read_text())
capfile=R/'FINAL-ITERATION-CAP.json';cap=json.loads(capfile.read_text());entry=next(p for p in cap['projects'] if p['slug']==args.slug)
assert not entry['final_cycle_closed'],'Already closed. Do not replay closure.'
media=json.loads((Q/'full-film-provenance.json').read_text());reviewpath=Q/'independent-review/verdict.json';review=json.loads(reviewpath.read_text())
identity=review['artifact_identity']
native=R/config['native'];movie=Q/'film.mp4'
assert sha(native)==config['native_sha256']==media['native_sha256']==identity['native_sha256']
assert sha(movie)==media['film_sha256']==identity['mp4_sha256']
assert sha(Q/'review-inputs.json')==identity['manifest_sha256']
assert media['strict_decode'] and media['browser']['ended'] and not media['browser']['muted']
assert media['frames']==config['frames'] and min(media['audio_source_correlations'])>.98
assert sha(R/config['audio'])==media['audio_sha256']
axes=['Identity','Form','Composition','Surface and light','Choreography']
scores={a:next(s['score'] for s in review['axes'] if s['axis']==a) for a in axes}
assert all(isinstance(s,int) and 0<=s<=5 for s in scores.values())
target_met=all(s>=5 for s in scores.values())
source=D/profile['source_archive']
if not source.exists():
    choices=list(D.rglob(Path(profile['source_archive']).name));assert len(choices)==1;source=choices[0]
assert sha(source)==profile['source_sha256']
with zipfile.ZipFile(source) as z:assert z.testzip() is None
raw=Q/'independent-review/verdict.md';text=raw.read_text(encoding='utf-8');fixes=[]
for ch in ['\u2014','\u2013','\u00d7','\u00b0','\u2264','\u2265','\u2019','\u201c','\u201d','\u2026','\u2192','\u00b5','\u00b1']:
    bad=ch.encode('utf-8').decode('cp1252',errors='replace');count=text.count(bad)
    if count:text=text.replace(bad,ch);fixes.append({'character':ch,'count':count})
for prefix in [str(W)+'\\',str(W).replace('\\','/')+'/']:text=text.replace(prefix,'')
assert 'C:\\Users\\' not in text and 'C:/Users/' not in text
public=Q/'independent-review/verdict-public.md';public.write_text(text,encoding='utf-8')
(Q/'independent-review/public-copy-receipt.json').write_text(json.dumps({'raw_sha256':sha(raw),'portable_sha256':sha(public),'encoding_repairs':fixes,'raw_preserved':True,'content_change':'None; path/punctuation presentation only.'},indent=2)+'\n')
scorefile=R/'checks/current-scoreboard.json';scoreboard=json.loads(scorefile.read_text());row=next(p for p in scoreboard['rows'] if p['slug']==args.slug)
before=row['scores'];oldversion=row['scored_revision'];doc=D/'FINAL-CHANGELOG.md';old=doc.read_text()
status='**Final cycle CLOSED and STOPPED under the one-iteration cap.** Artistic target '+('met' if target_met else 'not met')+'; physical scope '+profile['physical_status']+'. Earlier source-stage pending statements below are historical; the final parent section is authoritative.\n\n'
section='\n## Final parent media, independent assessment and stop\n\n'+profile['execution']+'\n\n'
section+=f"Final movie SHA-256 `{sha(movie)}`; native `{sha(native)}`. `full-film-provenance.json` binds the exact frame set, cached soundtrack, pixel correspondence, full strict decode and completed Chrome playback. It reports {media['browser']['totalVideoFrames']} video frames, {media['browser']['droppedVideoFrames']} drops and a nonzero audio analyser signal. This proves technical signal/playback, not perceptual listening or soundtrack aesthetics.\n\n"
section+='| Axis | Last completed film review | Final capped film |\n|---|---:|---:|\n'+'\n'.join(f'| {a} | {b} | {scores[a]} |' for a,b in zip(axes,before))+'\n\n'
section+=f'The preceding scored version was `{oldversion}`. These are independent assessments of different exact artifacts, not a controlled causal A/B study; no earlier score is inherited by the new source. The actual final review and its image/temporal evidence are `'+profile['output']+'/independent-review/verdict.md` and `.json`. The portable copy preserves raw review bytes separately and changes only path/punctuation presentation.\n\n'
section+=profile['coverage']+'\n\n**Retained physical/source/visual limits:** '+profile['retained_limits']+'\n\n'
section+='Any frame-based/playback/listening limits in the independent report remain explicit. Technical checks, counts and finite geometry tests do not substitute for artistic evidence or certify unmodeled anatomy, dynamics or unsampled time. Future-improvement suggestions in the review are discussion items only. **No further creative revision is authorized.**\n\n'
section+=f"Original verified source archive: `{source.relative_to(D)}`, SHA-256 `{sha(source)}`; CRC checked again at final closure. The exact current source, per-film histories, original released movie and test/control receipts remain preserved. Raw local records/packages may contain workstation paths; the source archive and indexed output files are not blanket public-distribution clearance. The Space receives the movie, stripped timeline image, technical receipt, portable review and current changelog. Existing reference/audio rights apply; no new provider request or generation occurred. Article quality reference: https://learn.chatgpt.com/guides/svg-3d-design.\n\n"
section+='Recreate media with the recorded native render settings/commands and the exact retained execution helpers, followed from the R2 root by:\n\n```powershell\npython checks/final_cycle_media.py '+str((Q/'media-config.json').relative_to(R)).replace('\\','/')+'\n```\n\nBlender5.3, FFmpeg/ffprobe, NumPy, Pillow and Playwright/Chrome are the media dependencies. Original source-build dependencies and licenses remain in the source-stage records above.\n'
assert '## Final parent media, independent assessment and stop' not in old
doc.write_text(status+old+'\n'+section,encoding='utf-8')
now=datetime.now(timezone.utc).isoformat()
inventory=[]
for p in sorted(Q.rglob('*')):
    if p.is_file() and p.name not in {'final-artifact-inventory.json','final-cycle-closure.json'} and p.suffix!='.pyc':inventory.append({'path':str(p.relative_to(D)).replace('\\','/'),'sha256':sha(p),'bytes':p.stat().st_size})
inventory += [{'path':str(source.relative_to(D)).replace('\\','/'),'sha256':sha(source),'bytes':source.stat().st_size},{'path':'FINAL-CHANGELOG.md','sha256':sha(doc),'bytes':doc.stat().st_size}]
(Q/'final-artifact-inventory.json').write_text(json.dumps({'native_sha256':sha(native),'scope':'Local final output/receipt inventory plus immutable source archive; not a public path-sanitization certificate.','files':inventory},indent=2)+'\n')
closure={'utc':now,'cycle_closed':True,'stop':'No further creative revision authorized.','scores':scores,'target_met':target_met,'physical_status':profile['physical_status'],'approval':'UNAPPROVED where any target or required physical scope is unmet.',
         'prior_whole_film_review':{'scored_revision':oldversion,'scores':before,'comparison':'Independent reviews of different artifacts; not a controlled causal A/B study.'},
         'native_sha256':sha(native),'film_sha256':sha(movie),'review_json_sha256':sha(reviewpath),'portable_review_sha256':sha(public),'changelog_sha256':sha(doc),'source_archive':str(source.relative_to(D)).replace('\\','/'),'source_archive_sha256':sha(source),'source_archive_crc_pass':True,'artifact_inventory_sha256':sha(Q/'final-artifact-inventory.json')}
(Q/'final-cycle-closure.json').write_text(json.dumps(closure,indent=2)+'\n')
entry.update(status='CLOSED; stopped under final cap; see retained target/physical gaps',final_render_complete=True,end_to_end_verified=True,independent_review_complete=True,documentation_complete=True,final_cycle_closed=True,final_scores=[scores[a] for a in axes],film_sha256=sha(movie),target_met=target_met,closure_receipt=str((Q/'final-cycle-closure.json').relative_to(R)).replace('\\','/'))
cap['updated_utc']=now;capfile.write_text(json.dumps(cap,indent=2)+'\n')
report={'path':str(reviewpath.relative_to(R)).replace('\\','/'),'sha256':sha(reviewpath)}
if not any(r['sha256']==report['sha256'] for r in row['distinct_independent_reports']):row['distinct_independent_reports'].append(report)
row.update(scores=[scores[a] for a in axes],scored_revision=entry['final_cycle']+' full film',working_revision='Final cycle CLOSED; no further creative revisions',recorded_art_assessments_including_baseline=1+len(row['distinct_independent_reports']),working_revision_whole_film_scores=[scores[a] for a in axes])
scoreboard['as_of_utc']=now;scorefile.write_text(json.dumps(scoreboard,indent=2)+'\n')
header='| Film | Identity | Form | Composition | Surface / light | Choreography | Recorded art reviews | Scored version |\n|---|---:|---:|---:|---:|---:|---:|---|\n'
table=header+'\n'.join('| '+' | '.join([r['film'],*map(str,r['scores']),str(r['recorded_art_assessments_including_baseline']),r['scored_revision']])+' |' for r in scoreboard['rows'])
(R/'checks/current-scoreboard.md').write_text('# Latest completed whole-film scores\n\n'+table+'\n\n'+scoreboard['iteration_count_definition']+'\n\nFinal capped cycles stop regardless of scores. Incomplete candidates do not inherit previous film scores.\n')
print(json.dumps(closure,indent=2))
