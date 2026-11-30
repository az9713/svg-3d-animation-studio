"""Prepare sanitized final editions without changing frozen development evidence.

Usage: python tools/export_final_seven.py LOCAL_R2_ROOT STAGING_DIRECTORY
Large evidence and render sequences are release assets; editable sources live in Git.
"""
from pathlib import Path, PurePosixPath
import argparse, collections, gzip, hashlib, html, io, json, os, re, socket
import struct, subprocess, zipfile
from PIL import Image
import zstandard

REPO = Path(__file__).resolve().parents[1]
TAG = 'seven-films-final-capped'
REMOTE = 'https://github.com/az9713/svg-3d-animation-studio'
TITLES = dict(zip(
    ['lantern-shoal','ocean-downstairs','open-wide','one-more-tap','chance-of-fingers','the-last-desk-lamp','one-counterweight-short'],
    ['Lantern Shoal','An Ocean Downstairs','Open Wide, Your Majesty','One More Tap','A Chance of Fingers','The Last Desk Lamp','One Counterweight Short']))
TEXT = {'.py','.ps1','.json','.jsonl','.md','.txt','.log','.csv','.svg','.html','.css','.yml','.yaml','.ass','.obj','.mtl'}

def digest(b): return hashlib.sha256(b).hexdigest()
def dump(p, d):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def read(p): return json.loads(p.read_bytes())
def unpack(b):
    if b.startswith(b'\x28\xb5\x2f\xfd'):
        with zstandard.ZstdDecompressor().stream_reader(b) as f: return f.read(),True
    if b.startswith(b'\x1f\x8b'): return gzip.decompress(b),True
    return b,False

