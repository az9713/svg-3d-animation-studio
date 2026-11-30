from pathlib import Path
import json
out=Path(r'__WORKSPACE__\film-atlas\article-standard-r2\open-wide\final-cycle-r3\independent-review')
repls={'All57':'All 57','all57':'all 57','to384':'to 384','all384':'all 384','all26':'all 26','All18':'All 18','all18':'all 18','All49':'All 49','all49':'all 49','11roots':'11 roots','all11':'all 11','contains15':'contains 15','contains1453':'contains 1453','at24fps':'at 24 fps','16consecutive24-frame':'16 consecutive 24-frame','16 consecutive24-frame':'16 consecutive 24-frame','26 supplied1280':'26 supplied 1280','with26':'with 26','and48':'and 48','48kHz':'48 kHz','Stereo48':'Stereo 48','stereo48':'stereo 48','at0.5':'at 0.5','through~3':'through ~3','by~3.5':'by ~3.5','around1':'around 1','Minimum among supplied scored groups:3':'Minimum among supplied scored groups: 3','minimum:unverified':'minimum: unverified','Weakest3':'Weakest 3','relevance:knight':'relevance: knight','all3':'all 3','and14':'and 14','storm150':'storm 150','volcano151':'volcano 151','with24':'with 24','The two fonts':'The two fonts'}
def clean(x):
 if isinstance(x,str):
  for a,b in repls.items():x=x.replace(a,b)
  return x
 if isinstance(x,list):return [clean(a) for a in x]
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 return x
for name in ['verdict.md','unaided-visible-story.txt']:
 p=out/name;p.write_text(clean(p.read_text(encoding='utf-8')),encoding='utf-8')
p=out/'verdict.json';v=clean(json.loads(p.read_text()));p.write_text(json.dumps(v,indent=2),encoding='utf-8')
assert len(v['axes'])==5 and len(v['coverage']['inventory']['root_coverage'])==49
assert len(v['coverage']['movie']['full_size_keys'])==26 and len(v['coverage']['native_views']['all_paths'])==18
assert all(isinstance(a['score'],int) and 0<=a['score']<=5 for a in v['axes'])
assert len(list((out/'decoded').glob('*.png')))==384
assert v['artifact_identity']['manifest_sha256']=='61a3f5a0ff3e5623205b033a433c07c43fc72a7e2d57ecf3c3bb377ae68424ac'
print('Review schema, artifact binding, 49-root reconciliation and inspection counts verified.')
print((out/'verdict.md').stat().st_size, (out/'verdict.json').stat().st_size)
