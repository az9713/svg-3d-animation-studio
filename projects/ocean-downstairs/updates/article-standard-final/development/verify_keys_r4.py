import bpy,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;P=json.loads((D/'checks/planted-gait-plan.json').read_text());O=bpy.data.objects;rows=[]
for name in ['Guide','Child 1','Child 2','Child 3']:
 expected=sorted(set(r['frame'] for r in P if r['actor']==name));ob=O[name+' locomotion'];fc=next(fc for ly in ob.animation_data.action.layers for st in ly.strips for bag in st.channelbags for fc in bag.fcurves if fc.data_path=='location' and fc.array_index==0);actual=sorted(p.co.x for p in fc.keyframe_points)
 rows.append({'actor':name,'expected_key_count':len(expected),'actual_key_count':len(actual),'missing':[f for f in expected if f not in actual],'minimum_key_spacing_frames':min(b-a for a,b in zip(actual,actual[1:]))})
report={'native_sha256':hashlib.sha256((D/'An Ocean Downstairs.blend').read_bytes()).hexdigest(),'rows':rows,'passed':all(not r['missing'] and r['actual_key_count']==r['expected_key_count'] for r in rows)};(D/'checks/key-preservation-r4.json').write_text(json.dumps(report,indent=2));print('KEY_PRESERVATION',report,flush=True);assert report['passed']