class Privacy:
    def __init__(self, r2):
        self.workspace=r2.parents[1]
        self.identities=[v for v in [os.environ.get('USERNAME',''),socket.gethostname()] if len(v)>3]
        self.account=re.compile(r'https://chatgpt\.com/(?:space|c)/[^\s\)\]"<>]+|library-file:[A-Za-z0-9_:-]+|page_[0-9a-f]{20,}|user-[A-Za-z0-9_-]{16,}')
        self.home=re.compile(r'''[A-Za-z]:[/\\]+Users[/\\]+[^/\\\s"'\x00,;]+''',re.I)
        self.secret=re.compile(rb'(?<![A-Za-z0-9_-])(?:github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{25,}|sk-[A-Za-z0-9_-]{25,}|AKIA[A-Z0-9]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)')
    def text(self,t,redact_emails=True):
        # Cover ordinary paths and JSON/string escaped spellings, longest first.
        variants={str(self.workspace),self.workspace.as_posix()}
        for v in sorted(variants,key=len,reverse=True):
            for n in [4,2,1]:t=t.replace(v.replace('\\','\\'*n),'__WORKSPACE__')
        if 'users' in t.lower():t=self.home.sub('__LOCAL_HOME__',t)
        if any(s in t for s in ['chatgpt.com','library-file:','page_','user-']):t=self.account.sub('PRIVATE_REFERENCE_REMOVED',t)
        for v in self.identities:
            if v.lower() in t.lower():t=re.sub(r'(?<![A-Za-z0-9])'+re.escape(v)+r'(?![A-Za-z0-9])','LOCAL_IDENTITY',t,flags=re.I)
        if redact_emails and '@' in t:t=re.sub(r'[A-Za-z0-9_.+%-]+@[A-Za-z0-9.-]+\.(?:com|net|org|edu|io|ai|co|uk|gov|in|ca|us)\b','contact-removed',t)
        return t
    def audit(self,b,name):
        if any(v in b for v in [b'github_pat_',b'ghp_',b'gho_',b'ghu_',b'ghs_',b'ghr_',b'sk-',b'AKIA',b'PRIVATE KEY']):assert not self.secret.search(b),('credential signature',name)
        lower=b.lower()
        if b'api' in lower or b'authorization' in lower:
            assert not re.search(rb'''(?i)(?:xi-api-key|api[_-]?key|authorization)["']?\s*[:=]\s*["'](?:Bearer\s+)?[A-Za-z0-9_-]{24,}["']''',b),('literal credential field',name)
        s=None
        if b'users' in lower:
            s=b.decode('utf-8',errors='ignore');assert not self.home.search(s),('private home path',name)
        if any(v in b for v in [b'chatgpt.com',b'library-file:',b'page_',b'user-']):
            s=s if s is not None else b.decode('utf-8',errors='ignore');assert not self.account.search(s),('private account reference',name)
        for v in self.identities:
            if v.lower().encode() in lower:
                s=s if s is not None else b.decode('utf-8',errors='ignore')
                assert not re.search(r'(?<![A-Za-z0-9])'+re.escape(v)+r'(?![A-Za-z0-9])',s,re.I),('private identity',name)
    def clean(self,b,name):
        ext=Path(name).suffix.lower()
        if ext in {'.blend','.blend1','.blend2'}:
            raw,compressed=unpack(b)
            # Native C-string fields retain their lengths and block addresses.
            pattern=rb'[A-Za-z]:[/\\]+Users[/\\]+[^\x00\r\n]+'
            def field(m):
                tail=re.split(rb'[/\\]',m.group())[-1]
                v=b'//'+tail
                return v[:len(m.group())].ljust(len(m.group()),b'\x00')
            raw=re.sub(pattern,field,raw,flags=re.I)
            for v in self.identities:
                raw=re.sub(rb'(?<![A-Za-z0-9])'+re.escape(v.encode())+rb'(?![A-Za-z0-9])',lambda m:b'x'*len(m.group()),raw,flags=re.I)
            raw=re.sub(rb'https://chatgpt\.com/(?:space|c)/[^\x00\r\n ]+|library-file:[A-Za-z0-9_:-]+|page_[0-9a-f]{20,}',lambda m:b'x'*len(m.group()),raw)
            self.audit(raw,name)
            return zstandard.ZstdCompressor(level=3).compress(raw) if compressed else raw
        if ext=='.png':
            # Preserve pixel-compressed IDAT and all color chunks, remove only metadata.
            assert b.startswith(b'\x89PNG\r\n\x1a\n'),name
            out=bytearray(b[:8]);i=8
            while i<len(b):
                n=int.from_bytes(b[i:i+4],'big');typ=b[i+4:i+8];end=i+12+n
                if typ not in {b'tEXt',b'zTXt',b'iTXt',b'eXIf'}:out.extend(b[i:end])
                i=end
            b=bytes(out)
        elif ext in {'.jpg','.jpeg'}:
            out=bytearray(b[:2]);i=2
            while i<len(b):
                assert b[i]==255,name
                typ=b[i+1]
                if typ in (0xda,0xd9):out.extend(b[i:]);break
                n=int.from_bytes(b[i+2:i+4],'big');end=i+2+n
                if typ not in (0xfe,0xe1,0xed):out.extend(b[i:end])
                i=end
            b=bytes(out)
        elif ext=='.gz':
            # Some 16-MiB receipts expand beyond 1 GiB. Stream complete records.
            output=io.BytesIO()
            with gzip.GzipFile(fileobj=io.BytesIO(b),mode='rb') as src, gzip.GzipFile(fileobj=output,mode='wb',mtime=0,compresslevel=3) as dst:
                for line in src:
                    t=self.text(line.decode('utf-8'));clean=t.encode('utf-8');self.audit(clean,name);dst.write(clean)
            return output.getvalue()
        elif ext in TEXT:
            try:t=b.decode('utf-8-sig')
            except UnicodeDecodeError:t=b.decode('cp1252',errors='replace')
            t=self.text(t,redact_emails=ext not in {'.py','.ps1'});b=t.encode('utf-8')
            if ext=='.json':json.loads(b)
            if ext=='.py':compile(b,name,'exec')
        self.audit(gzip.decompress(b) if ext=='.gz' else b,name)
        return b

def native_paths(value):
    if isinstance(value,dict):
        for k,v in value.items():
            if k=='path' and isinstance(v,str):yield v
            else:yield from native_paths(v)
    elif isinstance(value,list):
        for v in value:yield from native_paths(v)

