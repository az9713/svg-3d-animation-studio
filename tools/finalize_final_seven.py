"""Seal the public editions after read-only native comparisons pass."""
from pathlib import Path
import argparse, hashlib, html, json, re, shutil, zipfile
from export_final_seven import Privacy, REPO, TAG, TITLES, REMOTE, dump, read, digest, TEXT

def main():
    ap=argparse.ArgumentParser();ap.add_argument('r2',type=Path);ap.add_argument('stage',type=Path);a=ap.parse_args()
    r2=a.r2.resolve();stage=a.stage.resolve();privacy=Privacy(r2)
    cap=read(r2/'FINAL-ITERATION-CAP.json');report=read(REPO/'publication/final-seven-release.json')
    for item in report['projects']:
        slug=item['slug'];root=r2/slug;dest=REPO/item['edition'];full=stage/slug
        manifest=read(dest/'PUBLICATION-MANIFEST.json');seen={x['path'] for x in manifest['files']}
        def add(name,b,origin,replace=False):
            if name in seen and not replace:return
            clean=privacy.clean(b,name)
            for d in [dest,full]:
                p=d/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(clean)
            row={'path':name,'original_sha256':digest(b),'export_sha256':digest(clean),'bytes':len(clean),'privacy_transformed':b!=clean,'storage':'git-and-release','origin':origin}
            if name in seen:
                index=next(i for i,x in enumerate(manifest['files']) if x['path']==name);manifest['files'][index]=row
            else:manifest['files'].append(row)
            seen.add(name)
        frozen=next(x for x in cap['projects'] if x['slug']==slug)
        closure=read(r2/frozen['closure_receipt'])
        name='editable-source-r6.zip' if slug=='the-last-desk-lamp' else 'final-r3/editable-source-final-r3.zip' if slug=='one-counterweight-short' else closure['source_archive']
        archive=root/name
        # Reapply the final source-code privacy rules, preserving Python matrix operators.
        with zipfile.ZipFile(archive) as z:
            for member in z.namelist():
                if member.endswith(('.py','.ps1')):add('source/'+member,z.read(member),'frozen-source-archive',replace=True)
        receipt=read(stage/(slug+'-native-equivalence.json'))
        assert receipt['passed'] and receipt['public_native_sha256']==item['public_native_sha256']
        add('receipts/public-native-equivalence.json',json.dumps(receipt,indent=2).encode(),'publication-native-control')
        # Supplement early cached exports with small screenplay/provenance/reference inputs.
        for f in root.glob('*'):
            if f.is_file() and f.suffix in {'.md','.py','.ps1','.svg','.json','.png','.jpg'} and f.name not in {'HANDOVER.md','JOURNAL.md'}:
                add('development/'+f.name,f.read_bytes(),'per-film-development-history',replace=f.suffix in {'.py','.ps1'})
        if (root/'references').is_dir():
            for f in (root/'references').rglob('*'):
                if f.is_file() and f.suffix in TEXT|{'.png','.jpg','.jpeg','.webp'}:
                    add('development/references/'+f.relative_to(root/'references').as_posix(),f.read_bytes(),'design-input-reference')
        # A standalone source-native manifest binds the final scene separately from historical scenes.
        primary={'native':'source/FINAL-SCENE.blend','public_sha256':item['public_native_sha256'],'evaluated_original_sha256':item['original_native_sha256'],'film':'film.mp4','film_sha256':item['movie_sha256'],'audio':'audio/final-mix.wav','equivalence_receipt':'receipts/public-native-equivalence.json','source_build_instructions':'Edition-specific source/ README, SOURCE, rebuild scripts and FINAL-CHANGELOG.md. Preserve original folder structure; use fresh output directories.'}
        add('FINAL-EDITION.json',json.dumps(primary,indent=2).encode(),'publication-primary-selection')
        # Keep bulk decoded/source raster sequences out of Git without discarding evidence.
        # All remain in the complete release archive and keep their existing public hashes.
        for row in manifest['files']:
            parts=Path(row['path']).parts
            bulk=any('frames' in v.lower() or v in {'decoded','snapshots','execution-initial'} for v in parts[:-1])
            if bulk and row['origin'] in {'final-output','frozen-source-archive'} and Path(row['path']).suffix.lower() in {'.jpg','.png','.jpeg','.webp'}:
                row['storage']='release'
                f=dest/row['path']
                if f.is_file():
                    assert f.resolve().is_relative_to(dest.resolve())
                    f.unlink()
        if slug=='chance-of-fingers':
            add('FINAL_ITERATION_CHANGELOG.md',(root/'FINAL_ITERATION_CHANGELOG.md').read_bytes(),'publication-linked-history-alias')
        dump(dest/'PUBLICATION-MANIFEST.json',manifest);dump(full/'PUBLICATION-MANIFEST.json',manifest)
        asset=stage/item['archive']
        with zipfile.ZipFile(asset,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
            for f in sorted(full.rglob('*')):
                if f.is_file():z.write(f,f.relative_to(full).as_posix())
        item.update(archive_bytes=asset.stat().st_size,archive_sha256=hashlib.file_digest(asset.open('rb'),'sha256').hexdigest(),members=len(manifest['files'])+1,git_members=sum(x['storage']=='git-and-release' for x in manifest['files'])+1,native_equivalence_passed=True)
        dump(stage/(slug+'-export-row.json'),item)
        print('Sealed '+slug,flush=True)
    production=REPO/'production/final-seven';refs=production/'references';refs.mkdir(parents=True,exist_ok=True)
    article=r2.parents[1]/'article-art-direction'
    for name in ['rubric.json','media.json','media-verification.json','moth-icon.svg','moth.png','tide-pool.webp','woodland.webp','pelican.webp','museum-gallery.webp','storm-to-sunrise-v2.webp','volcano-wide-v2.webp']:
        f=article/name
        (refs/name).write_bytes(privacy.clean(f.read_bytes(),name))
    (refs/'README.md').write_text('''# Artistic calibration references\n\nSource: [OpenAI SVG & 3D Design guide](https://learn.chatgpt.com/guides/svg-3d-design). These pinned examples are retained for comparative critique and identification of the five artistic dimensions. OpenAI/individual creators retain their rights; inclusion does not grant ownership or a new redistribution license. See media.json for source URLs and the rubric for the original observations.\n\nThis article rubric supersedes the earlier Getty AAT forecasting rubric for these reviews. AAT supplied concept-search categories, not the artistic quality standard used here.\n''',encoding='utf-8')
    shared=production/'tools';shared.mkdir(exist_ok=True)
    for name in ['render_final_cycle.py','final_cycle_media.py','prepare_final_review.py','close_final_cycle.py','audit_final_delivery.py','build_final_report.py','build_final_overview.py']:
        f=r2/'checks'/name
        (shared/name).write_bytes(privacy.clean(f.read_bytes(),name))
    # Publish link-safe document copies; frozen text remains in per-project development records.
    for name in ['FINAL-ASSESSMENT.md','FINAL-CHANGELOG-INDEX.md']:
        text=privacy.text((r2/name).read_text(encoding='utf-8'))
        def link(m):
            label,target=m.group(1),m.group(2)
            if ':' in target or target.startswith('#'):return m.group()
            for slug in TITLES:
                if target.startswith(slug+'/'):
                    file='FINAL-CHANGELOG.md' if 'CHANGELOG' in target else 'evidence/final-cycle-closure.json'
                    return f'[{label}]({REMOTE}/blob/main/projects/{slug}/updates/article-standard-final/{file})'
            if target.startswith('checks/'):target=Path(target).name
            if (production/target).is_file():return f'[{label}]({target})'
            return f'[{label}]({REMOTE}/tree/main/production/final-seven)'
        text=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,text)
        (production/name).write_text(text,encoding='utf-8')
    rows='\n'.join('| ['+x['title']+'](../../'+x['edition']+'/) | '+' | '.join(map(str,x['scores']))+' | [Sources](../../'+x['edition']+'/README.md) |' for x in report['projects'])
    guide=f'''# Seven final film editions\n\n[Watch all seven on the studio website](https://az9713.github.io/svg-3d-animation-studio/production/final-seven/README.html) · [Complete source and evidence downloads]({REMOTE}/releases/tag/{TAG})\n\nEach film received one last creative iteration, then stopped at the user's limit. **0/7 reached 5 on every axis.** The published records retain the remaining failures; delivery checks do not make a failed physical or artistic result pass. No further creative changes were made for publication.\n\n![Seven final films](overview.jpg)\n\n| Film | Identity | Form | Composition | Surface/light | Choreography | Development |\n|---|---:|---:|---:|---:|---:|---|\n{rows}\n\n## Find the evidence\n\nEach edition contains the unchanged final MP4, sound and proof excerpts, SVG/design and native Blender sources, cached ElevenLabs stems and provenance, complete change log, independent evaluation, native diagnostic images and execution receipts. Source archives preserve their edition-specific layouts. Full raw frames and large tables are in seven GitHub release ZIPs; each ZIP has a complete PUBLICATION-MANIFEST.json with original/public hashes and Git/release storage. The exact final native is always source/FINAL-SCENE.blend.\n\nEarlier released editions remain in place and in Git history. The homepage now points to the updated editions. [Final assessment](FINAL-ASSESSMENT.md), [change index](FINAL-CHANGELOG-INDEX.md), [replay guidance](REPLAY.md), [original audit](final-delivery-audit.json), [original preservation](original-movie-preservation.json), [rubric](references/rubric.json) and [reference attribution](references/README.md).\n\n## Workflow and limits\n\nThe established SVG/design → local Blender → cached ElevenLabs audio → FFmpeg → technical playback and independent review workflow is retained. Source-builder instructions and dependencies remain with each edition. Shared execution/verification helpers are in tools/. No new paid generation or creative repairs occurred for publication. Original receipts identify the frozen originals; public export hashes identify the sanitized copies. Read-only native comparisons cover geometry, materials, packed assets, camera/render settings and evaluated motion at seven times. They are not full source rebuilds or continuous-time physics certificates. Frame-based art reviews do not claim perceptual listening acceptance.\n\nThe five dimensions come from the article-calibrated rubric, distinct from the earlier Getty AAT concept-search forecasts: Identity measures expressive specificity; Form measures designed shapes and attachments; Composition measures focal hierarchy; Surface/light measures tangible or deliberately graphic treatment; Choreography measures change through time. Four matches the strongest comparable article example; five requires demonstrated exceedance. See the assessments for evidence and before/after scores.\n'''
    (production/'README.md').write_text(guide,encoding='utf-8')
    top=REPO/'README.md';text=top.read_text(encoding='utf-8')
    for slug in TITLES:text=text.replace(f'https://az9713.github.io/svg-3d-animation-studio/projects/{slug}/)',f'https://az9713.github.io/svg-3d-animation-studio/projects/{slug}/updates/article-standard-final/)')
    marker='[Seven updated films, source packages, changes and evaluations](production/final-seven/README.md)'
    if marker not in text:text=text.replace('# Animation Studio','# Animation Studio\n\n'+marker,1)
    top.write_text(text,encoding='utf-8')
    home=REPO/'index.html';text=home.read_text(encoding='utf-8')
    for slug in TITLES:
        text=text.replace(f'href="projects/{slug}/"',f'href="projects/{slug}/updates/article-standard-final/"')
        text=text.replace(f'href="projects/{slug}/README.html"',f'href="projects/{slug}/updates/article-standard-final/README.html"')
        text=text.replace(f'src="projects/{slug}/screening/poster.jpg"',f'src="projects/{slug}/updates/article-standard-final/half-second-sequence.jpg"')
    if 'production/final-seven/README.html' not in text:text=text.replace('<h1>Animation Studio</h1>','<h1>Animation Studio</h1><p><a href="production/final-seven/README.html">Seven updated films — watch, compare, inspect sources and evaluations</a></p>',1)
    home.write_text(text,encoding='utf-8')
    report['public_native_equivalence_passed_count']=7
    dump(REPO/'publication/final-seven-release.json',report);dump(stage/'export-result.json',report)
    print('FINAL_SEVEN_PUBLIC_EDITIONS_SEALED',flush=True)

if __name__=='__main__':main()
