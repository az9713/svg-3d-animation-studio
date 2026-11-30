import bpy,json,bisect,struct
from pathlib import Path
D=Path(__file__).resolve().parent;rows=json.loads((D/'checks/rejected-r4e-turn-support/planted-gait-plan.json').read_text());O=bpy.data.objects
for name in ['Guide','Child 1','Child 2','Child 3']:
 expected=sorted(set(struct.unpack('f',struct.pack('f',r['frame']))[0] for r in rows if r['actor']==name));ob=O[name+' locomotion'];fc=next(fc for ly in ob.animation_data.action.layers for st in ly.strips for bag in st.channelbags for fc in bag.fcurves if fc.data_path=='location' and fc.array_index==0);actual=sorted(p.co.x for p in fc.keyframe_points);missing=[(f,min(abs(a-f) for a in actual)) for f in expected if f not in actual]
 print('KEY_COUNT',name,len(expected),len(actual),'MISSING',missing,flush=True)