def make_project(r2,stage,p,privacy):
    slug=p['slug'];title=TITLES[slug];root=r2/slug
    cached=stage/(slug+'-export-row.json')
    if cached.is_file():
        result=read(cached)
        assert (stage/result['archive']).stat().st_size==result['archive_bytes']
        print('Already exported: '+slug,flush=True)
        return result
    final=r2/Path(p['closure_receipt']).parent;cl=read(r2/p['closure_receipt'])
    if slug=='the-last-desk-lamp':archive=root/'editable-source-r6.zip'
    elif slug=='one-counterweight-short':archive=root/'final-r3/editable-source-final-r3.zip'
    else:archive=root/cl['source_archive']
    dest=REPO/'projects'/slug/'updates/article-standard-final'; dest.mkdir(parents=True,exist_ok=True)
    full=stage/slug;full.mkdir(parents=True,exist_ok=True)
    rows=[];seen={};skipped=[]
    def add(name,data,origin,force_git=False):
        assert not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts
        if name in seen:return
        if name.endswith(('.blend1','.blend2','.pyc')) or '__pycache__' in name or Path(name).name in {'.env','credentials.json'}:
            skipped.append({'path':name,'reason':'backup/cache/credential container excluded'});return
        b=privacy.clean(data,name);target=full/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
        # Bulk historical raster sequences and very large tables stay in the verified release.
        parts=PurePosixPath(name).parts
        source=name.startswith('source/')
        bulky=(any(v in parts for v in ['frames','decoded','snapshots','execution-initial']) or len(b)>40*1024*1024)
        keep=force_git or (not bulky and (not source or Path(name).suffix.lower() in TEXT|{'.blend','.png','.jpg','.jpeg','.mp3','.wav','.gz','.obj'}))
        if keep:
            d=dest/name;d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(b)
        row={'path':name,'original_sha256':digest(data),'export_sha256':digest(b),'bytes':len(b),'privacy_transformed':data!=b,'storage':'git-and-release' if keep else 'release','origin':origin}
        rows.append(row);seen[name]=row
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        for info in z.infolist():
            if not info.is_dir():add('source/'+info.filename,z.read(info),'frozen-source-archive')
    # Exact final native, even when archive root contains historical candidates.
    native=root/p['native_relative_path']
    assert digest(native.read_bytes())==p['candidate_native_sha256']
    add('source/FINAL-SCENE.blend',native.read_bytes(),'final-reviewed-native',True)
    config=read(final/'media-config.json')
    audio=r2/config['audio'];add('audio/final-mix.wav',audio.read_bytes(),'final-reviewed-audio',True)
    # Preserve original stems/provenance omitted by a compact source-stage archive.
    if (root/'audio').is_dir():
        for f in (root/'audio').rglob('*'):
            if f.is_file() and f.suffix in {'.wav','.mp3','.json','.md'}:add('audio/stems/'+f.relative_to(root/'audio').as_posix(),f.read_bytes(),'retained-audio',True)
    for f in final.rglob('*'):
        if not f.is_file() or f.suffix=='.zip' or 'source-project' in f.relative_to(final).parts:continue
        rel=f.relative_to(final).as_posix()
        if f.suffix.lower() not in TEXT|{'.jpg','.jpeg','.png','.mp4'}:continue
        if 'space' in f.name.lower():continue
        name=rel if len(f.relative_to(final).parts)==1 and f.suffix in {'.mp4','.jpg'} else 'evidence/'+rel
        add(name,f.read_bytes(),'final-output')
    # Current independent review images are sometimes outside the final-output directory.
    review=read(final/'review-inputs.json')
    for kind in ['neutral_geometry_renders','diagnostic_color_renders','full_size_keyframes']:
        for i,item in enumerate(review.get(kind,[])):
            for raw in native_paths(item):
                f=Path(raw)
                if f.is_file():add(f'evidence/review-images/{kind}/{i:03d}-{f.name}',f.read_bytes(),'exact-review-input',True)
    for f in root.glob('*'):
        if f.suffix in {'.md','.py','.ps1','.svg','.json','.png','.jpg'} and f.name not in {'HANDOVER.md','JOURNAL.md'}:
            add('development/'+f.name,f.read_bytes(),'per-film-development-history',True)
    if (root/'references').is_dir():
        for f in (root/'references').rglob('*'):
            if f.is_file() and f.suffix in TEXT|{'.png','.jpg','.jpeg'}:
                add('development/references/'+f.relative_to(root/'references').as_posix(),f.read_bytes(),'design-input-reference',True)
    add('FINAL-CHANGELOG.md',(root/'FINAL-CHANGELOG.md').read_bytes(),'final-change-history',True)
    # Site surface is deliberately small; native inputs and raw receipts are Git/release downloads.
    score=' / '.join(map(str,p['final_scores']))
    readme=f'''# {title} — final capped edition\n\n[Watch this edition](index.html) · [Full source and evidence archive]({REMOTE}/releases/download/{TAG}/{slug}-final-source-and-evidence.zip)\n\nFinal scores, out of 5: **{score}**, ordered Identity / Form / Composition / Surface and light / Choreography. The all-five target was not achieved. One final creative iteration was authorized, completed and stopped. Remaining physical/artistic failures are retained in the [changelog](FINAL-CHANGELOG.md) and independent review.\n\n## Included material\n\n`source/` retains the original edition-specific layout, editable SVGs, builders, cached audio, assets and native scenes. **`source/FINAL-SCENE.blend` is the final reviewed scene**; other scenes are clearly historical. `audio/final-mix.wav` is the actual final soundtrack. `evidence/` preserves technical playback, source inventories, fresh independent evaluation and native diagnostic images. `development/` retains scripts, story/production notes and changes.\n\nThe full release ZIP additionally contains large measured tables, historical raster evidence and every final rendered source frame. `PUBLICATION-MANIFEST.json` maps every exported member to its original and public SHA-256 and declares Git/release storage. No new creative edits or new paid generation were performed for publication.\n\n## Privacy and evidence identity\n\nPublication copies remove private workstation paths, account links and raster metadata. Native C-string fields are sanitized without changing block sizes. Original receipt hashes continue to identify the frozen originals; they do not falsely identify a redacted copy. Use each manifest row's export hash for the public bytes. The movie is unchanged and matches its original final SHA-256: `{p['film_sha256']}`. Native equivalence has its own sampled source-data verification; it is not a continuous-time physics pass.\n\n## Reproduction\n\nUse Blender 5.3 and the dependency/version/license records in the source edition. The complete source-build instructions are retained in its README, SOURCE, rebuild and changelog files. Reproduce only in a fresh extracted copy; never overwrite frozen receipts. For quick inspection, open `source/FINAL-SCENE.blend` with automatic Python execution disabled and use its saved camera, frame range and rendering settings. Do not rebuild historical scene seeds when inspecting the final edition.\n\nHistorical review helper scripts with a `__WORKSPACE__` path are redacted development records; supply your own local root before replaying those helpers. They are not the edition's source builder. Cached ElevenLabs stems need no API key. The established SVG/design → local Blender → cached audio → FFmpeg workflow is preserved.\n\nThe independent artistic assessments are frame-based. Full technical playback/audio-signal checks are separate from perceptual listening and do not certify anatomical or physical correctness.\n'''
    add('README.md',readme.encode(),'publication-guide',True)
    proofs=[x['path'] for x in rows if x['path'].startswith('proof-') and x['path'].endswith('.mp4')]
    links=''.join(f'<a href="{html.escape(n)}">{html.escape(n)}</a> · ' for n in proofs)
    page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — final edition</title><style>body{{background:#10171b;color:#e8e4da;font:18px/1.6 system-ui;max-width:1100px;margin:35px auto;padding:24px}}video,img{{width:100%}}a{{color:#b8dcf2}}</style><a href="../../../../">Studio</a> · <a href="../../">Earlier edition</a><h1>{title}</h1><p>Final capped iteration · sound · scores {score}/5</p><video controls playsinline preload="metadata" poster="half-second-sequence.jpg" src="film.mp4"></video><p><a href="README.html">Source and development guide</a> · <a href="{REMOTE}/tree/main/projects/{slug}/updates/article-standard-final">All committed sources and receipts</a> · <a href="{REMOTE}/releases/download/{TAG}/{slug}-final-source-and-evidence.zip">Complete source/evidence ZIP</a></p><p>{links}</p><h2>What changed and what remains</h2><p>See the <a href="FINAL-CHANGELOG.html">per-film change log</a>. The all-five artistic target remains unmet; retained physical failures are documented.</p><img src="half-second-sequence.jpg" alt="Final film timeline"></html>'''
    add('index.html',page.encode(),'publication-player',True)
    # Manifest self-integrity is intentionally outside its own member list.
    manifest={'project':slug,'title':title,'final_cycle':p['final_cycle'],'scores':p['final_scores'],'dimension_order':['Identity','Form','Composition','Surface and light','Choreography'],'target_met':False,'original_native_sha256':p['candidate_native_sha256'],'original_final_film_sha256':p['film_sha256'],'files':rows,'excluded':skipped,'self_excluded':True,'privacy':'Separate redacted publication copies; original receipt hashes preserved; see export_sha256.','release_asset':f'{slug}-final-source-and-evidence.zip'}
    dump(dest/'PUBLICATION-MANIFEST.json',manifest);dump(full/'PUBLICATION-MANIFEST.json',manifest)
    asset=stage/f'{slug}-final-source-and-evidence.zip'
    with zipfile.ZipFile(asset,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for f in sorted(full.rglob('*')):
            if f.is_file():z.write(f,f.relative_to(full).as_posix())
    with zipfile.ZipFile(asset) as z:assert z.testzip() is None
    result={'slug':slug,'title':title,'edition':f'projects/{slug}/updates/article-standard-final','scores':p['final_scores'],'movie_sha256':p['film_sha256'],'public_native_sha256':seen['source/FINAL-SCENE.blend']['export_sha256'],'original_native_sha256':p['candidate_native_sha256'],'archive':asset.name,'archive_bytes':asset.stat().st_size,'archive_sha256':hashlib.file_digest(asset.open('rb'),'sha256').hexdigest(),'members':len(rows)+1,'git_members':sum(x['storage']=='git-and-release' for x in rows)+1}
    print(json.dumps(result),flush=True)
    dump(cached,result)
    return result

def main():
    a=argparse.ArgumentParser();a.add_argument('r2',type=Path);a.add_argument('stage',type=Path);args=a.parse_args()
    r2=args.r2.resolve();stage=args.stage.resolve();stage.mkdir(parents=True,exist_ok=True)
    privacy=Privacy(r2);cap=read(r2/'FINAL-ITERATION-CAP.json')
    assert len(cap['projects'])==7 and all(x['final_cycle_closed'] for x in cap['projects'])
    rows=[make_project(r2,stage,p,privacy) for p in cap['projects']]
    production=REPO/'production/final-seven';production.mkdir(parents=True,exist_ok=True)
    for name in ['FINAL-ASSESSMENT.md','FINAL-CHANGELOG-INDEX.md','REPLAY.md']:
        t=privacy.text((r2/name).read_text(encoding='utf-8'))
        # These documents were written from the R2 root, map local film links to public editions.
        for slug in TITLES:t=t.replace(']('+slug+'/','](../../projects/'+slug+'/updates/article-standard-final/development/')
        (production/name).write_text(t,encoding='utf-8')
    for name in ['final-delivery-audit.json','original-movie-preservation.json','final-stop-report.json']:
        b=privacy.clean((r2/'checks'/name).read_bytes(),name);(production/name).write_bytes(b)
    image=privacy.clean((r2/'checks/final-overview/seven-final-films.jpg').read_bytes(),'overview.jpg');(production/'overview.jpg').write_bytes(image)
    report={'tag':TAG,'projects':rows,'all_five_target_count':0,'creative_changes_for_publication':False,'privacy_export_complete':True,'originals_untouched':True}
    dump(REPO/'publication/final-seven-release.json',report);dump(stage/'export-result.json',report)

if __name__=='__main__':main()
