"""Audit the user's capped deliverable, while keeping the original target separate."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,subprocess,zipfile

R=Path(__file__).resolve().parents[1];W=R.parents[1]
AXES=['Identity','Form','Composition','Surface and light','Choreography']
def sha(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def uploads(value):
    found=[]
    if isinstance(value,dict):
        if value.get('file_access_confirmed') and value.get('reference'):found.append(value)
        for item in value.values():found.extend(uploads(item))
    elif isinstance(value,list):
        for item in value:found.extend(uploads(item))
    return found

cap=load(R/'FINAL-ITERATION-CAP.json');state=load(R/'production-state.json')
rows=[];errors=[]
for entry in cap['projects']:
    slug=entry['slug'];D=R/slug
    row={'slug':slug,'cycle_closed':entry['final_cycle_closed']}
    try:
        for flag in ['final_cycle_closed','final_render_complete','end_to_end_verified','independent_review_complete','documentation_complete']:assert entry[flag],flag+' incomplete'
        closure_path=R/entry['closure_receipt'];Q=closure_path.parent;closure=load(closure_path)
        native=D/entry['native_relative_path'];movie=Q/'film.mp4';media=load(Q/'full-film-provenance.json');config=load(Q/'media-config.json')
        assert sha(native)==entry['candidate_native_sha256']==closure['native_sha256']==media['native_sha256']
        assert sha(movie)==entry['film_sha256']==closure['film_sha256']==media['film_sha256']
        assert sha(D/'FINAL-CHANGELOG.md')==closure['changelog_sha256']
        assert sha(Q/'independent-review/verdict.json')==closure['review_json_sha256']
        assert sha(Q/'independent-review/verdict-public.md')==closure['portable_review_sha256']
        if 'source_archive' in closure:
            source=D/closure['source_archive'];expected_source=closure['source_archive_sha256']
        else:
            special={
                'the-last-desk-lamp':('editable-source-r6.zip','3ce90efc714b40a03b66a856ca972570d5c52872eb8ce78129d35d07a0ba21f7'),
                'one-counterweight-short':('final-r3/editable-source-final-r3.zip','71e5d50c5ff7df2791dd80f7e8843a7f0dcbc6768cef43fb26a13e3a0a7c48d7')
            }
            relative,expected_source=special[slug];source=D/relative
        assert sha(source)==expected_source,'Source archive changed'
        with zipfile.ZipFile(source) as archive:assert archive.testzip() is None,'Source archive CRC failed'
        if 'artifact_inventory_sha256' in closure:
            snapshot=Q/'final-artifact-inventory.json';assert sha(snapshot)==closure['artifact_inventory_sha256']
            for item in load(snapshot)['files']:assert sha(D/item['path'])==item['sha256'],'Closure snapshot member changed: '+item['path']
        if 'local_source_bundle_sha256' in closure:
            assert sha(Q/closure['local_source_bundle'])==closure['local_source_bundle_sha256'],'Local bundle changed'
        assert media['strict_decode'] and media['browser']['ended'] and not media['browser']['muted']
        assert media['browser']['audio_analyser_peak']>.001 and min(media['audio_source_correlations'])>.98
        assert sha(R/config['audio'])==media['audio_sha256']
        assert (media['frames'],media['fps'],media['size'])==(config['frames'],24,[1280,720])
        extension=config.get('frame_extension','jpg');frames=sorted((Q/'frames').glob(f'frame-*.{extension}'))
        assert len(frames)==config['frames']
        assert [int(p.stem.split('-')[-1]) for p in frames]==list(range(1,config['frames']+1))
        assert len(media['source_frame_sha256'])==len(frames)
        for path in frames:assert sha(path)==media['source_frame_sha256'][path.name],path.name+' changed'
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(movie)]))
        video=next(s for s in probe['streams'] if s['codec_type']=='video');audio=next(s for s in probe['streams'] if s['codec_type']=='audio')
        assert (video['width'],video['height'],int(video['nb_read_frames']),video['r_frame_rate'])==(1280,720,config['frames'],'24/1')
        assert audio['channels']==2 and int(audio['sample_rate'])==48000
        for proof in media['proofs']:
            assert sha(Q/proof['file'])==proof['sha256'] and proof['frames']==48
        review=load(Q/'independent-review/verdict.json')
        identity=review.get('artifact_identity',review.get('bindings',review.get('hashes',{})))
        assert (identity.get('mp4_sha256') or identity.get('movie_sha256') or identity.get('film'))==sha(movie)
        assert (identity.get('native_sha256') or identity.get('native'))==sha(native)
        assert (identity.get('manifest_sha256') or identity.get('packet_sha256') or identity.get('manifest'))==sha(Q/'review-inputs.json')
        scores=review.get('axes',review.get('scores'))
        actual_scores=[next(s['score'] for s in scores if s['axis']==axis) for axis in AXES]
        assert actual_scores==entry['final_scores']==[closure['scores'][a] for a in AXES]
        assert all(s>=5 for s in actual_scores)==entry['target_met']==closure['target_met']
        refs=[]
        for path in Q.glob('space*receipt*.json'):refs.extend(uploads(load(path)))
        space=load(Q/'space-closure-receipt.json');assert space['readback_verified']
        assert space['page_id']=='PRIVATE_REFERENCE_REMOVED'
        for required in [sha(movie),sha(D/'FINAL-CHANGELOG.md'),sha(Q/'independent-review/verdict-public.md'),sha(Q/'full-film-provenance.json')]:
            assert any(item['sha256']==required for item in refs),'Missing confirmed Space file binding '+required
        old=next(p for p in state['projects'] if p['slug']==slug);original=W/old['source']/'film.mp4'
        assert sha(original)==old['baseline_film_sha256'],'Original movie changed'
        row.update(verified=True,scores=actual_scores,target_met=entry['target_met'],native_sha256=sha(native),film_sha256=sha(movie),frame_count=len(frames),source_audio_sha256=media['audio_sha256'],space_movie_reference=next(item['reference'] for item in refs if item['sha256']==sha(movie)),original_movie_unchanged=True,limitations='See preserved independent review and physical/source failures; technical playback is not perceptual audio or universal physics approval.')
    except Exception as exc:
        row.update(verified=False,error=str(exc));errors.append({'slug':slug,'error':str(exc)})
    rows.append(row)
result={'recorded_utc':datetime.now(timezone.utc).isoformat(),'scope':'Final capped delivery audit. Original quality target is reported separately; capped completion never relabels unapproved films as passing.',
        'cap_stop_condition_satisfied':len(rows)==7 and not errors,'verified_final_cycles':sum(r.get('verified',False) for r in rows),
        'original_all_five_goal_met':len(rows)==7 and not errors and all(r['target_met'] for r in rows),
        'verified_all_five_target_count':sum(r.get('target_met',False) for r in rows),'rows':rows,'errors':errors}
(R/'checks/final-delivery-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
if errors:raise SystemExit(2)
