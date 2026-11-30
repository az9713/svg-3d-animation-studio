"""Clean exact-media packet for completed final films; no history or test claims."""
import argparse,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];W=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('config',type=Path);ap.add_argument('diagnostics',type=Path);ap.add_argument('inventory',type=Path);args=ap.parse_args()
config=json.loads(args.config.read_text());native=R/config['native'];Q=R/config['output'];D=native.parent
# Diagnostic paths are relative to the film root, even for nested frozen natives.
film_root=R/config['native'].split('/')[0]
media=json.loads((Q/'full-film-provenance.json').read_text());diag=json.loads(args.diagnostics.read_text())
assert sha(native)==config['native_sha256']==media['native_sha256']==diag['native_sha256']
assert sha(Q/'film.mp4')==media['film_sha256']
inventory=json.loads(args.inventory.read_text());assert inventory['native_sha256']==config['native_sha256']
def row(path,**kw):
    path=path.resolve();assert path.is_file(),path
    return {'path':str(path),'sha256':sha(path),**kw}
renders=[];families={}
for item in diag['renders']:
    p=film_root/item['path'];family=item.get('family','unassigned')
    r=row(p,family=family,view=item.get('view'),frame=item.get('frame'))
    renders.append(r);families.setdefault(family,[]).append(r['path'])
keys=sorted(set([*range(1,config['frames']+1,24),config['frames'],*config.get('keyframes',[])]))
ext=config.get('frame_extension','jpg')
reference_names=['woodland.webp','pelican.webp','museum-gallery.webp','storm-to-sunrise-v2.webp','volcano-wide-v2.webp']
if config['native'].startswith(('open-wide/','lantern-shoal/')):
    reference_names=['tide-pool.webp','moth.png',*reference_names]
packet={'scope':'Fresh independent review of exact complete delivered movie and supplied geometry diagnostics. No source, builder account, earlier scores, tests, logs or history supplied. Any uncovered construction stays explicitly unverified.',
        'film':row(Q/'film.mp4',fps=24,frames=config['frames'],duration_s=config['frames']/24,size=[1280,720]),
        'native':row(native,access='Hash bytes only; do not inspect source.'),
        'whole_timeline_atlases':[row(Q/n) for n in ['half-second-sequence.jpg','all-frames.jpg']],
        'full_size_keyframes':[row(Q/f'frames/frame-{f:04d}.{ext}',frame=f,time_s=(f-1)/24) for f in keys],
        'neutral_geometry_renders':renders,'construction_families':[{'name':k,'render_paths':v} for k,v in families.items()],
        'scene_inventory':row(args.inventory),
        'reference_images':[row(W/'article-art-direction'/n) for n in reference_names],
        'reference_authority':'Article exemplars calibrate craft and visual/temporal quality, not literal layout, counts, material identity or dimensions. Inspect RIGHT panels of woodland/pelican/tide-pool where supplied and actual timing of animated weather/volcano. Preserve the delivered medium: flat SVG/manuscript/cut-paper work need not become photoreal sculpture. Neutral/cutaway/colored diagnostic views are not production materials. Judge each medium on its coherent terms.',
        'rubric':row(W/'article-art-direction/rubric.json'),
        'axes':['Identity','Form','Composition','Surface and light','Choreography'],
        'scale':{'0':'broken','1':'generic','2':'developing','3':'resolved below strongest comparable reference','4':'matches strongest comparable article example','5':'demonstrably exceeds it with located film/reference evidence'},
        'scoring_rule':'Five independent whole-film axes, no averages or caps between axes. All-five target requires each at least5. Separately reconcile inventory and give construction appendix family scores/minimum, missing coverage and weakest3 from actual neutral renders; do not certify unseen scene construction.',
        'stranger_questions':['What is it?','How is it built: what supports it and what joins to what?','How is it used: what does a person or organism do with it?'],
        'review_instructions':'First record unaided visible story/payoff inference from actual movie before references. Inspect all decoded movieframes and dense every-frame proof interval(s), full-size keys, all supplied neutral views and actual references. Verify hashes, bind verdict to exact movie/native/packet, and state playback/listening and physical/anatomical coverage limits. Do not infer all-scene motion safety from visual samples or a source inventory.',
        'proof_intervals':config.get('proof_ranges',[]),
        'output':'Write only independent-review/verdict.md,verdict.json and evidence beneath this movie output directory. Do not modify source or media. Provide located evidence for each score, limitations and future discussion ideas.'}
(Q/'review-inputs.json').write_text(json.dumps(packet,indent=2)+'\n')
print(json.dumps({'packet':str(Q/'review-inputs.json'),'sha256':sha(Q/'review-inputs.json'),'neutral_views':len(renders),'families':list(families)},indent=2))
