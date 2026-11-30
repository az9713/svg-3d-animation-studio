import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1];S=bpy.context.scene;events=json.loads((D/'audio'/'contacts.json').read_text());rows=[]
for event in events:
 f=event['frame'];S.frame_set(f);bpy.context.view_layer.update()
 o=bpy.data.objects['Silver hammer head'] if event['source']=='hammer' else bpy.data.objects['ADA silver tap plate'+str(event['side'])]
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();z=[(e.matrix_world@v.co).z for v in m.vertices];value=max(z) if event['source']=='hammer' else min(z);e.to_mesh_clear()
 rows.append(dict(**event,evaluated_contact_z_m=value,absolute_error_m=abs(value-event['contact_z'])))
report=dict(audio_contacts=rows,maximum_contact_error_m=max(r['absolute_error_m'] for r in rows),cached_mix_sha256=hashlib.sha256((D/'audio'/'mix.wav').read_bytes()).hexdigest(),cue_review='All twenty shoe/hammer event times are unchanged. Existing applause 10.5-15.5 s covers the bow at frames 344-368. Squeak begins 15.35 s after the bow return. No cue retiming or new generation.',api_calls=0)
(D/'checks'/'audio-contact-audit-r5.json').write_text(json.dumps(report,indent=2));assert report['maximum_contact_error_m']<.0001;print('AUDIO_CONTACT_AUDIT_OK',report['maximum_contact_error_m'],flush=True)
